# AI-Powered E-Commerce Business Intelligence & Analytics

An end-to-end E-Commerce Business Intelligence project built using Python, SQL, MySQL, Power BI, Streamlit and Google's Gemini AI.

This project transforms Brazilian e-commerce data into meaningful business insights through data engineering, SQL analytics, interactive dashboards and an AI-powered conversational Business Analyst.

---

## Project Overview

The project uses the **Olist Brazilian E-Commerce Public Dataset** to analyze business performance, customer purchasing behavior, product categories, seller performance, delivery efficiency and customer satisfaction.

It combines traditional Business Intelligence with Generative AI, allowing users to explore business data through interactive Power BI dashboards and ask business-related questions using natural language through a Streamlit application powered by Google's Gemini API.

## Key Features

- **ETL Pipeline:** Extracts raw CSV datasets, transforms and validates data using Python and pandas, and loads processed datasets into MySQL.
- **SQL Business Analysis:** 15 analytical queries covering business KPIs, sales trends, customer retention, RFM segmentation, seller performance, delivery analysis and customer reviews.
- **Power BI Dashboard:** Interactive dashboards for business performance, customer analytics, and delivery and review analysis.
- **AI-Powered Business Analyst:** Uses Google's Gemini API and database function calling to answer natural-language business questions using MySQL data.
- **Streamlit Application:** Provides a conversational interface with suggested questions and business KPI metrics.
- **Data Validation:** Performs row-count checks, missing-value analysis, duplicate-key checks and data quality investigations.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and application development |
| Pandas | Data cleaning and transformation |
| SQL | Business analysis and data validation |
| MySQL | Relational database |
| SQLAlchemy | Database connectivity |
| PyMySQL | MySQL database driver |
| Power BI | Interactive dashboards and visualization |
| Streamlit | Interactive web application |
| Google Gemini API | AI-powered business analysis |
| Git & GitHub | Version control and project management |

---

## Project Architecture

The project follows an end-to-end workflow:

```text
Raw Olist CSV Datasets
          |
          v
   Python ETL Pipeline
          |
          v
 Data Cleaning & Transformation
          |
          v
    Data Validation
          |
          v
      MySQL Database
          |
          +----------------------+
          |                      |
          v                      v
    SQL Analysis             Database Tools
          |                      |
          v                      v
   Power BI Dashboard      Gemini AI Function Calling
                                 |
                                 v
                         Streamlit Application
                                 |
                                 v
                      Natural Language Insights
```

---

## Project Structure

```text
E-Commerce Business Intelligence & Analytics/
│
├── ai_business_analyst/
│   ├── database_tools.py
│   └── function_calling.py
│
├── ai_business_analyst_app/
│   ├── assets/
│   │   └── style.css
│   ├── app.py
│   └── styles.py
│
├── data/
│   ├── raw/                 # Local source datasets
│   └── processed/           # Locally processed datasets
│
├── power bi/
│   └── ecommerce_bi_dashboard.pbix
│
├── screenshots/
│   ├── _app_home.png.png
│   ├── _app_answer.png.png
│   ├── _dashboard_overview.png.png
│   ├── _dashboard_customers.png.png
│   └── _dashboard_delivery_reviews.png.png
│
├── scripts/
│   └── etl_pipeline.py
│
├── sql/
│   ├── 01_data_validation.sql
│   └── 02_business_analysis.sql
│
├── src/
│   ├── database.py
│   └── transformations.py
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

*Note: The raw and processed dataset files are excluded from the GitHub repository.*

---

## Dataset

**Olist Brazilian E-Commerce Public Dataset**

The project uses nine datasets:

1. Customers
2. Orders
3. Order Items
4. Order Payments
5. Order Reviews
6. Products
7. Sellers
8. Geolocation
9. Product Category Translation

The datasets contain information about orders, customers, products, sellers, payments, delivery and customer reviews.

---

## ETL Pipeline

The ETL pipeline is implemented using Python and pandas.

It follows three main stages:

**1. Extract**
- Reads the nine source CSV datasets.
- Loads the data into pandas DataFrames.

**2. Transform**
- Cleans and standardizes ZIP code prefixes.
- Removes duplicate geolocation records.
- Validates geographical coordinates.
- Converts date columns into datetime formats.
- Handles selected missing and invalid values.
- Applies dataset-specific transformations.

**3. Load**
- Saves processed datasets locally.
- Loads transformed datasets into MySQL using SQLAlchemy.

Main file: `scripts/etl_pipeline.py`

---

## SQL Business Analysis

The project includes 15 SQL analytical questions organized around business performance and operational insights.

| No. | Business Analysis |
|---|---|
| Q1 | Overall Business Performance |
| Q2 | Monthly Sales Performance |
| Q3 | Top 10 Product Categories by Revenue |
| Q4 | Monthly Customer Cohort Retention |
| Q5 | Overall Repeat Purchase Rate |
| Q6 | Order Status and Cancellation Analysis |
| Q7 | Payment Method Analysis |
| Q8 | RFM Customer Segmentation |
| Q9 | Revenue by Customer Segment |
| Q10 | Seller Performance and Revenue Contribution |
| Q11 | Late Delivery Analysis |
| Q12 | Impact of Delivery Delays on Review Scores |
| Q13 | Customer Review Score Analysis |
| Q14 | Revenue Contribution by State |
| Q15 | Month-over-Month Revenue Growth |

**SQL concepts used:**
- Joins and aggregations
- GROUP BY and HAVING
- CASE statements
- Common Table Expressions (CTEs)
- Subqueries
- Window functions
- RANK, NTILE, LAG and FIRST_VALUE
- Date functions
- Customer cohort analysis
- RFM segmentation

Main SQL files:

- `sql/01_data_validation.sql`
- `sql/02_business_analysis.sql`

---

## Key Business Insights

The analysis generated the following findings:

**1. Overall Business Performance**
- 96,478 delivered orders.
- Approximately R$13.22 million in product revenue.
- 93,358 unique customers.
- Average order value of approximately R$137.04.

**2. Customer Retention**
- Only 3.00% of customers made more than one delivered purchase.
- The business relies heavily on acquiring new customers.

**3. RFM Customer Segmentation**
- Recent and lapsed big spenders represent approximately 47% of customers.
- These customer segments contribute approximately 78% of revenue.
- Converting recent big spenders into repeat buyers represents an important retention opportunity.

**4. Delivery Performance**
- Customer review scores decrease as delivery delays increase.
- On-time or early deliveries average 4.29 stars.
- Orders delayed by 8 or more days average 1.70 stars.

**5. Customer Satisfaction**
- Approximately 77% of reviews received 4–5 stars.
- Approximately 11.5% of reviews received 1 star.

*Revenue is generally calculated using delivered orders and order item prices, excluding freight. Payment analysis uses payment values where specified. Currency: Brazilian Real (R$).*

---

## Power BI Dashboard

The Power BI dashboard provides interactive visual analysis across three main areas:

- **Business Performance Overview:** Overall business KPIs and sales performance.
- **Customer Analytics:** Customer purchasing behavior and customer segmentation.
- **Delivery & Reviews:** Delivery performance and customer satisfaction analysis.

Dashboard file: `power bi/ecommerce_bi_dashboard.pbix`

---

## AI-Powered Business Analyst

The project includes an AI-powered Business Analyst built using Google's Gemini API, Python and database function calling.

The application allows users to ask business questions in natural language and receive answers based on information retrieved from the MySQL database.

**Example business questions:**
- What is the total business revenue?
- Which product categories generate the highest revenue?
- Which states contribute the most to sales?
- What percentage of customers are repeat buyers?
- Which customer segments generate the most revenue?
- Does delivery delay affect customer satisfaction?
- Which sellers contribute the most revenue?

**How it works:**

1. The user enters a business question through the Streamlit interface.
2. Gemini processes the question and uses the available database functions when required.
3. The predefined Python database tools retrieve relevant information from MySQL.
4. Gemini generates a natural-language response based on the retrieved results.
5. The answer is displayed in the Streamlit application.

---

## Application Screenshots

### 1. Streamlit – AI Business Analyst

The Streamlit application provides an interactive conversational interface where users can ask business questions and receive AI-generated answers based on MySQL data.

**Application Home Page**

![Streamlit Application Home](screenshots/_app_home.png.png)

**AI-Generated Business Analysis**

![AI Business Analyst Answer](screenshots/_app_answer.png.png)

### 2. Power BI – Interactive Business Intelligence Dashboard

The Power BI dashboard provides visual insights into e-commerce performance, customer behavior, delivery performance and customer satisfaction.

**Business Performance Overview**

![Power BI Dashboard Overview](screenshots/_dashboard_overview.png.png)

**Customer Analytics Dashboard**

![Power BI Customer Dashboard](screenshots/_dashboard_customers.png.png)

**Delivery and Customer Reviews Dashboard**

![Power BI Delivery and Reviews Dashboard](screenshots/_dashboard_delivery_reviews.png.png)

---

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/AdityaSakhuja18/AI-Powered-E-Commerce-BI-Analytics.git

cd AI-Powered-E-Commerce-BI-Analytics
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and add your own credentials:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=ecommerce_bi

GEMINI_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or expose API keys and database credentials.

### 5. Configure MySQL

Create the database:

```sql
CREATE DATABASE ecommerce_bi;
```

Obtain the Olist source datasets separately and place the nine CSV files inside:

```text
data/raw/
```

Use the filenames expected by the ETL pipeline.

### 6. Run the ETL Pipeline

From the project root, execute:

```bash
python scripts/etl_pipeline.py
```

The pipeline extracts, transforms, validates and loads the datasets into MySQL.

### 7. Execute SQL Analysis

Run the following scripts in your MySQL environment:

```text
sql/01_data_validation.sql
sql/02_business_analysis.sql
```

### 8. Launch the Streamlit Application

```bash
streamlit run ai_business_analyst_app/app.py
```

Open the local URL provided by Streamlit to interact with the AI Business Analyst.

### 9. Open the Power BI Dashboard

Open the following file in Power BI Desktop:

```text
power bi/ecommerce_bi_dashboard.pbix
```

Configure the MySQL connection for your local database if prompted.

---

## Important Notes

- The Olist dataset is not included in this repository. It must be obtained separately.
- A local MySQL database is required to run the complete application.
- A valid Gemini API key is required for AI-powered functionality.
- The Power BI dashboard is included as a `.pbix` file.
- Dataset folders and environment credentials are excluded from GitHub.

---

## Future Improvements

- Expand conversational business analytics.
- Add more advanced business KPIs.
- Improve query performance and database optimization.
- Extend customer behavior and retention analysis.
- Introduce additional AI-powered analytical capabilities.

---

## Author

**Aditya Sakhuja**

GitHub: [AdityaSakhuja18](https://github.com/AdityaSakhuja18)

**Project:** AI-Powered E-Commerce Business Intelligence & Analytics

---

*Combining Data Engineering, SQL Analytics, Business Intelligence and Generative AI to transform e-commerce data into actionable business insights.*
