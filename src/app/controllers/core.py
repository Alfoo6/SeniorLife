from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..forms.profile import ProfileForm
from ..models.enums import Role
from ..services.errors import InvalidData
from ..time_utils import local_date

bp = Blueprint("core", __name__)


def components():
    return current_app.extensions["seniorlife"]


@bp.get("/")
@login_required
def home():
    profile = components()["profile"].get(current_user.id)
    if profile.account.role == Role.DOCTOR:
        return render_template(
            "core/doctor_home.html",
            profile=profile,
            view=components()["queries"].dashboard(current_user.id),
        )
    patient_id = components()["queries"].own_patient_id(current_user.id)
    return render_template(
        "core/patient_home.html",
        profile=profile,
        day=components()["medication"].daily_view(current_user.id, patient_id),
        activities=components()["activities"].upcoming(current_user.id, patient_id),
        unread_messages=components()["social"].unread_count(current_user.id),
    )


@bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    service = components()["profile"]
    view = service.get(current_user.id)
    form = ProfileForm(
        data={"name": view.data.name, "phone": view.data.phone, "birth_date": view.data.birth_date}
    )
    if request.method == "POST":
        # Ni camps ocults ni identificadors proporcionats pel client amplien el contracte.
        if set(request.form) - {"csrf_token", "name", "phone", "birth_date", "submit"}:
            abort(403)
        if form.validate_for(view.account.role, local_date(components()["clock"])):
            try:
                service.update(current_user.id, form.profile_data())
            except InvalidData as error:
                for field, message in error.errors.items():
                    getattr(form, field).errors.append(message)
            else:
                flash("Els canvis del teu perfil s'han desat.", "success")
                return redirect(url_for("core.profile"), code=303)
        return render_template("core/profile.html", form=form, profile=view, editing=True), 422
    return render_template(
        "core/profile.html",
        form=form,
        profile=view,
        editing=request.args.get("edit") == "1" or view.account.role == Role.DOCTOR,
    )


@bp.get("/notices")
@login_required
def notices():
    if current_user.role == Role.DOCTOR:
        view = components()["queries"].dashboard(current_user.id)
        return render_template("core/notices.html", clinical=True, alerts=view["alerts"])
    patient_id = components()["queries"].own_patient_id(current_user.id)
    view = components()["queries"].patient_view(current_user.id, patient_id)
    day = components()["medication"].daily_view(current_user.id, patient_id)
    medication = [m for m in day["items"] if m["due"] and m["status"] != "TAKEN"]
    medication.extend(day["upcoming"])
    return render_template(
        "core/notices.html",
        clinical=False,
        alerts=view["alerts"],
        visits=view["visit_requests"],
        medication=medication,
        activities=components()["activities"].upcoming(current_user.id, patient_id),
    )
