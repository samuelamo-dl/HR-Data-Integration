from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from config import CONFIG


def generate_visual_report(df: pd.DataFrame, quality_report: pd.DataFrame, output_dir):
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 3, figsize=(20, 12))
    fig.suptitle(
        f"GlobalTech HR Integration Report\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        fontsize=16,
        fontweight="bold"
    )

    # 1
    dept_counts = df["department"].value_counts().sort_values()
    axes[0, 0].barh(dept_counts.index, dept_counts.values)
    axes[0, 0].set_title("Headcount by Department")
    axes[0, 0].set_xlabel("Headcount")
    axes[0, 0].text(0.01, -0.18, "Source: Unified employee dataset", transform=axes[0, 0].transAxes, fontsize=8)

    # 2
    country_counts = df["country"].value_counts()
    axes[0, 1].bar(country_counts.index, country_counts.values)
    axes[0, 1].set_title("Headcount by Country")
    axes[0, 1].set_ylabel("Headcount")
    axes[0, 1].tick_params(axis="x", rotation=45)
    axes[0, 1].text(0.01, -0.18, "Source: Unified employee dataset", transform=axes[0, 1].transAxes, fontsize=8)

    # 3
    sns.boxplot(data=df, x="employment_type", y="salary_usd_annual", ax=axes[0, 2])
    axes[0, 2].set_title("Salary Distribution by Employment Type")
    axes[0, 2].tick_params(axis="x", rotation=20)
    axes[0, 2].text(0.01, -0.18, "Source: Payroll + HRIS", transform=axes[0, 2].transAxes, fontsize=8)

    # 4
    tenure_years = ((pd.Timestamp.today() - df["hire_date"]).dt.days / 365.25).dropna()
    axes[1, 0].hist(tenure_years, bins=20)
    axes[1, 0].set_title("Tenure Distribution")
    axes[1, 0].set_xlabel("Years")
    axes[1, 0].set_ylabel("Employees")
    axes[1, 0].text(0.01, -0.18, "Source: Hire dates", transform=axes[1, 0].transAxes, fontsize=8)

    # 5
    benefits_rate = df.groupby("department")["benefits_enrolled"].mean().dropna().sort_values()
    axes[1, 1].bar(benefits_rate.index, benefits_rate.values)
    axes[1, 1].set_title("Benefits Enrollment Rate by Department")
    axes[1, 1].tick_params(axis="x", rotation=45)
    axes[1, 1].set_ylabel("Enrollment Rate")
    axes[1, 1].text(0.01, -0.18, "Source: Benefits provider", transform=axes[1, 1].transAxes, fontsize=8)

    # 6
    qr = quality_report.copy()
    x = range(len(qr))
    axes[1, 2].bar(x, qr["passed"], label="Passed")
    axes[1, 2].bar(x, qr["failed"], bottom=qr["passed"], label="Failed")
    axes[1, 2].set_title("Data Quality Summary")
    axes[1, 2].set_xticks(list(x))
    axes[1, 2].set_xticklabels(qr["check"], rotation=90, fontsize=8)
    axes[1, 2].legend()
    axes[1, 2].text(0.01, -0.18, "Source: Validation report", transform=axes[1, 2].transAxes, fontsize=8)

    plt.tight_layout()
    out = output_dir / "hr_integration_report.png"
    plt.savefig(out, dpi=300, bbox_inches="tight")
    plt.close()