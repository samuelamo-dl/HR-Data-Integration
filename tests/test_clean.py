import pandas as pd

from clean import namespace_employee_id, parse_salary_amount, annualize_salary


def test_namespace_employee_id():
    assert namespace_employee_id("1042", "GlobalTech") == "GT-001042"
    assert namespace_employee_id("1042", "AcquiredCo") == "AC-001042"


def test_parse_salary_amount():
    assert parse_salary_amount("$85,000") == 85000.0
    assert parse_salary_amount("€5,000") == 5000.0


def test_annualize_salary():
    assert annualize_salary(5000, "Monthly") == 60000
    assert annualize_salary(2000, "Bi-Weekly") == 52000