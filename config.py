from pathlib import Path

CONFIG = {
    "input_dir": Path("data/raw"),
    "output_dir": Path("data/processed"),
    "log_dir": Path("logs"),
    "quality_threshold": 0.95,
    "max_failed_checks": 2,
    "valid_employment_types": ["Full-Time", "Part-Time", "Contractor"],
    "valid_currencies": ["USD", "EUR", "GBP"],
    "email_regex": r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
    "employee_id_regex": r"^(GT|AC)-\d{6}$",
    "exchange_rates_to_usd": {
        "USD": 1.0,
        "EUR": 1.08,
        "GBP": 1.27,
    },
    "source_priority": {
        "globaltech_hris": 1,
        "acquiredco_hris": 1,
        "payroll": 2,
        "benefits": 3,
    },
}

STANDARD_SCHEMA = [
    "employee_id",
    "source_employee_id",
    "company_origin",
    "first_name",
    "last_name",
    "full_name",
    "email",
    "department",
    "department_raw",
    "employment_type",
    "country",
    "currency",
    "salary_raw",
    "salary_amount",
    "pay_frequency",
    "salary_usd_annual",
    "hire_date",
    "manager_id",
    "benefits_enrolled",
    "source_system",
]

DEPARTMENT_MAP = {
    "ENG-01": "Engineering",
    "ENG-02": "Engineering",
    "MKT-03": "Marketing",
    "FIN-01": "Finance",
    "HR-01": "Human Resources",
    "OPS-01": "Operations",
    "Engineering": "Engineering",
    "Marketing": "Marketing",
    "Finance": "Finance",
    "HR": "Human Resources",
    "Human Resources": "Human Resources",
    "Operations": "Operations",
    "Sales": "Sales",
    "Product": "Product",
}

COUNTRY_TO_REGION = {
    "USA": "North America",
    "Canada": "North America",
    "UK": "Europe",
    "Germany": "Europe",
    "France": "Europe",
    "Ghana": "Africa",
    "Nigeria": "Africa",
    "India": "Asia",
}

def ensure_directories() -> None:
    for p in [CONFIG["input_dir"], CONFIG["output_dir"], CONFIG["log_dir"]]:
        p.mkdir(parents=True, exist_ok=True)