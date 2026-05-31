import logging
import re
import unicodedata
from datetime import datetime

import numpy as np
import pandas as pd

from config import CONFIG, DEPARTMENT_MAP

logger = logging.getLogger(__name__)


def normalize_unicode_text(value):
    if pd.isna(value):
        return np.nan
    value = str(value).strip()
    value = unicodedata.normalize("NFKC", value)
    return value


def standardize_name(value):
    if pd.isna(value):
        return np.nan
    value = normalize_unicode_text(value)
    return value.title()


def namespace_employee_id(source_employee_id, company_origin):
    if pd.isna(source_employee_id):
        return np.nan
    prefix = "GT" if company_origin == "GlobalTech" else "AC"
    raw_id = str(source_employee_id).strip()
    if re.fullmatch(r"\d+(\.0+)?", raw_id):
        digits = str(int(float(raw_id)))
    else:
        digits = re.sub(r"[^\d]", "", raw_id)
    if digits == "":
        return np.nan
    return f"{prefix}-{int(digits):06d}"


def parse_salary_amount(raw):
    if pd.isna(raw):
        return np.nan
    raw = str(raw).strip()
    digits = re.sub(r"[^\d.]", "", raw.replace(",", ""))
    return float(digits) if digits else np.nan


def annualize_salary(amount, pay_frequency):
    if pd.isna(amount):
        return np.nan
    if pay_frequency == "Annual":
        return amount
    if pay_frequency == "Monthly":
        return amount * 12
    if pay_frequency == "Bi-Weekly":
        return amount * 26
    return amount


def convert_salary_to_usd(amount, currency):
    if pd.isna(amount) or pd.isna(currency):
        return np.nan
    rate = CONFIG["exchange_rates_to_usd"].get(currency)
    return amount * rate if rate else np.nan


def standardize_department(series: pd.Series) -> pd.Series:
    mapped = series.map(DEPARTMENT_MAP)
    unmapped = series[mapped.isna() & series.notna()].drop_duplicates().tolist()
    if unmapped:
        logger.warning(f"Unmapped departments for review: {unmapped}")
    return mapped


def parse_mixed_date(value):
    if pd.isna(value):
        return pd.NaT
    value = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"):
        try:
            return pd.to_datetime(datetime.strptime(value, fmt))
        except ValueError:
            continue
    return pd.to_datetime(value, errors="coerce")


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "full_name" in df.columns:
        name_parts = df["full_name"].astype(str).str.split(n=1, expand=True)
        df["first_name"] = df["first_name"].fillna(name_parts[0] if 0 in name_parts.columns else np.nan)
        df["last_name"] = df["last_name"].fillna(name_parts[1] if 1 in name_parts.columns else np.nan)

    df["first_name"] = df["first_name"].apply(standardize_name)
    df["last_name"] = df["last_name"].apply(standardize_name)
    df["full_name"] = (df["first_name"].fillna("") + " " + df["last_name"].fillna("")).str.strip()

    df["employee_id"] = df.apply(
        lambda r: namespace_employee_id(r["source_employee_id"], r["company_origin"]),
        axis=1,
    )
    df["manager_id"] = df.apply(
        lambda r: namespace_employee_id(r["manager_id"], r["company_origin"]),
        axis=1,
    )

    df["salary_amount"] = df["salary_raw"].apply(parse_salary_amount)
    df["salary_annualized_local"] = df.apply(
        lambda r: annualize_salary(r["salary_amount"], r["pay_frequency"]),
        axis=1,
    )
    df["salary_usd_annual"] = df.apply(
        lambda r: convert_salary_to_usd(r["salary_annualized_local"], r["currency"]),
        axis=1,
    )

    df["department"] = standardize_department(df["department_raw"])
    df["hire_date"] = df["hire_date"].apply(parse_mixed_date)

    today = pd.Timestamp.today().normalize()
    invalid_dates = (df["hire_date"] < pd.Timestamp("1970-01-01")) | (df["hire_date"] > today)
    df.loc[invalid_dates, "hire_date"] = pd.NaT

    if "benefits_enrolled" in df.columns:
        df["benefits_enrolled"] = df["benefits_enrolled"].map(
            {"true": True, "false": False, True: True, False: False}
        )

    return df
