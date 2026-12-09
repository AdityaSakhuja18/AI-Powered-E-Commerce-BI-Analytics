import pandas as pd
import numpy as np


def transform_customers(df):
    df = df.copy()

    # Keep ZIP codes as five-digit strings to preserve leading zeros.
    df["customer_zip_code_prefix"] = (
        df["customer_zip_code_prefix"]
        .astype(str)
        .str.zfill(5)
    )

    return df


def transform_geolocation(df):
    df = df.copy()

    # Remove duplicate location records.
    df = df.drop_duplicates()

    # Keep coordinates within the approximate boundaries of Brazil.
    df = df[
        (df["geolocation_lat"] >= -34) &
        (df["geolocation_lat"] <= 6) &
        (df["geolocation_lng"] >= -74) &
        (df["geolocation_lng"] <= -34)
    ].copy()

    df["geolocation_zip_code_prefix"] = (
        df["geolocation_zip_code_prefix"]
        .astype(str)
        .str.zfill(5)
    )

    return df


def transform_order_items(df):
    df = df.copy()

    # Convert the shipping date column to datetime.
    df["shipping_limit_date"] = pd.to_datetime(
        df["shipping_limit_date"]
    )

    return df


def transform_order_payments(df):
    df = df.copy()

    # Replace undefined payment types with a consistent value.
    df["payment_type"] = (
        df["payment_type"].replace(
            "not_defined", "unknown"
        )
    )

    return df


def transform_order_reviews(df):
    df = df.copy()

    date_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    # Handle invalid date values without stopping the pipeline.
    for col in date_columns:
        df[col] = pd.to_datetime(
            df[col],
            errors="coerce"
        )

    return df


def transform_orders(df):
    df = df.copy()

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for col in date_columns:
        df[col] = pd.to_datetime(df[col])

    return df


def transform_products(df):
    df = df.copy()

    # Treat zero product weight as missing data.
    df["product_weight_g"] = (
        df["product_weight_g"].replace(0, np.nan)
    )

    integer_cols = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    # Use nullable integers so missing values are preserved.
    df[integer_cols] = df[integer_cols].astype("Int64")

    return df


def transform_sellers(df):
    df = df.copy()

    df["seller_zip_code_prefix"] = (
        df["seller_zip_code_prefix"]
        .astype(str)
        .str.zfill(5)
    )

    return df


def transform_category_translation(df):
    return df.copy()


def apply_transformations(datasets):

    transformations = {
        "customers": transform_customers,
        "geolocation": transform_geolocation,
        "order_items": transform_order_items,
        "order_payments": transform_order_payments,
        "order_reviews": transform_order_reviews,
        "orders": transform_orders,
        "products": transform_products,
        "sellers": transform_sellers,
        "category_translation": transform_category_translation
    }

    transformed_datasets = {}

    for name, df in datasets.items():

        transformed_df = transformations[name](df)

        transformed_datasets[name] = transformed_df

    return transformed_datasets