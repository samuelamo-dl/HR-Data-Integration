import json
import logging
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd

from config import CONFIG, STANDARD_SCHEMA

logger = logging.getLogger(__name__)


def _dead_letter(message: str) -> None:
    logger.warning(f"DEAD LETTER: {message}")


def ingest_globaltech_hris(filepath: Path) -> pd.DataFrame:
    """Load the GlobalTech Workday CSV export.

    Parameters:
        filepath: Path to `globaltech_workday.csv`, encoded as UTF-8.

    Returns:
        A raw DataFrame tagged with `source_system`, `company_origin`, and
        `source_employee_id`. Returns an empty DataFrame and logs a dead-letter
        warning if the file is missing or malformed.
    """
    try:
        df = pd.read_csv(filepath, encoding="utf-8")
        df["source_system"] = "globaltech_hris"
        df["company_origin"] = "GlobalTech"
        df["source_employee_id"] = df["employee_id"].astype(str)
        return df
    except Exception as e:
        _dead_letter(f"Failed to ingest GlobalTech HRIS: {e}")
        return pd.DataFrame()


def ingest_acquiredco_json(filepath: Path, page_size: int = 50) -> pd.DataFrame:
    """Load the AcquiredCo BambooHR JSON export using simulated pagination.

    Parameters:
        filepath: Path to `acquiredco_bamboohr.json`. The file is expected to
            contain a top-level `employees` list.
        page_size: Number of employee records to process per simulated API page.

    Returns:
        A raw DataFrame tagged with `source_system`, `company_origin`, and
        `source_employee_id`. Returns an empty DataFrame and logs a dead-letter
        warning if the file is missing or malformed.
    """
    try:
        raw = json.loads(filepath.read_text(encoding="utf-8"))
        employees = raw.get("employees", [])
        pages = []
        for i in range(0, len(employees), page_size):
            page = employees[i:i + page_size]
            pages.extend(page)
            logger.info(f"Simulated API page {(i // page_size) + 1}: {len(page)} records")
        df = pd.json_normalize(pages)
        df["source_system"] = "acquiredco_hris"
        df["company_origin"] = "AcquiredCo"
        df["source_employee_id"] = df["employee_id"].astype(str)
        return df
    except Exception as e:
        _dead_letter(f"Failed to ingest AcquiredCo JSON: {e}")
        return pd.DataFrame()


def ingest_payroll_excel(filepath: Path) -> pd.DataFrame:
    """Load the combined ADP payroll Excel export.

    Parameters:
        filepath: Path to `adp_payroll.xlsx`.

    Returns:
        A raw DataFrame tagged with `source_system`, inferred `company_origin`,
        and `source_employee_id`. Returns an empty DataFrame and logs a
        dead-letter warning if the file is missing or malformed.
    """
    try:
        df = pd.read_excel(filepath)
        df["source_system"] = "payroll"
        df["company_origin"] = np.where(df["email"].astype(str).str.contains("@acquiredco.com", na=False), "AcquiredCo", "GlobalTech")
        df["source_employee_id"] = df["employee_id"].astype(str)
        return df
    except Exception as e:
        _dead_letter(f"Failed to ingest payroll Excel: {e}")
        return pd.DataFrame()


def ingest_benefits_xml(filepath: Path) -> pd.DataFrame:
    """Load the MedShield benefits XML export.

    Parameters:
        filepath: Path to `medshield_benefits.xml`. The file is expected to
            contain `employee` elements with employee ID, email, enrollment, and
            hire-date children.

    Returns:
        A raw DataFrame tagged with `source_system`, `company_origin`, and
        `source_employee_id`. Returns an empty DataFrame and logs a dead-letter
        warning if the file is missing or malformed.
    """
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        rows = []
        for emp in root.findall("employee"):
            rows.append({
                "employee_id": emp.findtext("employee_id"),
                "email": emp.findtext("email"),
                "benefits_enrolled": emp.findtext("benefits_enrolled"),
                "hire_date": emp.findtext("hire_date"),
            })
        df = pd.DataFrame(rows)
        df["source_system"] = "benefits"
        df["company_origin"] = "GlobalTech"
        df["source_employee_id"] = df["employee_id"].astype(str)
        return df
    except Exception as e:
        _dead_letter(f"Failed to ingest benefits XML: {e}")
        return pd.DataFrame()


def align_schema(df: pd.DataFrame, source_name: str) -> pd.DataFrame:
    """Map source-specific fields to the standard employee schema.

    Mapping decisions:
        - `department_code` and `department` both become `department_raw`; final
          taxonomy mapping happens in `clean.standardize_department`.
        - `salary` becomes `salary_raw` so the original value is retained before
          numeric parsing and currency conversion.
        - Payroll `name` becomes `full_name`; first and last names are derived
          later during cleaning when needed.
        - Missing standard columns are added as nulls so every source can be
          concatenated without dropping fields.

    Parameters:
        df: Raw DataFrame from one ingestion function.
        source_name: Human-readable source label for logging record counts.

    Returns:
        DataFrame containing exactly the configured `STANDARD_SCHEMA` columns.
    """
    mapping = {
        "department_code": "department_raw",
        "department": "department_raw",
        "salary": "salary_raw",
        "name": "full_name",
    }
    df = df.rename(columns={k: v for k, v in mapping.items() if k in df.columns})

    if "full_name" not in df.columns and {"first_name", "last_name"}.issubset(df.columns):
        df["full_name"] = df["first_name"].astype(str) + " " + df["last_name"].astype(str)

    for col in STANDARD_SCHEMA:
        if col not in df.columns:
            df[col] = np.nan

    logger.info(f"{source_name}: {len(df)} records after schema alignment")
    return df[STANDARD_SCHEMA].copy()


def ingest_all_sources() -> pd.DataFrame:
    frames = [
        align_schema(ingest_globaltech_hris(CONFIG["input_dir"] / "globaltech_workday.csv"), "globaltech_hris"),
        align_schema(ingest_acquiredco_json(CONFIG["input_dir"] / "acquiredco_bamboohr.json"), "acquiredco_hris"),
        align_schema(ingest_payroll_excel(CONFIG["input_dir"] / "adp_payroll.xlsx"), "payroll"),
        align_schema(ingest_benefits_xml(CONFIG["input_dir"] / "medshield_benefits.xml"), "benefits"),
    ]
    frames = [f for f in frames if not f.empty]
    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=STANDARD_SCHEMA)
    logger.info(f"Combined ingestion total: {len(combined)}")
    return combined
