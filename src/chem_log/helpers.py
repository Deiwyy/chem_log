from decimal import Decimal, ROUND_HALF_UP


def calculate_pay_total(address, duration_minutes):
    if address.paid_per_project:
        if address.project_wage is None:
            raise ValueError("Brak ustawionej stawki za projekt.")

        return address.project_wage

    if address.hourly_wage is None:
        raise ValueError("Brak ustawionej stawki godzinowej.")

    return (
        address.hourly_wage * Decimal(duration_minutes) / Decimal(60)
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)