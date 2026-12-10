<div align="center">

# 📊 AI-Powered E-Commerce Business Intelligence & Analytics

**From raw CSVs to dashboards and an AI analyst that answers business questions in plain English.**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-Function%20Calling-4285F4?logo=google&logoColor=white)

[Key Numbers](#-key-numbers) · [Findings](#-key-business-insights) · [Dashboard](#-power-bi-dashboard) · [AI Analyst](#-ai-business-analyst) · [Run it](#-installation-and-setup)

</div>

---

## 📌 Project Overview

This project analyses the **Olist Brazilian E-Commerce Public Dataset** (about 100K orders) to answer three business questions:

1. **Where does revenue come from?**
2. **Which customers are worth keeping?**
3. **How does delivery performance affect customer satisfaction?**

It covers the full analytics workflow: a Python ETL pipeline, MySQL, 15 SQL analyses, a 3-page Power BI dashboard, and a Streamlit app where Gemini answers questions using pre-written, read-only SQL functions.

---

## 🔢 Key Numbers

Delivered orders only. Revenue is product revenue and excludes freight. Currency: Brazilian real (R$).

| Metric | Value |
|---|---|
| Revenue | **R$13.22M** |
| Delivered orders | **96,478** |
| Unique customers | **93,358** |
| Average order value | **R$137.04** |
| Repeat purchase rate | **3.00%** (2,801 customers) |
| Cancellation rate | 0.63% of all orders |
| Late deliveries | 8.11% of delivered orders (8.9 days late on average) |

---

## 💡 Key Business Insights

<details open>
<summary><b>1. Growth comes from new buyers, not repeat buyers</b></summary>

- Only **3.00%** of customers placed more than one delivered order (about 1.03 orders per customer).
- The business depends on acquiring new customers.
</details>

<details open>
<summary><b>2. Two big-spender segments carry the revenue</b></summary>

- Recent Big Spenders (22,289 customers) generate **39.05%** of revenue.
- Lapsed Big Spenders (22,046 customers) generate **38.97%**.
- Together they are about 47% of customers and about 78% of revenue.
</details>

<details open>
<summary><b>3. Late delivery destroys review scores</b></summary>

| Delivery | Avg review score |
|---|---|
| On time or early | **4.29** |
| 1-3 days late | 3.29 |
| 4-7 days late | 2.10 |
| 8+ days late | **1.70** |

</details>

<details>
<summary><b>4. Reviews are polarised</b></summary>

- About 77% of reviews are 4 or 5 stars (5 stars: 57.78%).
- 11.51% of reviews are 1 star.
</details>

### ✅ Recommendations

| # | Action | Why |
|---|---|---|
| 1 | **Fix late deliveries first.** Set more realistic delivery estimates, flag slow sellers, and warn customers early when an order will be late. | Scores fall from 4.29 to 1.70 as delays grow. |
| 2 | **Run a second-purchase campaign** for the 22,289 Recent Big Spenders after an on-time delivery. | They bring 39% of revenue, but only 3% of customers reorder. |

---

## 🏗️ Project Architecture

```mermaid
flowchart TD
    A[Raw Olist CSV files] --> B[Python ETL: pandas + SQLAlchemy]
    B --> C[Cleaning and validation]
    C --> D[(MySQL database)]
    D --> E[SQL analysis: 15 queries]
    D --> F[20 read-only Python functions]
    E --> G[Power BI dashboard: 3 pages]
    F --> H[Gemini function calling]
    H --> I[Streamlit AI Business Analyst]
```

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python, pandas | ETL, cleaning and transformation |
| SQLAlchemy, PyMySQL | Database connection |
| MySQL | Central database |
| SQL | Business analysis and data validation |
| Power BI | Interactive dashboard |
| Google Gemini API | Chooses which SQL function to run and explains the result |
| Streamlit | Chat interface |
| Git and GitHub | Version control |

---

## 📁 Project Structure

<details>
<summary><b>Click to expand</b></summary>

```text
E-Commerce Business Intelligence & Analytics/
│
├── ai_business_analyst/
│   ├── database_tools.py        # 20 read-only SQL functions
│   └── function_calling.py      # Gemini function calling
│
├── ai_business_analyst_app/
│   ├── assets/style.css         # Dark theme
│   ├── app.py                   # Streamlit logic
│   └── styles.py                # Loads the CSS, small UI helpers
│
├── data/                        # Not on GitHub (raw and processed)
├── power bi/
│   └── ecommerce_bi_dashboard.pbix
├── screenshots/
├── scripts/
│   └── etl_pipeline.py
├── sql/
│   ├── 01_data_validation.sql
│   └── 02_business_analysis.sql
├── src/
│   ├── database.py
│   └── transformations.py
├── .env                         # Not on GitHub
├── .gitignore
├── README.md
└── requirements.txt
```

</details>

---

## 🗂️ Dataset

**Olist Brazilian E-Commerce Public Dataset** (Kaggle), nine tables: customers, orders, order items, payments, reviews, products, sellers, geolocation and product category translation.

> The dataset is not included in this repository. Download it from Kaggle and place the CSV files in `data/raw/`.

Data credit: Olist Brazilian E-Commerce Public Dataset by Olist, via Kaggle.

---

## ⚙️ ETL Pipeline

| Stage | What happens |
|---|---|
| **Extract** | Reads the nine CSV files into pandas DataFrames. |
| **Transform** | Standardises ZIP code prefixes, removes duplicate geolocation rows, validates coordinates, converts dates, handles selected missing and invalid values. |
| **Load** | Saves processed files locally and loads them into MySQL with SQLAlchemy. |

Main file: `scripts/etl_pipeline.py`

---

## 🧮 SQL Business Analysis

<details>
<summary><b>The 15 analytical questions</b></summary>

| No. | Business analysis |
|---|---|
| Q1 | Overall business performance |
| Q2 | Monthly sales performance |
| Q3 | Top 10 product categories by revenue |
| Q4 | Monthly customer cohort retention |
| Q5 | Overall repeat purchase rate |
| Q6 | Order status and cancellation analysis |
| Q7 | Payment method analysis |
| Q8 | RFM customer segmentation |
| Q9 | Revenue by customer segment |
| Q10 | Seller performance and revenue contribution |
| Q11 | Late delivery analysis |
| Q12 | Impact of delivery delays on review scores |
| Q13 | Customer review score analysis |
| Q14 | Revenue contribution by state |
| Q15 | Month-over-month revenue growth |

</details>

**SQL concepts used:** joins, GROUP BY / HAVING, CASE, CTEs, subqueries, window functions (RANK, NTILE, LAG, FIRST_VALUE), date functions, cohort analysis, RFM segmentation.

Files: `sql/01_data_validation.sql` and `sql/02_business_analysis.sql`

---

## 📈 Power BI Dashboard

Three pages with the same header, tabs and colour theme. The `.pbix` file is in `power bi/`.

| 1. Overview | 2. Customers | 3. Delivery & Reviews |
|:---:|:---:|:---:|
| ![Overview](screenshots/_dashboard_overview.png) | ![Customers](screenshots/_dashboard_customers.png) | ![Delivery and Reviews](screenshots/_dashboard_delivery_reviews.png) |
| Revenue, orders, trends | Repeat rate and RFM segments | Delivery delay vs review score |

---

## 🤖 AI Business Analyst

Ask a business question in plain English. **Gemini never writes SQL.** It only chooses one of 20 pre-written, read-only SQL functions, and the answer is built from the numbers that function returns from MySQL.

| Home | Answers |
|:---:|:---:|
| ![App home](screenshots/_app_home.png) | ![App answer](screenshots/_app_answer.png) |

### How it works

1. You type a question (or click a suggested one) in the Streamlit app.
2. Gemini reads the question and picks the matching database function.
3. The function runs a fixed, read-only SQL query on MySQL.
4. Gemini explains the returned numbers in plain English.

<details>
<summary><b>The 20 database functions</b></summary>

| Area | Functions |
|---|---|
| Business overview | total orders, total revenue, average order value, order status summary, cancellation rate |
| Revenue and trends | monthly revenue, monthly revenue growth, top categories, revenue by state, top sellers |
| Customers | top customers, repeat purchase rate, revenue by customer segment |
| Delivery and payments | average delivery time, late delivery rate, average freight cost, payment method summary |
| Reviews | review summary, review score by delivery delay, category review scores |

</details>

<details>
<summary><b>Try these questions</b></summary>

- How many delivered orders are there?
- What share of customers bought more than once?
- Which customer segment brings the most revenue?
- What is the average review score for orders that arrive 8 or more days late?
- Which state generates the highest revenue?
- What are the top 5 product categories by revenue?
- What is the late delivery rate?
- Which payment method is used the most?

</details>

### 🧪 Accuracy test

The AI Business Analyst was evaluated using 10 business questions. Its responses were compared against independently executed SQL queries in MySQL to validate the accuracy of the results.

| # | Question | SQL result | Match |
|---|---|---|---|
| 1 | Delivered orders | 96,478 | ✅ |
| 2 | Total revenue | about R$13.22M | ✅ |
| 3 | Average order value | R$137.04 | ✅ |
| 4 | Share of repeat customers | 3.00% | ✅ |
| 5 | Segment with most revenue | Recent Big Spenders (39.05%) | ✅ |
| 6 | Review score, 8+ days late | 1.70 | ✅ |
| 7 | Review score, on time | 4.29 | ✅ |
| 8 | State with highest revenue | SP | ✅ |
| 9 | Share of 1-star reviews | 11.51% | ✅ |
| 10 | Review score distribution | 5★ 57.78%, 1★ 11.51% | ✅ |

**Result:** 10 out of 10 answers matched the corresponding SQL results (100% match in this test).

> **Note:** This validation covers the 10 selected test questions and does not guarantee accuracy for every possible question.

### Limits

- No memory between questions, so each question must be complete.
- The free Gemini API has usage limits, so answers can pause when the quota is used up.
- It can answer only what the 20 functions cover.

---

## 🚀 Installation and Setup

<details>
<summary><b>Step-by-step instructions</b></summary>

**1. Clone the repository**

```bash
git clone https://github.com/AdityaSakhuja18/AI-Powered-E-Commerce-BI-Analytics.git
cd AI-Powered-E-Commerce-BI-Analytics
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Create a `.env` file in the project root**

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=ecommerce_bi

GEMINI_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or expose API keys and database credentials.

**5. Create the database and add the data**

```sql
CREATE DATABASE ecommerce_bi;
```

Download the Olist CSV files and place them in `data/raw/`.

**6. Run the ETL pipeline**

```bash
python scripts/etl_pipeline.py
```

**7. Run the SQL analysis**

Run `sql/01_data_validation.sql` and `sql/02_business_analysis.sql` in MySQL.

**8. Test the database functions**

```bash
python -m ai_business_analyst.database_tools
```

**9. Start the Streamlit app**

```bash
streamlit run ai_business_analyst_app/app.py
```

**10. Open the dashboard**

Open `power bi/ecommerce_bi_dashboard.pbix` in Power BI Desktop and point it at your local MySQL database if prompted.

</details>

---

## 📝 Data Notes

- Revenue uses delivered orders and item prices, and excludes freight.
- Customers are counted by `customer_unique_id`, because `customer_id` changes with every order.
- "Late" means delivered after the estimated date (8.11% of delivered orders). The review analysis groups delays into whole-day buckets, so the two figures differ.
- 8 orders marked delivered have no delivery date, so they are left out of delivery-time metrics.

---

## 🔮 Future Improvements

- Add memory so the assistant can answer follow-up questions.
- Add more KPIs, such as customer lifetime value.
- Improve query speed with indexes.
- Deploy the Streamlit app online.

---

## 👤 Author

**Aditya Sakhuja**

[![GitHub](https://img.shields.io/badge/GitHub-AdityaSakhuja18-181717?logo=github)](https://github.com/AdityaSakhuja18)

---

<div align="center">

*Data analytics, SQL, business intelligence and generative AI, used to turn e-commerce data into actionable business decisions.*

</div>
