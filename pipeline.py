from datetime import datetime
import logging
import shutil

from clean import clean_dataframe
from config import CONFIG, ensure_directories
from dedup import deduplicate_email_match, deduplicate_exact_id, detect_ghost_employees, fuzzy_probable_matches
from generate_data import generate_synthetic_data
from ingest import ingest_all_sources
from validate import run_quality_checks
from visualize import generate_visual_report


def setup_logging():
    ensure_directories()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(CONFIG["log_dir"] / "pipeline.log"),
            logging.StreamHandler(),
        ],
    )
    return logging.getLogger(__name__)


logger = setup_logging()


def export_html_quality_report(df, path):
    df.to_html(path, index=False)


def replace_output_path(path):
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def run_pipeline():
    start = datetime.now()
    logger.info("GLOBALTECH HR INTEGRATION PIPELINE STARTED")

    required = [
        CONFIG["input_dir"] / "globaltech_workday.csv",
        CONFIG["input_dir"] / "acquiredco_bamboohr.json",
        CONFIG["input_dir"] / "adp_payroll.xlsx",
        CONFIG["input_dir"] / "medshield_benefits.xml",
    ]
    if not all(p.exists() for p in required):
        logger.info("Raw files missing; generating synthetic data...")
        generate_synthetic_data()

    raw = ingest_all_sources()
    cleaned = clean_dataframe(raw)

    deduped = deduplicate_exact_id(cleaned)
    deduped = deduplicate_email_match(deduped)

    ghost_report = detect_ghost_employees(cleaned)
    probable_matches = fuzzy_probable_matches(cleaned)

    quality_report = run_quality_checks(deduped)
    failed_checks = int((quality_report["status"] == "FAIL").sum())
    if failed_checks > CONFIG["max_failed_checks"]:
        logger.critical(f"Pipeline halted: {failed_checks} checks failed")
        raise RuntimeError("Too many failed quality checks")

    generate_visual_report(deduped, quality_report, CONFIG["output_dir"])

    golden_dataset_path = CONFIG["output_dir"] / "golden_employee_dataset.parquet"
    replace_output_path(golden_dataset_path)
    deduped.to_parquet(
        golden_dataset_path,
        index=False,
        engine="pyarrow",
        partition_cols=["company_origin"],
    )
    deduped.to_csv(CONFIG["output_dir"] / "golden_employee_dataset.csv", index=False)

    ghost_report[["source_employee_id", "full_name", "salary_usd_annual", "ghost_flag_reason"]].rename(
        columns={"source_employee_id": "payroll_employee_id", "full_name": "name"}
    ).to_csv(CONFIG["output_dir"] / "ghost_employees.csv", index=False)

    probable_matches.to_csv(CONFIG["output_dir"] / "probable_match_review.csv", index=False)
    quality_report.to_csv(CONFIG["output_dir"] / "quality_report.csv", index=False)
    export_html_quality_report(quality_report, CONFIG["output_dir"] / "quality_report.html")

    logger.info(f"Pipeline finished in {(datetime.now() - start).total_seconds():.1f}s")


if __name__ == "__main__":
    run_pipeline()
