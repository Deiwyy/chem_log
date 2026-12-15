from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from flask import Blueprint, render_template, request, jsonify

from chem_log.models import Address, Client, HourEntry
from chem_log.forms import HourEntryForm


bp = Blueprint("home", __name__)


def get_address_choices(current_entry=None):
    query = (
        Address
        .select(Address, Client)
        .join(Client)
        .where(
            (Address.removed == False) &
            (Client.removed == False)
        )
        .order_by(Client.name, Address.name)
    )

    if current_entry:
        query = (
            Address
            .select(Address, Client)
            .join(Client)
            .where(
                (
                    (Address.removed == False) &
                    (Client.removed == False)
                ) |
                (Address.id == current_entry.address_id)
            )
            .order_by(Client.name, Address.name)
        )

    return [
        (
            address.id,
            f"{address.name} — {address.address}, "
            f"{address.postcode} {address.city} "
            f"({address.client.name})"
        )
        for address in query
    ]


def calculate_pay_total(hourly_wage, paid_per_project, project_wage, duration_minutes):
    if paid_per_project:
        if project_wage is None:
            raise ValueError("Brak ustawionej stawki za projekt.")

        return project_wage

    if hourly_wage is None:
        raise ValueError("Brak ustawionej stawki godzinowej.")

    return (
        hourly_wage * Decimal(duration_minutes) / Decimal(60)
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@bp.route("/")
def index():
    selected_date = date.today()

    week_param = request.args.get("week")

    if week_param:
        try:
            selected_date = date.fromisoformat(week_param)
        except ValueError:
            pass

    week_start = selected_date - timedelta(days=selected_date.weekday())

    days = [
        week_start + timedelta(days=offset)
        for offset in range(7)
    ]

    entries = (
        HourEntry
        .select(HourEntry, Address, Client)
        .join(Address)
        .join(Client)
        .where(
            (HourEntry.removed == False) &
            (HourEntry.work_date >= week_start) &
            (HourEntry.work_date <= days[-1])
        )
        .order_by(HourEntry.work_date, HourEntry.id)
    )

    entries_by_date = {day: [] for day in days}

    for entry in entries:
        entries_by_date[entry.work_date].append(entry)

    form = HourEntryForm()
    form.address_id.choices = get_address_choices()
    form.work_date.data = selected_date

    return render_template(
        "home/index.html",
        days=days,
        today=date.today(),
        week_start=week_start,
        previous_week=week_start - timedelta(days=7),
        next_week=week_start + timedelta(days=7),
        weekday_names=[
            "Poniedziałek",
            "Wtorek",
            "Środa",
            "Czwartek",
            "Piątek",
            "Sobota",
            "Niedziela",
        ],
        form=form,
        entries_by_date=entries_by_date,
    )


@bp.route("/save-hours", methods=["POST"])
def save_hours():
    entry_id = request.form.get("entry_id", "").strip()
    entry = None

    if entry_id:
        try:
            entry_id = int(entry_id)
        except ValueError:
            return jsonify({
                "success": False,
                "errors": {"entry": ["Nieprawidłowy wpis."]}
            }), 400

        entry = HourEntry.get_or_none(
            (HourEntry.id == entry_id) &
            (HourEntry.removed == False)
        )

        if entry is None:
            return jsonify({
                "success": False,
                "errors": {"entry": ["Nie znaleziono wpisu."]}
            }), 404

    form = HourEntryForm()
    form.address_id.choices = get_address_choices(entry)

    if not form.validate_on_submit():
        return jsonify({
            "success": False,
            "errors": form.errors
        }), 400

    address = Address.get_or_none(
        Address.id == form.address_id.data
    )

    if address is None:
        return jsonify({
            "success": False,
            "errors": {"address_id": ["Nie znaleziono adresu."]}
        }), 400

    if address.removed and (
        entry is None or entry.address_id != address.id
    ):
        return jsonify({
            "success": False,
            "errors": {"address_id": ["Ten adres jest nieaktywny."]}
        }), 400

    duration_minutes = (
        (form.hours.data or 0) * 60
        + (form.minutes.data or 0)
    )

    if duration_minutes <= 0:
        return jsonify({
            "success": False,
            "errors": {
                "duration": ["Czas pracy musi być większy niż zero."]
            }
        }), 400

    # Existing entries retain their original wage snapshot.
    if entry:
        hourly_wage = entry.hourly_wage
        paid_per_project = entry.paid_per_project
        project_wage = entry.project_wage

    # New entries use the current address wage settings.
    else:
        hourly_wage = address.hourly_wage
        paid_per_project = address.paid_per_project
        project_wage = address.project_wage

    try:
        pay_total = calculate_pay_total(
            hourly_wage,
            paid_per_project,
            project_wage,
            duration_minutes
        )
    except ValueError as error:
        return jsonify({
            "success": False,
            "errors": {"wage": [str(error)]}
        }), 400

    values = {
        "address": address,
        "work_date": form.work_date.data,
        "duration_minutes": duration_minutes,
        "hourly_wage": hourly_wage,
        "paid_per_project": paid_per_project,
        "project_wage": project_wage,
        "pay_total": pay_total,
        "notes": form.notes.data or "",
    }

    if entry:
        for field, value in values.items():
            setattr(entry, field, value)

        entry.save()
    else:
        HourEntry.create(**values)

    return jsonify({
        "success": True,
        "message": "Zapisano godziny pracy."
    })


@bp.route("/delete-hours", methods=["POST"])
def delete_hours():
    entry_id = request.form.get("entry_id", "").strip()

    try:
        entry_id = int(entry_id)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "errors": {"entry": ["Nieprawidłowy wpis."]}
        }), 400

    entry = HourEntry.get_or_none(
        (HourEntry.id == entry_id) &
        (HourEntry.removed == False)
    )

    if entry is None:
        return jsonify({
            "success": False,
            "errors": {"entry": ["Nie znaleziono wpisu."]}
        }), 404

    entry.removed = True
    entry.save()

    return jsonify({
        "success": True,
        "message": "Usunięto wpis."
    })