
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from ai_business_analyst import database_tools as db


# ---------------- Environment configuration ----------------

load_dotenv()

MODEL = "gemini-3.5-flash-lite"

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your .env file."
    )

client = genai.Client(api_key=api_key)


# ---------------- Database tools for Gemini ----------------

tools = [
    db.get_total_orders,
    db.get_total_revenue,
    db.get_average_order_value,
    db.get_order_status_summary,
    db.get_cancellation_rate,

    db.get_monthly_revenue,
    db.get_monthly_revenue_growth,
    db.get_top_categories,
    db.get_revenue_by_state,
    db.get_top_sellers,

    db.get_top_customers,
    db.get_repeat_purchase_rate,
    db.get_revenue_by_customer_segment,

    db.get_average_delivery_time,
    db.get_late_delivery_rate,
    db.get_average_freight_cost,

    db.get_payment_method_summary,

    db.get_review_summary,
    db.get_review_score_by_delivery_delay,
    db.get_category_review_scores,
]


# ---------------- Gemini system instructions ----------------

SYSTEM_INSTRUCTION = """
You are an expert E-Commerce Business Analyst
for a Brazilian online marketplace.

Your responsibilities:

1. Understand business questions asked in natural language.
2. Use the available Python database tools to retrieve actual data.
3. Select the most relevant function for each supported question.
4. Never invent numbers, percentages, trends or business results.
5. If the available tools cannot answer a question,
   clearly explain that the required analysis is not available.
6. Currency is Brazilian Real (R$).
7. Revenue refers to delivered product revenue excluding freight,
   unless the question explicitly asks about another metric.
8. Explain the retrieved results in simple, professional language.
9. Keep answers concise and useful for business decision-making.
10. Do not claim that a result was retrieved from the database
    unless a database tool was actually executed.
"""


# ---------------- Main AI Business Analyst function ----------------

def ask_business_analyst(question: str) -> str:
    """
    Send a natural-language business question to Gemini.

    Gemini selects an appropriate Python function.
    The function executes SQL against MySQL.
    Gemini explains the returned result.
    """

    if not question or not question.strip():
        return "Please enter a business question."

    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            tools=tools,
            system_instruction=SYSTEM_INSTRUCTION,
        ),
    )

    response = chat.send_message(question)

    return response.text or "Gemini returned an empty response."


# ---------------- Test Gemini with sample questions ----------------

if __name__ == "__main__":

    questions = [
        "How many delivered orders are there?",

        "What share of customers bought more than once?",

        "What is the average review score for orders "
        "that arrive 8 or more days late?",

        "Which are the top 10 product categories by revenue?",

        "Which Brazilian state generates the highest revenue?",

        "What is our average order value?",

        "What is the monthly revenue growth?",
    ]

    for question in questions:

        print("\n" + "=" * 60)
        print("USER QUESTION:")
        print(question)

        try:
            answer = ask_business_analyst(question)

            print("\nAI BUSINESS ANALYST:")
            print(answer)

        except Exception as error:

            print("\nERROR:")
            print(error)

            print(
                "\nThis question could not be completed. "
                "Check the API availability and try again."
            )

    print("\n" + "=" * 60)
    print("GEMINI TESTING COMPLETED")
