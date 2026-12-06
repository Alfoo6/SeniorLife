"""Fictional contacts and histories; preserve removals, edits, reads and existing threads."""

from datetime import timedelta
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select

from src.app.models import Contact, Conversation, Message, Patient, User
from src.app.services.social import active_contact, contact_for

PAIRS = (
    ("a", "b"),
    ("a", "c"),
    ("a", "d"),
    ("a", "e"),
    ("a", "f"),
    ("b", "c"),
    ("b", "d"),
    ("b", "e"),
    ("c", "f"),
)
TEXTS = (
    ("Hola! Com estàs avui?", "Molt bé! Acabo de tornar de passejar.", "Que bé! Ens veiem aviat."),
    (
        "Et ve de gust comentar el llibre?",
        "Sí! M'ha agradat molt el final.",
        "En parlem a la pròxima trobada!",
    ),
    ("Bon dia! Vindràs a l'activitat?", "Sí, hi seré. Fins després!", "Perfecte, fins després!"),
)


def seed_social(sessions, clock):
    """One transaction. Only missing pairs/threads are initialized; never refill history."""
    with sessions.begin() as session:
        patients = dict(
            session.execute(
                select(User.email, Patient).join(Patient, Patient.user_id == User.id)
            ).all()
        )
        now = clock.now()
        for index, (a, b) in enumerate(PAIRS):
            first, second = (patients.get(f"pacient.{suffix}@example.test") for suffix in (a, b))
            if first is None or second is None:
                continue
            for owner, peer in ((first, second), (second, first)):
                if contact_for(session, owner.id, peer.id) is None:
                    session.add(
                        Contact(
                            owner_id=owner.id, peer_id=peer.id, added_at=now - timedelta(days=2)
                        )
                    )
            session.flush()
            low, high = sorted((first.id, second.id))
            existing = session.scalar(
                select(Conversation).where(Conversation.low_id == low, Conversation.high_id == high)
            )
            if existing or not (
                active_contact(session, low, high) and active_contact(session, high, low)
            ):
                continue
            conversation = Conversation(
                low_id=low, high_id=high, created_at=now - timedelta(days=1)
            )
            session.add(conversation)
            session.flush()
            for position, body in enumerate(TEXTS[index % len(TEXTS)]):
                # Final incoming example gives each main demo account pending messages.
                sender = first if position == 1 else second
                at = now - timedelta(hours=5 + index, minutes=30 - position * 10)
                session.add(
                    Message(
                        conversation_id=conversation.id,
                        sender_id=sender.id,
                        body=body,
                        sent_at=at,
                        read_at=at + timedelta(minutes=1) if position < 2 else None,
                        submission_key=uuid5(
                            NAMESPACE_URL, f"seniorlife:social:{a}:{b}:{position}"
                        ).hex,
                    )
                )
