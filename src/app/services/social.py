import re

from sqlalchemy import func, or_, select, update

from ..models import Contact, Conversation, Message, Patient, User
from .access import AccessPolicy
from .errors import Conflict, Forbidden, InvalidData, NotFound, PreconditionFailed


def normalize_message(body):
    """Accept 1–2000 Unicode characters, trim edges and reject embedded NULs."""
    if not isinstance(body, str) or not body.strip() or len(body) > 2000 or "\x00" in body:
        raise InvalidData({"body": "Escriu un missatge d'entre 1 i 2000 caràcters."})
    return body.strip()


def contact_for(session, owner_id, peer_id):
    return session.scalar(
        select(Contact).where(Contact.owner_id == owner_id, Contact.peer_id == peer_id)
    )


def active_contact(session, owner_id, peer_id):
    contact = contact_for(session, owner_id, peer_id)
    return contact is not None and contact.removed_at is None


def person_view(session, patient):
    user = session.get(User, patient.user_id)
    return dict(id=patient.id, name=user.name, code=patient.contact_code)


class SocialService:
    """Private address books and reciprocal patient messaging.

    Actor identity is always reloaded. Reads return materialized dictionaries;
    commands validate inside one transaction. Contact removal preserves history.
    """

    def __init__(self, sessions, clock):
        self.sessions, self.clock = sessions, clock

    def _owner(self, session, actor_id):
        actor = AccessPolicy.require_user(session, actor_id)
        if actor.role != "PATIENT":
            raise Forbidden()
        patient = session.scalar(select(Patient).where(Patient.user_id == actor.id))
        if patient is None:
            raise Forbidden()
        return patient

    def _contact(self, session, owner, contact_id):
        contact = session.get(Contact, contact_id)
        if contact is None or contact.owner_id != owner.id or contact.removed_at is not None:
            raise NotFound()
        return contact

    def _mutual(self, session, owner_id, peer_id):
        return active_contact(session, owner_id, peer_id) and active_contact(
            session, peer_id, owner_id
        )

    def _conversation(self, session, owner, conversation_id):
        conversation = session.get(Conversation, conversation_id)
        if conversation is None or owner.id not in (conversation.low_id, conversation.high_id):
            raise NotFound()
        return conversation

    def _contact_view(self, session, owner, contact):
        view = person_view(session, session.get(Patient, contact.peer_id))
        view.update(
            contact_id=contact.id,
            mutual=self._mutual(session, owner.id, contact.peer_id),
            added_at=contact.added_at,
        )
        return view

    def contacts(self, actor_id, query=""):
        if not isinstance(query, str) or len(query) > 120:
            raise InvalidData({"query": "Escriu fins a 120 caràcters."})
        with self.sessions() as session:
            owner = self._owner(session, actor_id)
            views = [
                self._contact_view(session, owner, c)
                for c in session.scalars(
                    select(Contact).where(
                        Contact.owner_id == owner.id, Contact.removed_at.is_(None)
                    )
                )
            ]
            needle = query.strip().casefold()
            return dict(
                me=person_view(session, owner),
                contacts=sorted(
                    [
                        v
                        for v in views
                        if needle in v["name"].casefold() or needle in v["code"].casefold()
                    ],
                    key=lambda v: (v["name"].casefold(), v["id"]),
                ),
            )

    def find(self, actor_id, code):
        """Exact opaque code lookup: no account directory or private profile fields."""
        with self.sessions() as session:
            owner = self._owner(session, actor_id)
            if not isinstance(code, str) or not re.fullmatch(
                r"SL-[A-F0-9]{12}", code.strip().upper()
            ):
                return None
            peer = session.scalar(
                select(Patient).where(Patient.contact_code == code.strip().upper())
            )
            if peer is None or peer.id == owner.id:
                return None
            view = person_view(session, peer)
            view["added"] = active_contact(session, owner.id, peer.id)
            return view

    def detail(self, actor_id, contact_id):
        with self.sessions() as session:
            owner = self._owner(session, actor_id)
            return self._contact_view(session, owner, self._contact(session, owner, contact_id))

    def add(self, actor_id, code):
        """P: patient + exact peer code. Post: one active personal contact, no reciprocal write."""
        with self.sessions.begin() as session:
            owner = self._owner(session, actor_id)
            peer = session.scalar(select(Patient).where(Patient.contact_code == code))
            if peer is None or peer.id == owner.id:
                raise NotFound()
            contact = contact_for(session, owner.id, peer.id)
            if contact is None:
                contact = Contact(owner_id=owner.id, peer_id=peer.id, added_at=self.clock.now())
                session.add(contact)
                session.flush()
            elif contact.removed_at is not None:
                contact.added_at, contact.removed_at = self.clock.now(), None
            return contact.id

    def remove(self, actor_id, contact_id):
        with self.sessions.begin() as session:
            owner = self._owner(session, actor_id)
            contact = session.get(Contact, contact_id)
            if contact is None or contact.owner_id != owner.id:
                raise NotFound()
            if contact.removed_at is None:
                contact.removed_at = self.clock.now()

    def start(self, actor_id, contact_id):
        with self.sessions.begin() as session:
            owner = self._owner(session, actor_id)
            contact = self._contact(session, owner, contact_id)
            self._require_mutual(session, owner.id, contact.peer_id)
            low, high = sorted((owner.id, contact.peer_id))
            conversation = session.scalar(
                select(Conversation).where(Conversation.low_id == low, Conversation.high_id == high)
            )
            if conversation is None:
                conversation = Conversation(low_id=low, high_id=high, created_at=self.clock.now())
                session.add(conversation)
                session.flush()
            return conversation.id

    def _require_mutual(self, session, owner_id, peer_id):
        if not self._mutual(session, owner_id, peer_id):
            raise PreconditionFailed("Per enviar-vos missatges, cal que tots dos us hàgiu afegit.")

    def conversations(self, actor_id):
        with self.sessions() as session:
            owner = self._owner(session, actor_id)
            views = []
            for c in session.scalars(
                select(Conversation).where(
                    or_(Conversation.low_id == owner.id, Conversation.high_id == owner.id)
                )
            ):
                peer_id = c.high_id if c.low_id == owner.id else c.low_id
                last = session.scalar(
                    select(Message)
                    .where(Message.conversation_id == c.id)
                    .order_by(Message.sent_at.desc(), Message.id.desc())
                    .limit(1)
                )
                views.append(
                    dict(
                        id=c.id,
                        peer=person_view(session, session.get(Patient, peer_id)),
                        last=last.body if last else "Encara no hi ha missatges",
                        at=last.sent_at if last else c.created_at,
                        unread=session.scalar(
                            select(func.count(Message.id)).where(
                                Message.conversation_id == c.id,
                                Message.sender_id != owner.id,
                                Message.read_at.is_(None),
                            )
                        ),
                    )
                )
            return sorted(views, key=lambda v: (v["at"], v["id"]), reverse=True)

    def unread_count(self, actor_id):
        return sum(c["unread"] for c in self.conversations(actor_id))

    def thread(self, actor_id, conversation_id):
        with self.sessions() as session:
            owner = self._owner(session, actor_id)
            c = self._conversation(session, owner, conversation_id)
            peer_id = c.high_id if c.low_id == owner.id else c.low_id
            contact = contact_for(session, owner.id, peer_id)
            messages = [
                dict(
                    id=m.id,
                    body=m.body,
                    at=m.sent_at,
                    read_at=m.read_at,
                    mine=m.sender_id == owner.id,
                )
                for m in session.scalars(
                    select(Message)
                    .where(Message.conversation_id == c.id)
                    .order_by(Message.sent_at, Message.id)
                )
            ]
            return dict(
                id=c.id,
                peer=person_view(session, session.get(Patient, peer_id)),
                can_send=self._mutual(session, owner.id, peer_id),
                messages=messages,
                contact_id=contact.id if contact and contact.removed_at is None else None,
                unread=any(not m["mine"] and m["read_at"] is None for m in messages),
                through_id=max((m["id"] for m in messages), default=0),
            )

    def send(self, actor_id, conversation_id, body, submission_key):
        with self.sessions.begin() as session:
            owner = self._owner(session, actor_id)
            c = self._conversation(session, owner, conversation_id)
            peer_id = c.high_id if c.low_id == owner.id else c.low_id
            self._require_mutual(session, owner.id, peer_id)
            body = normalize_message(body)
            if not isinstance(submission_key, str) or not re.fullmatch(
                r"[a-f0-9]{32}", submission_key
            ):
                raise InvalidData({"submission_key": "Torna a obrir la conversa."})
            previous = session.scalar(
                select(Message).where(
                    Message.conversation_id == c.id,
                    Message.sender_id == owner.id,
                    Message.submission_key == submission_key,
                )
            )
            if previous:
                if previous.body != body.strip():
                    raise Conflict()
                return previous.id
            message = Message(
                conversation_id=c.id,
                sender_id=owner.id,
                body=body.strip(),
                submission_key=submission_key,
                sent_at=self.clock.now(),
            )
            session.add(message)
            session.flush()
            return message.id

    def mark_read(self, actor_id, conversation_id, through_id):
        """Read only received messages in the snapshot; repeated reads preserve dates."""
        with self.sessions.begin() as session:
            owner = self._owner(session, actor_id)
            c = self._conversation(session, owner, conversation_id)
            if type(through_id) is not int or through_id < 0:
                raise InvalidData({"through_id": "Torna a obrir la conversa."})
            if (
                through_id
                and session.scalar(
                    select(Message.id).where(
                        Message.id == through_id, Message.conversation_id == c.id
                    )
                )
                is None
            ):
                raise NotFound()
            session.execute(
                update(Message)
                .where(
                    Message.conversation_id == c.id,
                    Message.sender_id != owner.id,
                    Message.id <= through_id,
                    Message.read_at.is_(None),
                )
                .values(read_at=self.clock.now())
            )
