# GlobalTech HR Data Integration Pipeline

## Purpose and Business Context
This capstone project builds a multi-source HR data integration pipeline for
GlobalTech Corp after the acquisition of AcquiredCo. The pipeline creates a
unified employee dataset for Day 1 integration planning, benefits eligibility,
payroll migration, and merger compliance reporting.

The pipeline ingests HRIS, payroll, and benefits data; standardizes employee
records; resolves overlapping employee IDs; normalizes salary values to annual
USD; deduplicates records; validates data quality; and exports review-ready
datasets and reports.

## Project Files
| File | Purpose |
|---|---|
| `pipeline.py` | Main orchestration script for the end-to-end pipeline |
| `ingest.py` | Multi-source ingestion and schema alignment |
| `clean.py` | Name, ID, salary, department, and date standardization |
| `dedup.py` | Exact ID, email, fuzzy-match, and ghost employee logic |
| `validate.py` | Data quality checks and pass/fail report generation |
| `visualize.py` | Six-chart EDA and data quality visualization report |
| `generate_data.py` | Synthetic raw data generator if source files are missing |
| `config.py` | Shared paths, validation rules, exchange rates, and mappings |
| `requirements.txt` | Python dependencies |
| `tests/` | Unit tests for cleaning and validation helpers |

## Input Sources
| Source | File | Format | Expected Fields |
|---|---|---|---|
| GlobalTech HRIS | `data/raw/globaltech_workday.csv` | CSV | `employee_id`, `first_name`, `last_name`, `email`, `department_code`, `employment_type`, `country`, `salary`, `currency`, `pay_frequency`, `hire_date`, `manager_id` |
| AcquiredCo HRIS | `data/raw/acquiredco_bamboohr.json` | JSON | top-level `employees` list containing `employee_id`, `first_name`, `last_name`, `email`, `department`, `employment_type`, `country`, `salary`, `currency`, `pay_frequency`, `hire_date`, `manager_id` |
| Combined Payroll | `data/raw/adp_payroll.xlsx` | Excel | `employee_id`, `name`, `email`, `salary`, `currency`, `pay_frequency`, `country` |
| Benefits Provider | `data/raw/medshield_benefits.xml` | XML | `employee_id`, `email`, `benefits_enrolled`, `hire_date` under each `employee` element |

## Output Files
| Output | Format | Description |
|---|---|---|
| `data/processed/golden_employee_dataset.parquet/` | Partitioned Parquet | Unified, cleaned, deduplicated employee dataset partitioned by `company_origin` |
| `data/processed/golden_employee_dataset.csv` | CSV | Easy-to-open copy of the golden employee dataset for review |
| `data/processed/ghost_employees.csv` | CSV | Payroll records with no matching HRIS employee |
| `data/processed/probable_match_review.csv` | CSV | Fuzzy name and hire-date matches requiring HR review |
| `data/processed/quality_report.csv` | CSV | Data quality validation results |
| `data/processed/quality_report.html` | HTML | Browser-friendly data quality summary table |
| `data/processed/hr_integration_report.png` | PNG | 300 DPI visualization report with six charts |
| `logs/pipeline.log` | Log | Ingestion counts, warnings, and pipeline status |

## Golden Dataset Schema
| Column | Data Type | Description | Example |
|---|---|---|---|
| `employee_id` | string | Namespaced employee ID used as the main identifier | `GT-001042` |
| `source_employee_id` | string | Original employee ID from the source system | `1042` |
| `company_origin` | string | Origin company used for partitioning | `GlobalTech` |
| `first_name` | string | Standardized first name | `Ama` |
| `last_name` | string | Standardized last name | `Mensah` |
| `full_name` | string | Combined standardized employee name | `Ama Mensah` |
| `email` | string | Employee email address | `gt42@globaltech.com` |
| `department` | string | Standard department taxonomy value | `Engineering` |
| `department_raw` | string | Original department code or name | `ENG-01` |
| `employment_type` | string | Employment category | `Full-Time` |
| `country` | string | Employee country | `USA` |
| `currency` | string | Original salary currency | `USD` |
| `salary_raw` | string | Original salary string | `$85,000` |
| `salary_amount` | float | Parsed salary amount before annualization | `85000.0` |
| `pay_frequency` | string | Salary pay frequency | `Annual` |
| `salary_annualized_local` | float | Annualized salary in original currency | `85000.0` |
| `salary_usd_annual` | float | Annualized salary converted to USD | `85000.0` |
| `hire_date` | datetime64[ns] | Standardized hire date | `2022-01-15` |
| `manager_id` | string | Namespaced manager employee ID | `GT-001000` |
| `benefits_enrolled` | boolean | Benefits enrollment flag where available | `True` |
| `source_system` | string | Highest-priority surviving source system | `globaltech_hris` |
| `source_systems` | string | Comma-separated source systems contributing to the record | `globaltech_hris,payroll` |
| `dedup_method` | string | Deduplication method used for the output record | `exact_id` |
| `source_priority` | integer | Internal priority used during source conflict resolution | `1` |

## Key Transformation Rules
- GlobalTech and AcquiredCo employee IDs are namespaced as `GT-000000` and
  `AC-000000` to prevent overlap.
- Manager IDs are normalized with the same namespace logic as employee IDs.
- Salaries are parsed from strings, annualized by pay frequency, and converted
  to USD using fixed project rates: USD `1.00`, EUR `1.08`, GBP `1.27`.
- Department values are mapped to a common taxonomy in `config.py`.
- Dates are parsed from `YYYY-MM-DD`, `MM/DD/YYYY`, and `DD-Mon-YYYY` formats.
- Dates before `1970-01-01` or after the run date are set to null for review.
- Exact ID deduplication applies source priority: HRIS, then Payroll, then
  Benefits.
- Fuzzy matches are not auto-merged. They are exported for HR review.
- Payroll records with no HRIS match are exported separately as ghost employees.

## How to Run
1. Create and activate a Python environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the pipeline:
   ```bash
   python pipeline.py
   ```
4. Review generated files in `data/processed/`.

The required golden dataset is the partitioned Parquet folder
`data/processed/golden_employee_dataset.parquet/`. A reviewer-friendly CSV copy
is also exported as `data/processed/golden_employee_dataset.csv`.

If the raw source files are missing, `pipeline.py` calls `generate_data.py` to
create synthetic input data under `data/raw/`.

## Data Quality Gate
The validation report includes checks for required fields, uniqueness, valid
sets, regex formats, salary range, hire date range, and manager referential
integrity.

The pipeline halts if more than two checks fail. The current synthetic data may
produce a salary range warning because some source salary records are below the
configured lower bound of `15000`.

## Known Limitations and Assumptions
- Exchange rates are fixed for the project and are not pulled from a live market
  data source.
- Synthetic data volumes are smaller than the business scenario volumes so the
  project can run quickly in a local lab environment.
- Payroll company origin is inferred from email domain.
- Benefits data only covers GlobalTech employees.
- Fuzzy matching is intentionally conservative and requires manual HR review.
- Salary values that appear implausible are reported by validation, not modified
  automatically.

## Change Log
- v1.1: Fixed repeat-run Parquet overwrite behavior, normalized manager IDs, and
  expanded reviewer documentation.
- v1.0: Initial capstone pipeline implementation.
