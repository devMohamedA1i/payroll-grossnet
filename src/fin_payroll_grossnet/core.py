"""Deterministic gross-to-net payroll calculator with audit breakdown."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def _money(value):
    return float(value.quantize(CENT, rounding=ROUND_HALF_UP))


def _apply_bands(amount, bands):
    """bands: [{up_to, rate}] applied to amount slices; returns (total, rows)."""
    remaining = Decimal(str(amount))
    previous = Decimal("0")
    total = Decimal("0")
    rows = []
    for band in bands or []:
        if remaining <= 0:
            break
        limit = band.get("up_to")
        width = (
            remaining
            if limit is None
            else min(remaining, max(Decimal("0"), Decimal(str(limit)) - previous))
        )
        if width > 0:
            charged = width * Decimal(str(band["rate"]))
            total += charged
            rows.append(
                {
                    "up_to": float(limit) if limit is not None else None,
                    "rate_pct": float(Decimal(str(band["rate"])) * 100),
                    "taxable": float(width),
                    "amount": _money(charged),
                }
            )
            remaining -= width
        if limit is not None:
            previous = Decimal(str(limit))
    return total.quantize(CENT, rounding=ROUND_HALF_UP), rows


DEFAULT_TAX_BANDS = [
    {"up_to": 12570, "rate": 0},
    {"up_to": 50270, "rate": 0.20},
    {"up_to": None, "rate": 0.40},
]
DEFAULT_NI_BANDS = [
    {"up_to": 12570, "rate": 0},
    {"up_to": 50270, "rate": 0.08},
    {"up_to": None, "rate": 0.02},
]


def compute_payslip(
    annual_salary,
    overtime_hours=0,
    overtime_rate=0,
    pension_pct=5.0,
    employer_pension_pct=3.0,
    student_loan=False,
    tax_bands=None,
    ni_bands=None,
):
    salary = Decimal(str(annual_salary))
    overtime = Decimal(str(overtime_hours)) * Decimal(str(overtime_rate))
    gross = salary + overtime
    tax_bands = tax_bands if tax_bands is not None else DEFAULT_TAX_BANDS
    ni_bands = ni_bands if ni_bands is not None else DEFAULT_NI_BANDS
    income_tax, tax_rows = _apply_bands(gross, tax_bands)
    national_insurance, ni_rows = _apply_bands(gross, ni_bands)
    pension = _money(gross * Decimal(str(pension_pct)) / 100)
    employer_pension = _money(gross * Decimal(str(employer_pension_pct)) / 100)
    student = Decimal("0.00")
    if student_loan and gross > Decimal("27295"):
        student = Decimal(str(_money((gross - Decimal("27295")) * Decimal("0.09"))))
    deductions = income_tax + national_insurance + Decimal(str(pension)) + student
    net = gross - deductions
    return {
        "gross_annual": float(gross),
        "overtime_pay": float(overtime),
        "income_tax": float(income_tax),
        "national_insurance": float(national_insurance),
        "pension": pension,
        "student_loan": float(student),
        "total_deductions": float(deductions),
        "net_annual": _money(net),
        "monthly_net": _money(net / 12),
        "employer_cost": _money(gross + Decimal(str(employer_pension))),
        "employer_pension": employer_pension,
        "tax_breakdown": tax_rows,
        "ni_breakdown": ni_rows,
    }
