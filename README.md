# fin-payroll-grossnet

Deterministic gross-to-net payslip calculator with banded income tax/National Insurance, pension, student loan, and overtime audit breakdown. A Python package for fintech, ledgers, pricing, and risk mathematics that runs locally, with a test suite designed to pass completely offline.

## Problem

Payslips must reconcile to the penny with a visible breakdown. This calculator applies configurable tax/NI bands, pension percentages, overtime, and loan deductions.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compute a payslip:

```bash
fin-payroll-grossnet --salary 60000 --json
```

3. With overtime and student loan:

```bash
fin-payroll-grossnet --salary 40000 --overtime-hours 10 --overtime-rate 20 --student-loan
```

## Architecture

Bands slice gross pay marginally (defaults: UK-like 0/20/40% tax and 0/8/2% NI). Pension percentages apply to gross; student loan takes 9% above the Plan-2 threshold £27,295. Employer cost adds employer pension.

## Usage

```python
from fin_payroll_grossnet import compute_payslip

slip = compute_payslip(60000)
print(slip["net_annual"], slip["monthly_net"])
```

CLI flags: required `--salary`, `--overtime-hours`, `--overtime-rate`, `--pension-pct`, `--student-loan`, `--tax-bands JSON`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
