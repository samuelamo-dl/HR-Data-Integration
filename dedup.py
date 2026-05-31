import pandas as pd
from rapidfuzz import fuzz

from config import CONFIG


def deduplicate_exact_id(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["source_priority"] = df["source_system"].map(CONFIG["source_priority"]).fillna(99)
    df = df.sort_values("source_priority")

    def merge_group(group):
        best = group.iloc[0].copy()
        best["employee_id"] = group.name
        for col in group.columns:
            if pd.isna(best.get(col)):
                non_null = group[col].dropna()
                if len(non_null) > 0:
                    best[col] = non_null.iloc[0]
        best["source_systems"] = ",".join(group["source_system"].astype(str).unique())
        best["dedup_method"] = "exact_id" if len(group) > 1 else "single_source"
        return best

    return (
        df.groupby("employee_id", sort=False)
        .apply(merge_group)
        .reset_index(drop=True)
    )


def deduplicate_email_match(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    email_mask = df["email"].notna()
    grouped = df[email_mask].groupby("email", sort=False)

    rows = []
    used_indices = set()
    for _, group in grouped:
        if len(group) > 1:
            best = group.iloc[0].copy()
            best["source_systems"] = ",".join(group["source_system"].astype(str).unique())
            best["dedup_method"] = "email_match"
            rows.append(best)
            used_indices.update(group.index.tolist())

    unmatched = df[~df.index.isin(used_indices)].copy()
    return pd.concat([pd.DataFrame(rows), unmatched], ignore_index=True)


def detect_ghost_employees(df: pd.DataFrame) -> pd.DataFrame:
    payroll = df[df["source_system"] == "payroll"].copy()
    hris_ids = set(df[df["source_system"].isin(["globaltech_hris", "acquiredco_hris"])]["employee_id"].dropna())
    ghosts = payroll[~payroll["employee_id"].isin(hris_ids)].copy()
    ghosts["ghost_employee"] = True
    ghosts["ghost_flag_reason"] = "Payroll record has no matching HRIS employee"
    return ghosts


def fuzzy_probable_matches(df: pd.DataFrame) -> pd.DataFrame:
    candidates = df.dropna(subset=["first_name", "last_name", "hire_date"]).copy()
    candidates["name_key"] = (
        candidates["first_name"].astype(str).str.lower() + " " + candidates["last_name"].astype(str).str.lower()
    )

    review_rows = []
    rows = candidates.reset_index(drop=True)

    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            d1 = rows.loc[i, "hire_date"]
            d2 = rows.loc[j, "hire_date"]
            if abs((d1 - d2).days) > 30:
                continue
            score = fuzz.ratio(rows.loc[i, "name_key"], rows.loc[j, "name_key"])
            if score >= 88 and rows.loc[i, "employee_id"] != rows.loc[j, "employee_id"]:
                review_rows.append({
                    "record_1_id": rows.loc[i, "employee_id"],
                    "record_2_id": rows.loc[j, "employee_id"],
                    "similarity_score": score,
                    "hire_date_diff_days": abs((d1 - d2).days),
                    "recommended_action": "Review probable duplicate",
                })

    return pd.DataFrame(review_rows)
