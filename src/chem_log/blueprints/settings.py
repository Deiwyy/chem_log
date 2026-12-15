from flask import Blueprint, render_template, redirect, url_for, flash

from chem_log.forms import SettingsForm
from chem_log.models import Setting


bp = Blueprint("settings", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    form = SettingsForm()

    if form.validate_on_submit():
        for key in ["home_address", "home_postcode", "home_city"]:
            value = getattr(form, key).data or ""

            Setting.insert(
                key=key,
                value=value
            ).on_conflict(
                conflict_target=[Setting.key],
                update={Setting.value: value}
            ).execute()

        flash("Ustawienia zapisane!", "success")
        return redirect(url_for("settings.index"))

    if not form.is_submitted():
        for key in ["home_address", "home_postcode", "home_city"]:
            setting = Setting.get_or_none(Setting.key == key)

            if setting:
                getattr(form, key).data = setting.value

    return render_template("settings/settings.html", form=form)