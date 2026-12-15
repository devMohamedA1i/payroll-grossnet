"""CLI for fin-payroll-grossnet."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import compute_payslip


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-payroll-grossnet", description="Compute a gross-to-net payslip."
    )
    p.add_argument("--salary", type=float, required=True)
    p.add_argument("--overtime-hours", type=float, default=0)
    p.add_argument("--overtime-rate", type=float, default=0)
    p.add_argument("--pension-pct", type=float, default=5.0)
    p.add_argument("--student-loan", action="store_true")
    p.add_argument("--tax-bands", default=None, help="JSON bands override")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        tax_bands = json.loads(args.tax_bands) if args.tax_bands else None
        result = compute_payslip(
            args.salary,
            overtime_hours=args.overtime_hours,
            overtime_rate=args.overtime_rate,
            pension_pct=args.pension_pct,
            student_loan=args.student_loan,
            tax_bands=tax_bands,
        )
        print(
            json.dumps(result, indent=2)
            if args.json
            else f"gross={result['gross_annual']} net={result['net_annual']} "
            f"tax={result['income_tax']} ni={result['national_insurance']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
