from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..forms.social import AddContactForm, FindContactForm, RemoveContactForm, StartConversationForm
from .core import components

bp = Blueprint("contacts", __name__, url_prefix="/contacts")


def allowed_fields(*names):
    if set(request.form) - {"csrf_token", "submit", *names}:
        abort(403)


@bp.get("")
@login_required
def overview():
    query = request.args.get("q", "")
    return render_template(
        "contacts/overview.html",
        view=components()["social"].contacts(current_user.id, query),
        query=query,
    )


def find_page(form=None, status=200):
    service = components()["social"]
    me = service.contacts(current_user.id)["me"]
    form = form or FindContactForm()
    result, searched = None, False
    if request.method == "POST" and form.validate_on_submit():
        searched = True
        result = service.find(current_user.id, form.code.data)
    return render_template(
        "contacts/find.html",
        me=me,
        form=form,
        result=result,
        searched=searched,
        add_form=AddContactForm(code=result["code"] if result else ""),
    ), status


@bp.route("/find", methods=["GET", "POST"])
@login_required
def find():
    allowed_fields("code")
    form = FindContactForm()
    if request.method == "POST" and not form.validate_on_submit():
        return find_page(form, 422)
    return find_page(form)


@bp.post("/add")
@login_required
def add():
    components()["social"].contacts(current_user.id)
    allowed_fields("code", "confirm")
    form = AddContactForm()
    if not form.validate_on_submit():
        service = components()["social"]
        return render_template(
            "contacts/find.html",
            me=service.contacts(current_user.id)["me"],
            form=FindContactForm(code=form.code.data),
            result=service.find(current_user.id, form.code.data),
            searched=True,
            add_form=form,
        ), 422
    contact_id = components()["social"].add(current_user.id, form.code.data)
    flash("Contacte afegit.", "success")
    return redirect(url_for("contacts.detail", contact_id=contact_id), code=303)


def detail_page(contact_id, remove_form=None, status=200):
    service = components()["social"]
    return render_template(
        "contacts/detail.html",
        contact=service.detail(current_user.id, contact_id),
        me=service.contacts(current_user.id)["me"],
        remove_form=remove_form or RemoveContactForm(),
        start_form=StartConversationForm(),
    ), status


@bp.get("/<int:contact_id>")
@login_required
def detail(contact_id):
    return detail_page(contact_id)


@bp.post("/<int:contact_id>/remove")
@login_required
def remove(contact_id):
    allowed_fields("confirm")
    form = RemoveContactForm()
    if not form.validate_on_submit():
        return detail_page(contact_id, form, 422)
    components()["social"].remove(current_user.id, contact_id)
    flash("Contacte eliminat. L'historial de missatges es conserva.", "success")
    return redirect(url_for("contacts.overview"), code=303)
