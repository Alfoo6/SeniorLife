from dataclasses import replace

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from flask_wtf import FlaskForm

from ..forms.medical import RecordForm, SubmitForm
from ..interfaces.medical import RecordData
from ..services.errors import InvalidData
from ..time_utils import MADRID
from .core import components

bp = Blueprint("medical_records", __name__)


def own_view():
    query = components()["queries"]
    patient_id = query.own_patient_id(current_user.id)
    return query.patient_view(current_user.id, patient_id)


def attach_errors(form, error):
    for field, message in error.errors.items():
        if hasattr(form, field):
            getattr(form, field).errors = [message]
        else:
            form.form_errors.append(message)


@bp.get("/health")
@login_required
def overview():
    return render_template("medical_records/overview.html", view=own_view(), state_form=FlaskForm())


@bp.get("/medical-record")
@login_required
def detail():
    """Direct owner-only access; a submitted record is always read-only."""
    view = own_view()
    if view["record"]["status"] == "DRAFT":
        return redirect(url_for("medical_records.step", step=1), code=303)
    return render_template("medical_records/detail.html", view=view)


@bp.route("/medical-record/steps/<int:step>", methods=["GET", "POST"])
@login_required
def step(step):
    if step not in (1, 2, 3, 4):
        abort(404)
    view = own_view()
    if view["record"]["status"] != "DRAFT":
        if request.method == "POST":
            from ..services.errors import InvalidTransition

            raise InvalidTransition()
        return redirect(url_for("medical_records.detail"), code=303)
    values = view["record"].copy()
    if values["planned_visit_at"]:
        values["planned_visit_at"] = (
            values["planned_visit_at"].astimezone(MADRID).replace(tzinfo=None)
        )
    form = SubmitForm() if step == 4 else RecordForm(data=values)
    if request.method == "POST":
        if step == 4:
            abort(405)
        if form.validate_on_submit():
            try:
                incoming = form.record_data()
                saved = RecordData(
                    **{k: view["record"][k] for k in RecordData.__dataclass_fields__}
                )
                fields = {
                    1: ("diseases", "no_known_diseases", "symptoms", "notes"),
                    2: ("declared_medication", "no_medication"),
                    3: ("planned_visit_at",),
                }[step]
                merged = replace(saved, **{k: getattr(incoming, k) for k in fields})
                advance = request.form.get("intent") == "continue"
                components()["records"].save_draft(
                    current_user.id, view["patient_id"], merged, step=step, continue_step=advance
                )
            except InvalidData as error:
                attach_errors(form, error)
            else:
                flash("L'esborrany s'ha desat. Pots continuar més endavant.", "success")
                return redirect(
                    url_for("medical_records.step", step=step + 1 if advance else step), code=303
                )
        return render_template("medical_records/step.html", view=view, form=form, step=step), 422
    return render_template("medical_records/step.html", view=view, form=form, step=step)


@bp.post("/medical-record/submit")
@login_required
def submit():
    view, form = own_view(), SubmitForm()
    if form.validate_on_submit():
        try:
            components()["records"].submit(
                current_user.id, view["patient_id"], confirmed=form.confirmed.data
            )
        except InvalidData as error:
            attach_errors(form, error)
        else:
            flash("Registre enviat. Ara el metge l'ha de revisar i validar.", "success")
            return redirect(url_for("medical_records.overview"), code=303)
    return render_template("medical_records/step.html", view=view, form=form, step=4), 422
