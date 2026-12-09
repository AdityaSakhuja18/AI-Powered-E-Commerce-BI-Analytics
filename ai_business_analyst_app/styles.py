from pathlib import Path

import streamlit as st

CSS_PATH = Path(__file__).parent / "assets" / "style.css"


def load_css():
    """Read assets/style.css and apply it to the page."""
    css = CSS_PATH.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def title_box(text: str):
    """Show the title in the boxed header."""
    st.markdown(f'<div class="title-box">{text}</div>', unsafe_allow_html=True)


def description(text: str):
    """Show the one-line description above the question box."""
    st.markdown(f'<div class="desc">{text}</div>', unsafe_allow_html=True)


def suggestion_title(text: str):
    """Show the centred heading above the suggested-question buttons."""
    st.markdown(f'<div class="sug-title">{text}</div>', unsafe_allow_html=True)


def spacer(height: str):
    """Add empty vertical space, for example '8vh' or '2rem'."""
    st.markdown(f'<div style="height:{height}"></div>', unsafe_allow_html=True)