
from datetime import date, timedelta
from decimal import Decimal

from flask import Blueprint, render_template, request

from chem_log.models import HourEntry, Address, Client


bp = Blueprint("hours", __name__)


@bp.route("/")
def index():
    # Determine the selected week.
    selected_date = date.today()

    week_param = request.args.get("week")

    if week_param:
        try:
            selected_date = date.fromisoformat(week_param)
        except ValueError:
            pass

    week_start = selected_date - timedelta(
        days=selected_date.weekday()
    )
    week_end = week_start + timedelta(days=6)

    # Fetch all work entries for the selected week.
    # Only removed entries are excluded. Soft-deleted clients
    # and addresses remain visible for historical invoicing.
    entries = (
        HourEntry
        .select(HourEntry, Address, Client)
        .join(Address)
        .join(Client)
        .where(
            (HourEntry.removed == False) &
            (HourEntry.work_date >= week_start) &
            (HourEntry.work_date <= week_end)
        )
        .order_by(
            Client.name,
            HourEntry.work_date,
            HourEntry.id
        )
    )

    # Group entries by client.
    clients = {}

    for entry in entries:
        client = entry.address.client

        if client.id not in clients:
            clients[client.id] = {
                "client": client,
                "entries": [],
                "entry_count": 0,
                "total_minutes": 0,
                "total_amount": Decimal("0.00"),
            }

        client_data = clients[client.id]

        client_data["entries"].append(entry)
        client_data["entry_count"] += 1
        client_data["total_minutes"] += entry.duration_minutes
        client_data["total_amount"] += entry.pay_total

    # Calculate the overall weekly totals.
    total_entries = sum(
        client["entry_count"]
        for client in clients.values()
    )

    total_minutes = sum(
        client["total_minutes"]
        for client in clients.values()
    )

    total_amount = sum(
        (
            client["total_amount"]
            for client in clients.values()
        ),
        Decimal("0.00")
    )

    return render_template(
        "hours/index.html",
        clients=list(clients.values()),
        week_start=week_start,
        week_end=week_end,
        previous_week=week_start - timedelta(days=7),
        next_week=week_start + timedelta(days=7),
        total_entries=total_entries,
        total_minutes=total_minutes,
        total_amount=total_amount,
    )
