import pandas as pd

from validate import run_quality_checks


def test_quality_report_not_empty():
    df = pd.DataFrame({
        "employee_id": ["GT-000001"],
        "first_name": ["Ama"],
        "last_name": ["Mensah"],
        "email": ["ama@test.com"],
        "department": ["Engineering"],
        "country": ["USA"],
        "employment_type": ["Full-Time"],
        "currency": ["USD"],
        "salary_usd_annual": [85000],
        "hire_date": pd.to_datetime(["2022-01-01"]),
        "manager_id": [None],
    })
    report = run_quality_checks(df)
    assert not report.empty
    assert "status" in report.columns