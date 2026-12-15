import json

from fin_payroll_grossnet import compute_payslip
from fin_payroll_grossnet.cli import main


def test_payslip_math():
    slip = compute_payslip(60000, pension_pct=5)
    assert slip["income_tax"] == 11432.0
    assert slip["pension"] == 3000.0
    assert slip["gross_annual"] - slip["total_deductions"] == slip["net_annual"]
    assert slip["employer_pension"] == 1800.0


def test_overtime_and_student_loan():
    slip = compute_payslip(40000, overtime_hours=10, overtime_rate=20, student_loan=True)
    assert slip["overtime_pay"] == 200.0
    assert slip["gross_annual"] == 40200.0
    assert slip["student_loan"] > 0


def test_cli(capsys):
    assert main(["--salary", "60000", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["income_tax"] == 11432.0
