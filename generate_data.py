import json
from xml.etree.ElementTree import Element, SubElement, ElementTree

import numpy as np
import pandas as pd

from config import CONFIG, ensure_directories


def generate_synthetic_data() -> None:
    ensure_directories()
    np.random.seed(42)

    # GlobalTech HRIS CSV
    gt_n = 500
    gt_df = pd.DataFrame({
        "employee_id": np.arange(1000, 1000 + gt_n),
        "first_name": np.random.choice(["Ama", "Kojo", "Esi", "John", "Jane", "Fatima"], gt_n),
        "last_name": np.random.choice(["Mensah", "Asare", "Owusu", "Smith", "Doe", "Khan"], gt_n),
        "email": [f"gt{i}@globaltech.com" for i in range(gt_n)],
        "department_code": np.random.choice(["ENG-01", "ENG-02", "MKT-03", "FIN-01", "HR-01"], gt_n),
        "employment_type": np.random.choice(["Full-Time", "Part-Time", "Contractor"], gt_n, p=[0.75, 0.15, 0.10]),
        "country": np.random.choice(["USA", "Canada", "UK", "Germany", "India"], gt_n),
        "salary": np.random.choice(["$85,000", "$120,000", "$65,000", "$95,000"], gt_n),
        "currency": "USD",
        "pay_frequency": "Annual",
        "hire_date": pd.date_range("2018-01-01", periods=gt_n, freq="7d").strftime("%Y-%m-%d"),
        "manager_id": np.random.choice([None, 1000, 1001, 1002, 1003], gt_n),
    })
    gt_df.to_csv(CONFIG["input_dir"] / "globaltech_workday.csv", index=False, encoding="utf-8")

    # AcquiredCo JSON
    ac_n = 120
    acquired = []
    hire_dates = pd.date_range("2020-01-01", periods=ac_n, freq="11d").strftime("%m/%d/%Y")
    for i in range(ac_n):
        acquired.append({
            "employee_id": 1000 + i,
            "first_name": np.random.choice(["Andre", "Lea", "Muller", "Chris", "Sarah"]),
            "last_name": np.random.choice(["Brown", "Lopez", "Diaz", "Jones", "Van Der Berg"]),
            "email": f"ac{i}@acquiredco.com",
            "department": np.random.choice(["Engineering", "Marketing", "Finance", "HR", "Operations"]),
            "employment_type": np.random.choice(["Full-Time", "Part-Time", "Contractor"]),
            "country": np.random.choice(["UK", "France", "Germany"]),
            "salary": np.random.choice(["€5,000", "€7,500", "£4,000", "£6,500"]),
            "currency": np.random.choice(["EUR", "GBP"]),
            "pay_frequency": np.random.choice(["Monthly", "Bi-Weekly", "Annual"]),
            "hire_date": hire_dates[i],
            "manager_id": np.random.choice([None, 1000, 1005, 1010]),
        })
    with open(CONFIG["input_dir"] / "acquiredco_bamboohr.json", "w", encoding="utf-8") as f:
        json.dump({"employees": acquired}, f)

    # Payroll Excel
    payroll_n = 620
    payroll_df = pd.DataFrame({
        "employee_id": np.random.choice(list(range(1000, 1000 + gt_n)) + list(range(1000, 1000 + ac_n)), payroll_n),
        "name": np.random.choice(["Ama Mensah", "Kojo Asare", "Andre Brown", "Lea Jones", "John Smith"], payroll_n),
        "email": np.random.choice(
            [f"gt{i}@globaltech.com" for i in range(gt_n)] + [f"ac{i}@acquiredco.com" for i in range(ac_n)],
            payroll_n
        ),
        "salary": np.random.choice(["$85,000", "$120,000", "€5,000", "£4,000"], payroll_n),
        "currency": np.random.choice(["USD", "EUR", "GBP"], payroll_n),
        "pay_frequency": np.random.choice(["Annual", "Monthly", "Bi-Weekly"], payroll_n),
        "country": np.random.choice(["USA", "Canada", "UK", "Germany", "India"], payroll_n),
    })
    payroll_df.to_excel(CONFIG["input_dir"] / "adp_payroll.xlsx", index=False)

    # Benefits XML
    root = Element("employees")
    for i in range(300):
        emp = SubElement(root, "employee")
        SubElement(emp, "employee_id").text = str(1000 + i)
        SubElement(emp, "email").text = f"gt{i}@globaltech.com"
        SubElement(emp, "benefits_enrolled").text = np.random.choice(["true", "false"], p=[0.8, 0.2])
        hire_date = pd.Timestamp("2021-01-01") + pd.Timedelta(days=i)
        SubElement(emp, "hire_date").text = hire_date.strftime("%d-%b-%Y")
    ElementTree(root).write(CONFIG["input_dir"] / "medshield_benefits.xml", encoding="utf-8", xml_declaration=True)