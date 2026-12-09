import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

# Load database credentials from the .env file
load_dotenv()

# Build the MySQL connection using environment variables
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(
    connection_url,
    pool_pre_ping=True
)


def load_datasets_to_mysql(datasets):
    logging.info("Starting MySQL data loading.")

    for name, df in datasets.items():
        logging.info(f"Loading {name} into MySQL.")

        # Load each processed dataset as a MySQL table
        df.to_sql(
            name=name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=5000
        )

        logging.info(
            f"{name}: {len(df)} rows loaded successfully."
        )

    logging.info("All datasets loaded into MySQL successfully.")


if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT DATABASE()")
            )

            print("Database connected successfully!")
            print("Connected database:", result.scalar())

    except Exception as e:
        print("Database connection failed:", e)