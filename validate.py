from datetime import datetime

import pandas as pd

from config import CONFIG


class DataQualityValidator:
    def __init__(self, df: pd.DataFrame, threshold: float = 0.95):
        self.df = df
        self.threshold = threshold
        self.results = []

    def _record(self, check, description, failed, total):
        pass_rate = 1 - (failed / total) if total > 0 else 1.0
        result = {
            "check": check,
            "description": description,
            "total": total,
            "passed": total - failed,
            "failed": failed,
            "pass_rate": round(pass_rate, 4),
            "status": "PASS" if pass_rate >= self.threshold else "FAIL",
        }
        self.results.append(result)
        return result

    def check_not_null(self, column, description):
        failed = int(self.df[column].isna().sum())
        return self._record(f"NOT NULL: {column}", description, failed, len(self.df))

    def check_unique(self, column, description):
        non_null = self.df[column].dropna()
        failed = int(non_null.duplicated().sum())
        return self._record(f"UNIQUE: {column}", description, failed, len(non_null))

    def check_values_in_set(self, column, valid_values, description):
        non_null = self.df[column].dropna()
        failed = int((~non_null.isin(valid_values)).sum())
        return self._record(f"VALUES IN SET: {column}", description, failed, len(non_null))

    def check_regex(self, column, pattern, description):
        non_null = self.df[column].dropna().astype(str)
        failed = int((~non_null.str.match(pattern, na=False)).sum())
        return self._record(f"REGEX: {column}", description, failed, len(non_null))

    def check_numeric_range(self, column, lower, upper, description):
        non_null = self.df[column].dropna()
        failed = int((~non_null.between(lower, upper)).sum())
        return self._record(f"NUMERIC RANGE: {column}", description, failed, len(non_null))

    def check_date_range(self, column, min_date, max_date, description):
        non_null = self.df[column].dropna()
        failed = int((~non_null.between(pd.Timestamp(min_date), pd.Timestamp(max_date))).sum())
        return self._record(f"DATE RANGE: {column}", description, failed, len(non_null))

    def check_manager_exists(self, description):
        non_null = self.df["manager_id"].dropna().astype(str)
        all_ids = set(self.df["employee_id"].dropna().astype(str))
        failed = int((~non_null.isin(all_ids)).sum())
        return self._record("REFERENTIAL INTEGRITY: manager_id", description, failed, len(non_null))

    def generate_report(self):
        return pd.DataFrame(self.results)


def run_quality_checks(df: pd.DataFrame) -> pd.DataFrame:
    v = DataQualityValidator(df, threshold=CONFIG["quality_threshold"])
    v.check_not_null("employee_id", "Employee ID must exist")
    v.check_not_null("first_name", "First name must exist")
    v.check_not_null("last_name", "Last name must exist")
    v.check_not_null("email", "Email must exist")
    v.check_not_null("department", "Department must exist")
    v.check_not_null("country", "Country must exist")
    v.check_unique("email", "Email must be unique post-dedup")
    v.check_unique("employee_id", "Employee ID must be unique post-dedup")
    v.check_values_in_set("employment_type", CONFIG["valid_employment_types"], "Employment type must be valid")
    v.check_values_in_set("currency", CONFIG["valid_currencies"], "Currency must be valid")
    v.check_regex("email", CONFIG["email_regex"], "Email format must be valid")
    v.check_regex("employee_id", CONFIG["employee_id_regex"], "Employee ID format must be valid")
    v.check_numeric_range("salary_usd_annual", 15000, 2000000, "Salary must be within plausible range")
    v.check_date_range("hire_date", "1970-01-01", datetime.now().strftime("%Y-%m-%d"), "Hire date must be valid")
    v.check_manager_exists("Manager ID must refer to an existing employee")
    return v.generate_report()