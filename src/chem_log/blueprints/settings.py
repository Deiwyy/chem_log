import os
import sqlite3
from datetime import datetime

from flask import Blueprint, render_template, redirect, url_for, flash, current_app

from chem_log.forms import SettingsForm
from chem_log.models import Setting, DBInfo


bp = Blueprint("settings", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    form = SettingsForm()

    if form.validate_on_submit():
        for key in ["home_address", "home_postcode", "home_city", "google_maps_api_key"]:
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
        for key in ["home_address", "home_postcode", "home_city", "google_maps_api_key"]:
            setting = Setting.get_or_none(Setting.key == key)

            if setting:
                getattr(form, key).data = setting.value

    db_info = DBInfo.get_or_none()

    return render_template("settings/settings.html", form=form, db_info=db_info)


@bp.route("/backup_db", methods=["POST"])
def backup_db():
    # 1. Resolve source database path safely
    db_config = current_app.config["DATABASE"]
    if os.path.isabs(db_config):
        source_path = db_config
    else:
        source_path = os.path.join(current_app.instance_path, db_config)

    if not os.path.exists(source_path):
        flash("Nie znaleziono pliku bazy danych!", "danger")
        return redirect(url_for("settings.index"))

    # 2. Prepare backup directory and timestamped filename
    backup_dir = os.path.join(current_app.instance_path, "database_backups")
    os.makedirs(backup_dir, exist_ok=True)

    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"db_backup_{timestamp}.sqlite"
    dest_path = os.path.join(backup_dir, filename)

    # 3. Update DBInfo and copy database safely
    try:
        # Update backed_up first so the backup file also contains this timestamp
        db_info = DBInfo.get_or_none()
        if db_info:
            db_info.backed_up = now
            db_info.save()

        with sqlite3.connect(source_path) as src, sqlite3.connect(dest_path) as dst:
            src.backup(dst)

        flash(f"Kopia zapasowa utworzona: {filename}", "success")
    except Exception as e:
        flash(f"Błąd podczas tworzenia kopii zapasowej: {e}", "danger")

    return redirect(url_for("settings.index"))
