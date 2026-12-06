from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from ..forms.monitoring import StateForm
from .core import components
from .medical_records import own_view

bp = Blueprint("health", __name__)


@bp.post("/health/<operation>")
@login_required
def state(operation):
    view = own_view()
    form = StateForm()
    if operation not in {"consent", "monitoring"}:
        abort(404)
    if not form.validate_on_submit():
        abort(422)
    enabled = form.state.data == "yes"
    service = components()["monitoring"]
    if operation == "consent":
        service.set_consent(current_user.id, view["patient_id"], enabled)
        message = "Permís desat." if enabled else "Permís retirat. El seguiment està aturat."
    else:
        service.set_active(current_user.id, view["patient_id"], enabled)
        message = "Seguiment activat." if enabled else "Seguiment aturat."
    flash(message, "success")
    return redirect(url_for("medical_records.overview", _anchor="monitoring"), code=303)


@bp.get("/health/history")
@login_required
def history():
    return render_template("health/history.html", view=own_view())
