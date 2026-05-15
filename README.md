# GlobalTech HR Data Integration Pipeline

## Overview
This project builds a multi-source HR data integration pipeline for GlobalTech Corp
following the acquisition of AcquiredCo. It ingests employee data from HRIS, payroll,
and benefits systems, cleans and standardizes records, resolves overlapping IDs,
normalizes salary to USD annual values, deduplicates records, validates data quality,
and produces a golden employee dataset.

## Input Sources
- `data/raw/globaltech_workday.csv` — GlobalTech HRIS CSV
- `data/raw/acquiredco_bamboohr.json` — AcquiredCo paginated-style JSON
- `data/raw/adp_payroll.xlsx` — Combined payroll Excel export
- `data/raw/medshield_benefits.xml` — Benefits provider XML export

## Outputs
- `data/processed/golden_employee_dataset.parquet`
- `data/processed/ghost_employees.csv`
- `data/processed/probable_match_review.csv`
- `data/processed/quality_report.csv`
- `data/processed/quality_report.html`
- `data/processed/hr_integration_report.png`

## How to Run
1. Install dependencies:
   `pip install -r requirements.txt`
2. Run the pipeline:
   `python pipeline.py`

## Assumptions
- Exchange rates are fixed for the project.
- AcquiredCo ID overlap is handled by namespacing.
- Fuzzy matches are reviewed manually and not auto-merged.

## Change Log
- v1.0: Initial capstone pipeline implementation