import pandas as pd
import logging
import sys
from pathlib import Path

# Set the project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Add the project root so src modules can be imported
sys.path.insert(0, str(BASE_DIR))

from src.transformations import apply_transformations
from src.database import load_datasets_to_mysql


# Raw CSV files used in the ETL process
FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}


def extract_data():
    datasets = {}

    for name, filename in FILES.items():
        file_path = RAW_DIR / filename

        logging.info(f"Extracting {filename}")

        # Stop the pipeline if a required CSV file is missing
        if not file_path.exists():
            raise FileNotFoundError(
                f"Raw dataset not found: {file_path}"
            )

        datasets[name] = pd.read_csv(file_path)

    logging.info("Data extraction completed.")

    return datasets


def transform_data(datasets):
    logging.info("Starting data transformation.")

    transformed_datasets = apply_transformations(datasets)

    logging.info("Data transformation completed.")

    return transformed_datasets


def validate_data(datasets):
    logging.info("Starting data validation.")

    for name, df in datasets.items():

        # Check that each dataset contains data
        if df.empty:
            raise ValueError(f"{name} dataset is empty.")

        logging.info(
            f"{name}: {len(df)} rows, {len(df.columns)} columns"
        )

        # Log missing values for each dataset
        missing_values = df.isnull().sum().sum()

        logging.info(
            f"{name}: {missing_values} missing values"
        )

    logging.info("Data validation completed.")


def save_processed_data(datasets):
    logging.info("Saving processed datasets.")

    for name, df in datasets.items():
        output_path = PROCESSED_DIR / f"{name}_processed.csv"

        df.to_csv(output_path, index=False)

        logging.info(f"Saved {output_path.name}")

    logging.info("Processed datasets saved successfully.")


def load_data(datasets):
    logging.info("Loading datasets into MySQL.")

    load_datasets_to_mysql(datasets)

    logging.info("MySQL data loading completed.")


def main():
    try:
        logging.info("ETL pipeline started.")

        # Run the ETL steps in order
        raw_datasets = extract_data()

        transformed_datasets = transform_data(raw_datasets)

        validate_data(transformed_datasets)

        save_processed_data(transformed_datasets)

        load_data(transformed_datasets)

        logging.info("ETL pipeline completed successfully.")

    except Exception:
        logging.exception("ETL pipeline failed.")
        raise


if __name__ == "__main__":
    main()