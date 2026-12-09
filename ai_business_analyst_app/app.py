import sys
from pathlib import Path

# Let Python find the project folders
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from ai_business_analyst import database_tools as db
from ai_business_analyst.function_calling import ask_business_analyst

try:
    from ai_business_analyst_app.styles import (
        load_css, title_box, description, suggestion_title, spacer,
    )
except ModuleNotFoundError:
    from styles import load_css, title_box, description, suggestion_title, spacer

st.set_page_config(page_title="AI Business Analyst", page_icon="📊", layout="wide")
load_css()  # all colours and boxes live in assets/style.css

QUESTIONS = [
    "How many delivered orders are there?",
    "What share of customers bought more than once?",
    "Which customer segment brings the most revenue?",
    "What is the average review score for orders that arrive 8 or more days late?",
    "Which state generates the highest revenue?",
    "What are the top 5 product categories by revenue?",
    "What is the late delivery rate?",
    "Which payment method is used the most?",
]

if "messages" not in st.session_state:
    st.session_state.messages = []


def friendly_error(error) -> str:
    text = str(error)
    lowered = text.lower()
    if "429" in text or "quota" in lowered or "resource_exhausted" in lowered:
        return "The Gemini free usage limit was reached. Please wait a minute and try again."
    if "api key" in lowered or "401" in text or "403" in text:
        return "Gemini rejected the API key. Check GEMINI_API_KEY in your .env file."
    if "not found" in lowered:
        return "Gemini could not find the model. Change MODEL in function_calling.py to a current flash model."
    return f"Something went wrong: {text}"


# ---------------- Left side: 4 KPI cards, read live from MySQL ----------------
with st.sidebar:
    try:
        st.metric("Total Revenue", f"R${db.get_total_revenue()['total_revenue'] / 1_000_000:.2f}M")
        st.metric("Total Orders", f"{int(db.get_total_orders()['total_orders']):,}")
        st.metric("Avg Order Value", f"R${db.get_average_order_value()['average_order_value']:.2f}")
        st.metric("Repeat Purchase Rate", f"{db.get_repeat_purchase_rate()['repeat_rate_pct']:.2f}%")
    except Exception as error:
        st.warning(f"Could not load KPIs. Is MySQL running? ({error})")

    st.write("")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------- Right side: title ----------------
title_box("E-Commerce AI Business Analyst")

# Near the middle of the page on the first screen, a small gap once there are answers
spacer("2rem" if st.session_state.messages else "8vh")

# One centred column holds the description, the question box, the buttons and the answers
left, middle, right = st.columns([1, 4, 1])
clicked = None

with middle:
    description(
        "Ask in plain English. Gemini picks a SQL function, "
        "and every number comes from MySQL."
    )

    typed = st.chat_input("Ask a business question")

    # Suggested questions appear only before the first answer
    if not st.session_state.messages:
        suggestion_title("Try one of these questions")
        for start in range(0, len(QUESTIONS), 2):
            col1, col2 = st.columns(2)
            for col, q in zip((col1, col2), QUESTIONS[start:start + 2]):
                if col.button(q, use_container_width=True, key=f"q_{q}"):
                    clicked = q

    question = typed or clicked

    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.spinner("Querying the database..."):
            try:
                answer = ask_business_analyst(question)
            except Exception as error:
                answer = friendly_error(error)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()  # reload once so the gap shrinks and the answers show below

    # Answers appear below the question box
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"].replace("$", "\\$"))  # stops R$ from being read as a formula