from uuid import uuid4

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..forms.social import MessageForm, ReadMessagesForm, StartConversationForm
from ..services.errors import InvalidData
from .contacts import allowed_fields
from .core import components

bp = Blueprint("messages", __name__, url_prefix="/messages")


def page(conversation_id=None, form=None, status=200):
    service = components()["social"]
    thread = service.thread(current_user.id, conversation_id) if conversation_id else None
    return render_template(
        "messages/overview.html",
        conversations=service.conversations(current_user.id),
        thread=thread,
        form=form or MessageForm(submission_key=uuid4().hex),
        read_form=ReadMessagesForm(),
        start_form=StartConversationForm(),
        new_contacts=service.contacts(current_user.id)["contacts"]
        if request.args.get("new") == "1"
        else None,
    ), status


@bp.get("")
@login_required
def overview():
    return page()


@bp.get("/<int:conversation_id>")
@login_required
def detail(conversation_id):
    return page(conversation_id)


@bp.post("/start/<int:contact_id>")
@login_required
def start(contact_id):
    allowed_fields()
    if not StartConversationForm().validate_on_submit():
        abort(422)
    conversation_id = components()["social"].start(current_user.id, contact_id)
    return redirect(url_for("messages.detail", conversation_id=conversation_id), code=303)


@bp.post("/<int:conversation_id>/send")
@login_required
def send(conversation_id):
    components()["social"].thread(current_user.id, conversation_id)
    allowed_fields("body", "submission_key")
    form = MessageForm()
    if form.validate_on_submit():
        try:
            components()["social"].send(
                current_user.id, conversation_id, form.body.data, form.submission_key.data
            )
        except InvalidData as error:
            for name, message in error.errors.items():
                getattr(form, name).errors.append(message)
        else:
            flash("Missatge enviat.", "success")
            return redirect(
                url_for(
                    "messages.detail", conversation_id=conversation_id, _anchor="latest-message"
                ),
                code=303,
            )
    return page(conversation_id, form, 422)


@bp.post("/<int:conversation_id>/read")
@login_required
def read(conversation_id):
    allowed_fields("through_id")
    form = ReadMessagesForm()
    if not form.validate_on_submit():
        abort(422)
    components()["social"].mark_read(current_user.id, conversation_id, form.through_id.data)
    if request.headers.get("X-Read-Receipt") == "1":
        return "", 204
    return redirect(url_for("messages.detail", conversation_id=conversation_id), code=303)
