import datetime
import html
from io import BytesIO

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import database
from charts import (
    budget_chart,
    monthly_trend_chart,
    plot_expense_by_category,
    plot_income_vs_expense,
    spending_trend_chart,
)

st.set_page_config(page_title="Personal Expense Tracker", page_icon="💳", layout="wide")

st.markdown("""
<style>
    :root {
        --ink: #18211d;
        --muted: #6b756f;
        --canvas: #f4f6f2;
        --surface: #ffffff;
        --line: #dde4de;
        --green: #2f7357;
        --green-soft: #e8f1eb;
        --coral: #d66b55;
        --coral-soft: #f7ebe7;
    }

    .stApp {
        background: var(--canvas);
        color: var(--ink);
    }

    [data-testid="stAppViewContainer"] > .main {
        background: var(--canvas);
    }

    [data-testid="stHeader"] {
        background: rgba(247, 248, 251, 0.96) !important;
        z-index: 99999 !important;
    }

    button[data-testid="baseButton-headerNoPadding"] {
        position: fixed !important;
        left: 12px !important;
        top: 10px !important;
        z-index: 100300 !important;
        width: 32px !important;
        height: 32px !important;
        min-width: 32px !important;
        min-height: 32px !important;
        margin: 0 !important;
        padding: 4px !important;
        background: #FFFFFF !important;
        border: 1px solid #D7DAE5 !important;
        border-radius: 50% !important;
        box-shadow: 0 3px 10px rgba(27, 29, 38, 0.14) !important;
        opacity: 1 !important;
        visibility: visible !important;
        color: #315BCC !important;
    }

    button[data-testid="baseButton-headerNoPadding"] svg,
    button[data-testid="baseButton-headerNoPadding"] path,
    button[data-testid="baseButton-headerNoPadding"] * {
        width: 20px !important;
        height: 20px !important;
        color: #315BCC !important;
        fill: #315BCC !important;
        stroke: #315BCC !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    [data-testid="stHeader"] button,
    [data-testid="stHeader"] [role="button"] {
        width: 40px !important;
        height: 40px !important;
        min-width: 40px !important;
        min-height: 40px !important;
        margin: 3px 0 0 4px !important;
        background: #315BCC !important;
        border: 1px solid #254AA9 !important;
        border-radius: 8px !important;
        box-shadow: 0 5px 16px rgba(27, 29, 38, 0.22) !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
        z-index: 100002 !important;
    }

    [data-testid="stHeader"] button svg,
    [data-testid="stHeader"] [role="button"] svg,
    [data-testid="stHeader"] button *,
    [data-testid="stHeader"] [role="button"] * {
        width: 22px !important;
        height: 22px !important;
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        stroke: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    button[data-testid="baseButton-headerNoPadding"]:hover {
        background: #EEF3FF !important;
        border-color: #315BCC !important;
    }

    [data-testid="stHeader"] button:hover,
    [data-testid="stHeader"] [role="button"]:hover {
        background: #254AA9 !important;
        border-color: #1E3E8E !important;
    }

    [data-testid="stToolbar"] {
        z-index: 100001 !important;
        width: auto !important;
        display: block !important;
        visibility: visible !important;
    }

    #MainMenu,
    #stMainMenu,
    [data-testid="stMainMenu"] {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: fixed !important;
        left: 12px !important;
        top: 10px !important;
        z-index: 100400 !important;
    }

    [data-testid="stToolbar"] {
        visibility: visible !important;
        display: block !important;
    }

    [data-testid="stDecoration"],
    footer,
    [data-testid="stToolbar"] button[data-testid="baseButton-header"],
    .stDeployButton,
    [data-testid="stHeader"] button[kind="header"],
    [data-testid="stHeader"] [data-testid="baseButton-header"] {
        visibility: hidden !important;
        display: none !important;
    }

    button[data-testid="baseButton-headerNoPadding"]:has(svg path[d*="M12 8"]),
    span[data-testid="stMainMenu"]:has(button svg path[d*="M12 8"]){
        display: block !important;
        visibility: visible !important;
    }

    button[data-testid="baseButton-headerNoPadding"] {
        position: fixed !important;
        left: 12px !important;
        top: 8px !important;
        z-index: 100300 !important;
        width: 30px !important;
        height: 30px !important;
        min-width: 30px !important;
        min-height: 30px !important;
        padding: 3px !important;
        margin: 0 !important;
        background: transparent !important;
        border: none !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }

    button[data-testid="baseButton-headerNoPadding"]::before {
        content: "‹";
        display: block;
        width: 30px;
        height: 30px;
        line-height: 26px;
        text-align: center;
        color: #315BCC;
        font-family: Georgia, "Times New Roman", serif;
        font-size: 34px;
        font-weight: 800;
        pointer-events: none;
    }

    button[data-testid="baseButton-headerNoPadding"] svg,
    button[data-testid="baseButton-headerNoPadding"] path,
    button[data-testid="baseButton-headerNoPadding"] * {
        display: none !important;
        width: 20px !important;
        height: 20px !important;
        color: #315BCC !important;
        fill: #315BCC !important;
        stroke: #315BCC !important;
        visibility: visible !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebarCollapsedControl"] {
        position: fixed !important;
        left: 10px !important;
        top: 8px !important;
        z-index: 100000 !important;
        width: 44px !important;
        height: 44px !important;
        min-width: 40px !important;
        background: #315BCC !important;
        border: 1px solid #254AA9 !important;
        border-radius: 8px !important;
        box-shadow: 0 5px 16px rgba(27, 29, 38, 0.22) !important;
        color: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    [data-testid="stSidebarCollapsedControl"] * {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    [data-testid="stSidebarCollapsedControl"] svg,
    [data-testid="stSidebarCollapsedControl"] button,
    [data-testid="stSidebarCollapsedControl"] [role="button"] {
        display: block !important;
        width: 22px !important;
        height: 22px !important;
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    [data-testid="stSidebarCollapsedControl"]::after {
        content: "Menu";
        position: fixed;
        left: 62px;
        top: 12px;
        z-index: 100001;
        height: 32px;
        display: flex;
        align-items: center;
        padding: 0 10px;
        border: 1px solid #315BCC;
        border-radius: 7px;
        background: #FFFFFF;
        color: #315BCC;
        box-shadow: 0 4px 12px rgba(27, 29, 38, 0.16);
        font-size: 12px;
        font-weight: 800;
        pointer-events: none;
    }

    [data-testid="stSidebarCollapsedControl"]:hover {
        background: #254AA9 !important;
        border-color: #1E3E8E !important;
        transform: translateY(-1px);
    }

    [data-testid="stSidebar"] {
        background: #1d2923;
        border-right: 1px solid #2e3b34;
    }

    [data-testid="stSidebar"] * {
        color: #eef3ef;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 8px;
        padding: 8px 10px;
        margin: 2px 0;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] h5,
    [data-testid="stSidebar"] h6 {
        color: #FFFFFF !important;
        font-weight: 780 !important;
        letter-spacing: 0;
        text-shadow: 0 1px 1px rgba(0, 0, 0, 0.25);
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #355846;
        border-color: #4a705d;
        box-shadow: inset 3px 0 0 #91bea7;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #dbe5df;
    }

    .block-container {
        max-width: 1280px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: var(--ink);
        letter-spacing: 0;
    }

    h1 {
        font-size: 2rem;
        font-weight: 720;
        margin-bottom: 0.35rem;
    }

    h2, h3 {
        font-size: 1.12rem;
        font-weight: 680;
    }

    [data-testid="stMetric"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 18px 18px 14px;
        box-shadow: 0 3px 14px rgba(24, 33, 29, 0.04);
    }

    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] div,
    [data-testid="stMetricLabel"] span {
        color: #5f6b64 !important;
        font-size: 0.78rem;
        font-weight: 750;
        text-transform: uppercase;
        opacity: 1;
    }

    [data-testid="stMetricValue"] {
        color: #18211d !important;
        font-size: 1.55rem;
        opacity: 1;
    }

    [data-testid="stMetricDelta"] {
        color: #4f6258 !important;
        font-size: 0.78rem;
        font-weight: 650;
    }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        color: #18211d;
        border: 1px solid var(--line);
        border-radius: 8px;
        overflow: hidden;
        background: var(--surface);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 10px;
        box-shadow: 0 3px 14px rgba(24, 33, 29, 0.035);
    }

    [data-testid="stForm"] {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 18px;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface);
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] > div {
        background: #ffffff !important;
        border-color: #cbd5ce !important;
        border-radius: 6px;
    }

    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] span,
    [role="combobox"] {
        color: #18211d !important;
        -webkit-text-fill-color: #18211d !important;
        background: transparent !important;
        opacity: 1 !important;
    }

    [data-testid="stTextInput"] label,
    [data-testid="stNumberInput"] label,
    [data-testid="stDateInput"] label,
    [data-testid="stSelectbox"] label,
    [data-testid="stTextArea"] label,
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label {
        color: #46534d !important;
        font-weight: 650;
    }

    .stButton > button,
    .stDownloadButton > button {
        min-height: 42px;
        border-radius: 7px;
        border: 1px solid #aebbb3;
        background: var(--surface);
        color: var(--ink);
        font-weight: 650;
    }

    .stButton > button[kind="primary"],
    .stDownloadButton > button {
        background: var(--green);
        border-color: var(--green);
        color: white;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        border-color: var(--green);
        color: var(--green);
    }

    [data-testid="stAlert"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        background: var(--surface);
    }

    [data-testid="stProgress"] > div > div > div > div {
        background: var(--green);
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    [data-testid="stMarkdownContainer"] small,
    .stCaption {
        color: #657169 !important;
        opacity: 1 !important;
    }

    [data-testid="stTable"] *,
    [data-testid="stDataFrame"] *,
    [data-testid="stDataFrame"] div {
        color: #18211d;
    }

    .stButton > button:disabled,
    .stDownloadButton > button:disabled {
        color: #7d8781 !important;
        border-color: #dde4de !important;
        background: #eef1ee !important;
        opacity: 1;
    }

    hr {
        border-color: var(--line);
    }

    /* Deterministic contrast reset: Streamlit/BaseWeb text must not inherit theme colors. */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > .main {
        color: #18211d !important;
    }

    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] .stMarkdown,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] {
        color: #18211d !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] small,
    [data-testid="stAppViewContainer"] caption,
    [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] p {
        color: #647069 !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4,
    [data-testid="stAppViewContainer"] h5,
    [data-testid="stAppViewContainer"] h6 {
        color: #18211d !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #f4f7f5 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p,
    [data-testid="stSidebar"] [role="radiogroup"] label span {
        color: #f4f7f5 !important;
    }

    [data-testid="stAppViewContainer"] [role="radiogroup"] label p,
    [data-testid="stAppViewContainer"] [role="radiogroup"] label span {
        color: #46534d !important;
    }

    [data-testid="stAppViewContainer"] [role="radiogroup"] label:has(input:checked) p,
    [data-testid="stAppViewContainer"] [role="radiogroup"] label:has(input:checked) span {
        color: #ffffff !important;
    }

    [data-testid="stAppViewContainer"] [data-baseweb="input"],
    [data-testid="stAppViewContainer"] [data-baseweb="textarea"],
    [data-testid="stAppViewContainer"] [data-baseweb="select"] {
        background: #ffffff !important;
        color: #18211d !important;
    }

    [data-testid="stAppViewContainer"] [data-baseweb="input"] input,
    [data-testid="stAppViewContainer"] [data-baseweb="textarea"] textarea,
    [data-testid="stAppViewContainer"] [data-baseweb="select"] *,
    [data-testid="stAppViewContainer"] [role="textbox"],
    [data-testid="stAppViewContainer"] [role="combobox"] {
        color: #18211d !important;
        -webkit-text-fill-color: #18211d !important;
        caret-color: #18211d !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] [data-baseweb="calendar"] * {
        color: #18211d !important;
    }

    [data-testid="stAppViewContainer"] [data-testid="stAlert"] p,
    [data-testid="stAppViewContainer"] [data-testid="stAlert"] span,
    [data-testid="stAppViewContainer"] [data-testid="stAlert"] div,
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: #18211d !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] [data-testid="stExpander"] p,
    [data-testid="stAppViewContainer"] [data-testid="stExpander"] label,
    [data-testid="stAppViewContainer"] [data-testid="stExpander"] span,
    [data-testid="stAppViewContainer"] [data-testid="stForm"] p,
    [data-testid="stAppViewContainer"] [data-testid="stForm"] label,
    [data-testid="stAppViewContainer"] [data-testid="stForm"] span {
        color: #18211d !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] [data-testid="stDataFrame"] *,
    [data-testid="stAppViewContainer"] [data-testid="stTable"] * {
        color: #18211d !important;
        background-color: #ffffff;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] [data-testid="stDataFrame"] [role="columnheader"] *,
    [data-testid="stAppViewContainer"] [data-testid="stDataFrame"] [role="rowheader"] * {
        color: #46534d !important;
        font-weight: 700;
    }

    [data-testid="stAppViewContainer"] .stButton button,
    [data-testid="stAppViewContainer"] .stDownloadButton button {
        color: #18211d !important;
        background: #ffffff !important;
        border: 1px solid #aebbb3 !important;
        opacity: 1 !important;
    }

    [data-testid="stAppViewContainer"] .stButton button[kind="primary"] {
        color: #ffffff !important;
        background: #2f7357 !important;
        border-color: #2f7357 !important;
    }

    [data-testid="stAppViewContainer"] .stButton button:disabled,
    [data-testid="stAppViewContainer"] .stDownloadButton button:disabled {
        color: #737d77 !important;
        background: #eef1ee !important;
        border-color: #d7dfd9 !important;
    }

    /* Refined app-shell hierarchy */
    .block-container {
        padding-top: 1.25rem;
    }

    [data-testid="stSidebar"] {
        box-shadow: 8px 0 28px rgba(15, 28, 21, 0.10);
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 4px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
    [data-testid="stSidebar"] [role="radiogroup"] input,
    [data-testid="stSidebar"] [role="radiogroup"] svg {
        display: none;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        min-height: 44px;
        position: relative;
        align-items: center;
        transition: background 160ms ease, border-color 160ms ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(255, 255, 255, 0.055);
        border-color: rgba(255, 255, 255, 0.08);
    }

    [data-testid="stSidebar"] [role="radiogroup"] input {
        accent-color: #91bea7;
    }

    .page-header {
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        gap: 20px;
        margin: 0 0 18px;
        padding: 4px 0 16px;
        border-bottom: 1px solid var(--line);
    }

    .page-header h1 {
        margin: 0;
        font-size: 1.85rem;
        line-height: 1.15;
    }

    .page-header p {
        margin: 6px 0 0;
        color: var(--muted);
        font-size: 0.92rem;
    }

    .page-status {
        display: inline-flex;
        align-items: center;
        white-space: nowrap;
        gap: 8px;
        border: 1px solid var(--line);
        border-radius: 999px;
        background: #ffffff;
        color: var(--muted);
        padding: 7px 11px;
        font-size: 0.78rem;
        font-weight: 650;
    }

    .page-status::before {
        content: "";
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #62a27f;
        box-shadow: 0 0 0 3px #e8f1eb;
    }

    [data-testid="stMetric"] {
        min-height: 118px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    [data-testid="stMetric"]:nth-of-type(1) {
        border-top: 3px solid #568c71;
    }

    [data-testid="stDataFrame"] {
        box-shadow: 0 3px 14px rgba(24, 33, 29, 0.035);
    }

    [data-testid="stDataFrame"] [role="columnheader"] {
        background: #f7f9f7;
        font-size: 0.78rem;
    }

    [data-testid="stDataFrame"] [role="gridcell"] {
        font-size: 0.84rem;
    }

    [data-testid="stContainer"] {
        border-radius: 8px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid var(--line);
    }

    .stTabs [data-baseweb="tab"] {
        height: 44px;
        border: 0;
        color: var(--muted);
        font-weight: 650;
    }

    .stTabs [aria-selected="true"] {
        color: var(--green);
        border-bottom: 2px solid var(--green);
    }

    .empty-state {
        border: 1px dashed #cbd5ce;
        border-radius: 8px;
        background: #fbfcfb;
        padding: 28px;
        text-align: center;
        color: var(--muted);
    }

    /* Professional summary cards and compact dashboard sections */
    .summary-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin: 4px 0 16px;
    }

    .summary-card {
        min-height: 112px;
        border: 1px solid #dde4de;
        border-radius: 8px;
        background: #ffffff;
        padding: 16px;
        box-shadow: 0 3px 14px rgba(24, 33, 29, 0.035);
        overflow: hidden;
    }

    .summary-card.income { border-top: 3px solid #2f7357; }
    .summary-card.expense { border-top: 3px solid #d66b55; }
    .summary-card.balance { border-top: 3px solid #5f7d91; }
    .summary-card.savings { border-top: 3px solid #b58a54; }

    .summary-card .summary-label {
        display: block;
        color: #647069;
        font-size: 0.72rem;
        font-weight: 760;
        text-transform: uppercase;
        letter-spacing: 0;
        margin-bottom: 8px;
        white-space: nowrap;
    }

    .summary-card .summary-value {
        display: block;
        color: #18211d;
        font-size: clamp(1.15rem, 2vw, 1.48rem);
        line-height: 1.1;
        font-weight: 760;
        overflow-wrap: anywhere;
    }

    .summary-card .summary-note {
        display: block;
        color: #7a857f;
        font-size: 0.76rem;
        margin-top: 8px;
    }

    .chart-frame {
        height: 100%;
        border: 1px solid #dde4de;
        border-radius: 8px;
        background: #ffffff;
        padding: 8px;
        box-shadow: 0 3px 14px rgba(24, 33, 29, 0.035);
    }

    [data-testid="stDataFrame"] {
        margin-top: 4px;
    }

    /* Final sidebar and period-control precedence */
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] caption,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [role="radiogroup"] label p,
    [data-testid="stSidebar"] [role="radiogroup"] label span {
        color: #f4f7f5 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] caption,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #CBD3DF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p,
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span {
        color: #ffffff !important;
    }

    .main [role="radiogroup"] {
        background: #eaf0ec;
        border: 1px solid #dbe4de;
        border-radius: 8px;
        padding: 4px;
        width: fit-content;
        max-width: 100%;
        gap: 2px;
    }

    .main [role="radiogroup"] label > div:first-child,
    .main [role="radiogroup"] input,
    .main [role="radiogroup"] svg {
        display: none;
    }

    .main [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 6px;
        min-height: 34px;
        margin: 0;
        padding: 6px 12px;
        align-items: center;
    }

    .main [role="radiogroup"] label p,
    .main [role="radiogroup"] label span {
        color: #46534d !important;
    }

    .main [role="radiogroup"] label:has(input:checked) {
        background: #ffffff;
        border-color: #cad6ce;
        box-shadow: 0 1px 5px rgba(24, 33, 29, 0.08);
    }

    .main [role="radiogroup"] label:has(input:checked) p,
    .main [role="radiogroup"] label:has(input:checked) span {
        color: #254936 !important;
        font-weight: 750;
    }

    /* CSV import uploader */
    [data-testid="stFileUploader"] {
        background: #FFFFFF;
        border: 1px solid #DFE2EA;
        border-radius: 8px;
        padding: 12px;
    }

    [data-testid="stFileUploaderDropzone"] {
        min-height: 150px;
        background: #F7F9FC !important;
        border: 2px dashed #AFC1F3 !important;
        border-radius: 8px;
        box-shadow: inset 0 0 0 1px #FFFFFF;
    }

    [data-testid="stFileUploaderDropzone"]:hover,
    [data-testid="stFileUploaderDropzone"]:focus-within {
        background: #EEF3FF !important;
        border-color: #315BCC !important;
    }

    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] span,
    [data-testid="stFileUploaderDropzone"] p {
        color: #515768 !important;
        opacity: 1 !important;
    }

    [data-testid="stFileUploaderDropzone"] button,
    [data-testid="stFileUploader"] button {
        background: #315BCC !important;
        border: 1px solid #315BCC !important;
        color: #FFFFFF !important;
        border-radius: 7px;
        font-weight: 750;
        min-height: 38px;
    }

    [data-testid="stFileUploaderDropzone"] button:hover,
    [data-testid="stFileUploader"] button:hover {
        background: #254AA9 !important;
        border-color: #254AA9 !important;
        color: #FFFFFF !important;
    }

    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploader"] [class*="dropzone"] {
        min-height: 150px;
        background: #F7F9FC !important;
        border: 2px dashed #AFC1F3 !important;
        border-radius: 8px;
    }

    [data-testid="stFileUploader"] section:hover {
        background: #EEF3FF !important;
        border-color: #315BCC !important;
    }

    [data-testid="stFileUploader"] section small,
    [data-testid="stFileUploader"] section span,
    [data-testid="stFileUploader"] section p {
        color: #515768 !important;
        opacity: 1 !important;
    }

    [data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p {
        color: #1B1D26 !important;
    }

    .import-panel {
        border: 1px solid #DFE2EA;
        border-radius: 8px;
        background: #FFFFFF;
        padding: 14px;
        box-shadow: 0 5px 18px rgba(27, 29, 38, 0.055);
    }

    .import-panel [data-testid="stFileUploader"] {
        border: 0;
        padding: 0;
        box-shadow: none;
    }

    @media (max-width: 760px) {
        .block-container {
            padding: 1rem 0.85rem 2.5rem;
        }

        h1, .page-header h1 {
            font-size: 1.45rem;
        }

        .page-header {
            align-items: flex-start;
            flex-direction: row;
            gap: 8px;
            margin-bottom: 12px;
            padding-bottom: 12px;
        }

        .page-header p {
            max-width: 220px;
            font-size: 0.78rem;
            line-height: 1.35;
        }

        .page-status {
            margin-left: auto;
            padding: 6px 8px;
            font-size: 0.68rem;
        }

        [data-testid="stMetric"] {
            min-height: 104px;
            padding: 14px;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.25rem;
        }

        [data-testid="stMetricLabel"] p {
            font-size: 0.68rem;
            white-space: nowrap;
        }

        .main [role="radiogroup"] {
            width: 100%;
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }

        [data-testid="stSidebar"] {
            max-width: 280px;
        }

        .summary-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 8px;
        }

        .summary-card {
            min-height: 98px;
            padding: 12px;
        }

        .summary-card .summary-label {
            font-size: 0.62rem;
        }

        .summary-card .summary-value {
            font-size: 1.05rem;
        }

        .summary-card .summary-note {
            font-size: 0.68rem;
        }
    }
</style>

<style>
/* Final visual system: cobalt + teal + amber/coral accents on neutral canvas */
:root {
    --ink: #1B1D26;
    --muted: #686D7A;
    --canvas: #F7F8FB;
    --surface: #FFFFFF;
    --line: #DFE2EA;
    --primary: #315BCC;
    --primary-soft: #E9EEFC;
    --teal: #177E89;
    --amber: #C8A64A;
    --coral: #D27A3D;
}

.stApp, [data-testid="stAppViewContainer"] > .main {
    background: var(--canvas) !important;
    color: var(--ink) !important;
}

[data-testid="stHeader"] {
    background: rgba(247, 248, 251, 0.94) !important;
}

[data-testid="stSidebar"] {
    background: #171A21 !important;
    border-right: 1px solid #292D36 !important;
}

[data-testid="stSidebar"] * {
    color: #F7F8FC !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #315BCC !important;
    border-color: #587DDB !important;
    box-shadow: inset 3px 0 0 #AFC1F3 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #252936 !important;
    border-color: #353B49 !important;
}

h1, h2, h3, h4, h5, h6,
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] span {
    color: var(--ink);
}

.page-header {
    border-bottom-color: var(--line) !important;
}

.page-header p { color: var(--muted) !important; }

.page-status {
    border-color: #D6DAE6 !important;
    background: #FFFFFF !important;
    color: #515768 !important;
}

.page-status::before {
    background: #315BCC !important;
    box-shadow: 0 0 0 3px #E9EEFC !important;
}

.summary-card,
.chart-frame,
[data-testid="stMetric"],
[data-testid="stForm"],
[data-testid="stExpander"],
[data-testid="stAlert"],
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFFFF !important;
    border-color: var(--line) !important;
    box-shadow: 0 5px 18px rgba(27, 29, 38, 0.055) !important;
}

.summary-card.income { border-top: 3px solid #315BCC !important; }
.summary-card.expense { border-top: 3px solid #D27A3D !important; }
.summary-card.balance { border-top: 3px solid #177E89 !important; }
.summary-card.savings { border-top: 3px solid #C8A64A !important; }

.summary-card .summary-label,
.summary-card .summary-note,
[data-testid="stMetricLabel"] p,
[data-testid="stCaptionContainer"] p {
    color: #686D7A !important;
}

.summary-card .summary-value,
[data-testid="stMetricValue"] {
    color: #1B1D26 !important;
}

[data-testid="stMetricDelta"] {
    color: #315BCC !important;
}

.main [role="radiogroup"] {
    background: #ECEEF4 !important;
    border-color: #D7DAE5 !important;
}

.main [role="radiogroup"] label:has(input:checked) {
    background: #FFFFFF !important;
    border-color: #C7CDE0 !important;
    box-shadow: 0 2px 7px rgba(27, 29, 38, 0.10) !important;
}

.main [role="radiogroup"] label:has(input:checked) p,
.main [role="radiogroup"] label:has(input:checked) span {
    color: #315BCC !important;
}

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div {
    background: #FFFFFF !important;
    border-color: #CDD2DE !important;
}

div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] span,
[role="combobox"] {
    color: #1B1D26 !important;
    -webkit-text-fill-color: #1B1D26 !important;
}

[data-testid="stDataFrame"] [role="columnheader"] {
        background: #315BCC !important;
        border-right: 1px solid #587DDB !important;
        border-bottom: 1px solid #254AA9 !important;
        min-height: 40px;
        height: 40px;
    }

    [data-testid="stDataFrame"] [role="columnheader"] * {
        color: #FFFFFF !important;
        font-weight: 750 !important;
    }

    [data-testid="stDataFrame"] [role="gridcell"] {
        background: #FFFFFF !important;
        border-right: 1px solid #E5E8F0 !important;
        border-bottom: 1px solid #E5E8F0 !important;
        color: #1B1D26 !important;
        min-height: 36px;
        font-size: 0.84rem;
    }

    [data-testid="stDataFrame"] [role="row"]:nth-child(even) [role="gridcell"] {
        background: #F7F8FB !important;

[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color: #1B1D26 !important;
}

[data-testid="stTable"] {
    width: 100% !important;
    overflow-x: auto;
    border: 1px solid #DFE2EA;
    border-radius: 8px;
    background: #FFFFFF;
}

[data-testid="stTable"] table {
    width: 100% !important;
    min-width: 640px;
    border-collapse: separate;
    border-spacing: 0;
    background: #FFFFFF;
}

[data-testid="stTable"] thead tr th {
    background: #315BCC !important;
    color: #FFFFFF !important;
    border-right: 1px solid #587DDB;
    border-bottom: 1px solid #254AA9;
    padding: 10px 12px;
    font-size: 0.78rem;
    font-weight: 750;
    text-align: left;
}

[data-testid="stTable"] tbody tr td {
    background: #FFFFFF !important;
    color: #1B1D26 !important;
    border-right: 1px solid #E5E8F0;
    border-bottom: 1px solid #E5E8F0;
    padding: 9px 12px;
    min-height: 36px;
    font-size: 0.84rem;
}

[data-testid="stTable"] tbody tr:nth-child(even) td {
    background: #F7F8FB !important;
}

[data-testid="stTable"] tbody tr:hover td {
    background: #E9EEFC !important;
}

[data-testid="stProgress"] > div > div > div > div {
    background: #315BCC !important;
}

.stButton > button,
.stDownloadButton > button {
    background: #FFFFFF !important;
    border: 1px solid #C9CEDA !important;
    color: #1B1D26 !important;
}

.stButton > button[kind="primary"],
.stDownloadButton > button {
    background: #315BCC !important;
    border-color: #315BCC !important;
    color: #FFFFFF !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: #315BCC !important;
    color: #315BCC !important;
}

.stButton > button[kind="primary"]:hover {
    background: #254AA9 !important;
    color: #FFFFFF !important;
}

.stButton > button:disabled,
.stDownloadButton > button:disabled {
    background: #ECEEF3 !important;
    border-color: #D8DBE4 !important;
    color: #858A96 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #1B1D26 !important;
}

hr { border-color: var(--line) !important; }

.table-shell {
    width: 100%;
    overflow-x: auto;
    border: 1px solid #DFE2EA;
    border-radius: 8px;
    background: #FFFFFF;
}

.table-shell table.expense-table {
    width: 100%;
    min-width: 680px;
    border-collapse: separate;
    border-spacing: 0;
    background: #FFFFFF;
}

.table-shell table.expense-table th,
.table-shell table.expense-table td {
    box-sizing: border-box;
}

.table-shell table.expense-table thead tr th {
    background: #315BCC !important;
    color: #FFFFFF !important;
    border-right: 1px solid #587DDB;
    border-bottom: 1px solid #254AA9;
    padding: 10px 12px;
    font-size: 0.78rem;
    font-weight: 750;
    text-align: left;
}

.table-shell table.expense-table tbody tr td {
    background: #FFFFFF !important;
    color: #1B1D26 !important;
    border-right: 1px solid #E5E8F0;
    border-bottom: 1px solid #E5E8F0;
    padding: 9px 12px;
    min-height: 36px;
    font-size: 0.84rem;
}

.table-shell table.expense-table tbody tr:nth-child(even) td {
    background: #F7F8FB !important;
}

.table-shell table.expense-table tbody tr:hover td {
    background: #E9EEFC !important;
}

/* Guaranteed final text contrast for sidebar and chart labels */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] h4,
[data-testid="stSidebar"] h5,
[data-testid="stSidebar"] h6,
[data-testid="stSidebar"] h3 * {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    opacity: 1 !important;
}

.ledger-title,
[data-testid="stSidebar"] .ledger-title,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] > div:first-child {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-size: 20px !important;
    font-weight: 800 !important;
    line-height: 1.2 !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] h3 {
    font-size: 1.15rem !important;
    font-weight: 800 !important;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #D1D7E2 !important;
    opacity: 1 !important;
}

.plot-container .xtick text,
.plot-container .ytick text,
.plot-container .legendtext,
.plot-container .gtitle,
.plot-container .annotation text {
    fill: #1B1D26 !important;
    color: #1B1D26 !important;
    opacity: 1 !important;
}

.plot-container .xtick text,
.plot-container .ytick text {
    font-size: 12px !important;
    font-weight: 600 !important;
}

.plot-container .legendtext {
    font-size: 13px !important;
    font-weight: 650 !important;
}

.plot-container .gtitle {
    font-size: 17px !important;
    font-weight: 750 !important;
}

svg text {
    fill: #1B1D26 !important;
}
</style>
""", unsafe_allow_html=True)

database.init_db()
database.seed_demo_data()
database.process_recurring_transactions()

EXPENSE_CATEGORIES = ["Food", "Rent", "Transport", "Utilities", "Entertainment", "Health", "Shopping", "Others"]
INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Refund", "Others"]


def render_html_table(df):
    table_df = df.copy()
    headers = [str(column).replace("_", " ").title() for column in table_df.columns]

    header_cells = "".join(
        '<th bgcolor="#315BCC" color="#FFFFFF" style="padding:10px 12px;'
        'border:1px solid #587DDB;text-align:left;">'
        f'<font color="#FFFFFF"><b>{html.escape(header)}</b></font></th>'
        for header in headers
    )

    body_rows = []
    for row_index, row in enumerate(table_df.itertuples(index=False, name=None)):
        row_background = "#FFFFFF" if row_index % 2 == 0 else "#F7F8FB"
        cells = "".join(
            f'<td bgcolor="{row_background}" style="padding:9px 12px;'
            'border:1px solid #E5E8F0;white-space:nowrap;">'
            f'<font color="#1B1D26">{html.escape(str(value))}</font></td>'
            for value in row
        )
        body_rows.append(f'<tr>{cells}</tr>')

    table_html = (
        '<div class="table-shell" style="width:100%;overflow-x:auto;border:1px solid #DFE2EA;'
        'border-radius:8px;background:#FFFFFF;">'
        '<table class="expense-table" style="width:100%;min-width:680px;border-collapse:separate;'
        'border-spacing:0;background:#FFFFFF;">'
        f'<thead><tr>{header_cells}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody></table></div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)


def generate_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Transactions")
    return output.getvalue()


def generate_pdf(df):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet

    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("Personal Expense Report", styles["Title"]), Spacer(1, 12)]

    income = df.loc[df["type"] == "Income", "amount"].sum()
    expenses = df.loc[df["type"] == "Expense", "amount"].sum()
    story.append(Paragraph(f"Total Income: {income:,.2f}", styles["Normal"]))
    story.append(Paragraph(f"Total Expenses: {expenses:,.2f}", styles["Normal"]))
    story.append(Paragraph(f"Net Balance: {income - expenses:,.2f}", styles["Normal"]))
    story.append(Spacer(1, 12))

    display_df = df[["date", "type", "category", "amount", "description"]].copy()
    display_df["date"] = display_df["date"].dt.strftime("%Y-%m-%d")
    table_data = [[str(column).title() for column in display_df.columns]]
    table_data += [[str(value) for value in row] for row in display_df.head(30).itertuples(index=False, name=None)]
    table = Table(table_data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#315BCC")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DFE2EA")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    doc.build(story)
    return output.getvalue()


st.sidebar.markdown(
    '<font color="#FFFFFF" size="5"><b>Expense Ledger</b></font>',
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    '<p style="color:#CBD3DF!important;font-size:13px!important;margin:0 0 18px 0;opacity:1!important;">Personal finance workspace</p>',
    unsafe_allow_html=True,
)

page = st.sidebar.radio("Navigation", [
    "Dashboard",
    "Add / Manage Transactions",
    "Budgets",
    "Recurring & Goals",
    "Accounts & Import",
    "Export Data",
])

transactions = database.get_all_transactions()
accounts = database.get_accounts()
account_options = {row["name"]: row["id"] for row in accounts}


def render_page_header(title, description):
    record_label = f"{len(transactions)} record{'s' if len(transactions) != 1 else ''}"
    st.markdown(
        f'<div class="page-header"><div><h1>{title}</h1>'
        f'<p>{description}</p></div><span class="page-status">{record_label}</span></div>',
        unsafe_allow_html=True,
    )


if page == "Dashboard":
    render_page_header("Overview", "Monitor cash flow, spending patterns, and account activity")

    if not transactions.empty:
        min_date = transactions["date"].min().date()
        max_date = transactions["date"].max().date()
    else:
        min_date = datetime.date.today().replace(day=1)
        max_date = datetime.date.today()

    period = st.radio(
        "Period",
        ["All time", "This month", "Last 3 months", "Custom"],
        horizontal=True,
        label_visibility="collapsed",
    )

    today = datetime.date.today()
    if period == "This month":
        default_start = today.replace(day=1)
        default_end = today
    elif period == "Last 3 months":
        default_start = (today - datetime.timedelta(days=90)).replace()
        default_end = today
    else:
        default_start = min_date
        default_end = max_date

    filter_col1, filter_col2, filter_col3 = st.columns([1, 1, 1.2])
    with filter_col1:
        start_date = st.date_input("From", default_start)
    with filter_col2:
        end_date = st.date_input("To", default_end)
    with filter_col3:
        account_filter = st.selectbox("Account", ["All"] + list(account_options.keys()))

    filtered = transactions.copy()
    if not filtered.empty:
        filtered = filtered[
            (filtered["date"].dt.date >= start_date)
            & (filtered["date"].dt.date <= end_date)
        ]
    if account_filter != "All":
        filtered = filtered[filtered["account"] == account_filter]

    income = filtered.loc[filtered["type"] == "Income", "amount"].sum()
    expenses = filtered.loc[filtered["type"] == "Expense", "amount"].sum()
    balance = income - expenses
    savings_rate = (balance / income * 100) if income else 0

    st.markdown(
        f"""
        <div class="summary-grid">
          <article class="summary-card income"><span class="summary-label">Total Income</span><strong class="summary-value">{income:,.2f}</strong><span class="summary-note">Cash inflow</span></article>
          <article class="summary-card expense"><span class="summary-label">Total Expenses</span><strong class="summary-value">{expenses:,.2f}</strong><span class="summary-note">Cash outflow</span></article>
          <article class="summary-card balance"><span class="summary-label">Net Balance</span><strong class="summary-value">{balance:,.2f}</strong><span class="summary-note">Income minus spending</span></article>
          <article class="summary-card savings"><span class="summary-label">Savings Rate</span><strong class="summary-value">{savings_rate:.1f}%</strong><span class="summary-note">Of total income</span></article>
        </div>
        """,
        unsafe_allow_html=True,
    )

    chart1, chart2 = st.columns(2)
    with chart1:
        with st.container():
            st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
            st.pyplot(plot_expense_by_category(filtered), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        plt.close("all")
    with chart2:
        with st.container():
            st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
            st.pyplot(plot_income_vs_expense(filtered), use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        plt.close("all")

    trend1, trend2 = st.columns(2)
    with trend1:
        with st.container():
            st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
            st.plotly_chart(monthly_trend_chart(filtered), use_container_width=True,
                            config={"displayModeBar": False, "responsive": True})
            st.markdown('</div>', unsafe_allow_html=True)
    with trend2:
        with st.container():
            st.markdown('<div class="chart-frame">', unsafe_allow_html=True)
            st.plotly_chart(spending_trend_chart(filtered), use_container_width=True,
                            config={"displayModeBar": False, "responsive": True})
            st.markdown('</div>', unsafe_allow_html=True)

    expense_history = filtered[filtered["type"] == "Expense"].copy()
    if not expense_history.empty:
        expense_history["month"] = expense_history["date"].dt.to_period("M")
        monthly_expenses = expense_history.groupby("month")["amount"].sum()
        average_monthly_spend = monthly_expenses.tail(3).mean()
        trend_slope = (monthly_expenses.iloc[-1] - monthly_expenses.iloc[-2]) if len(monthly_expenses) >= 2 else 0
        forecast = [average_monthly_spend + trend_slope * multiplier * 0.25 for multiplier in range(1, 4)]
        st.info(" | ".join([
            f"Forecast month {index}: {value:,.2f}"
            for index, value in enumerate(forecast, start=1)
        ]))

    st.subheader("Recent Transactions")
    st.caption(f"Showing {len(filtered)} matching records")
    if filtered.empty:
        st.info("No transactions match this period.")
    else:
        recent = filtered.head(15).copy()
        recent["date"] = recent["date"].dt.strftime("%Y-%m-%d")
        recent_table = recent[["id", "date", "type", "category", "amount", "account", "description"]].copy()
        recent_table["amount"] = recent_table["amount"].map(lambda value: f"{value:,.2f}")
        render_html_table(recent_table)

elif page == "Add / Manage Transactions":
    render_page_header("Transactions", "Add, search, edit, and maintain your financial records")
    left, right = st.columns([1.05, 1.95])

    with left:
        st.subheader("Add Transaction")
        with st.form("transaction_form", clear_on_submit=True):
            entry_date = st.date_input("Date", datetime.date.today())
            transaction_type = st.selectbox("Type", ["Expense", "Income"])
            category = st.selectbox("Category", EXPENSE_CATEGORIES if transaction_type == "Expense" else INCOME_CATEGORIES)
            amount = st.number_input("Amount", min_value=0.01, step=0.01)
            account_name = st.selectbox("Account", list(account_options.keys()))
            description = st.text_area("Description")
            submitted = st.form_submit_button("Add Transaction")

            if submitted:
                if amount <= 0:
                    st.warning("Amount must be greater than zero.")
                elif not description.strip():
                    st.warning("Please enter a description.")
                else:
                    database.add_transaction(entry_date.strftime("%Y-%m-%d"), transaction_type, category,
                                             amount, description, account_options[account_name])
                    st.success("Transaction added.")
                    st.rerun()

    with right:
        st.subheader("Manage Transactions")
        if transactions.empty:
            st.info("No transactions available.")
        else:
            search_text = st.text_input("Search description or category")
            manage = transactions[["id", "date", "type", "category", "amount", "account", "description"]].copy()
            manage["date"] = manage["date"].dt.strftime("%Y-%m-%d")
            if search_text:
                search_mask = (manage["description"].str.contains(search_text, case=False, na=False)
                               | manage["category"].str.contains(search_text, case=False, na=False))
                manage = manage[search_mask]
            manage_table = manage.copy()
            manage_table["amount"] = manage_table["amount"].map(lambda value: f"{value:,.2f}")
            render_html_table(manage_table)

            selected_ids = st.multiselect("Bulk delete IDs", manage["id"].tolist())
            confirm_bulk_delete = st.checkbox("Confirm bulk deletion", key="confirm_bulk_delete")
            if st.button("Delete Selected IDs", disabled=not selected_ids or not confirm_bulk_delete):
                database.delete_transactions(selected_ids)
                st.success(f"Deleted {len(selected_ids)} transaction(s).")
                st.rerun()

            transaction_id = st.number_input("Transaction ID", min_value=1, step=1)
            delete_col, edit_col = st.columns(2)
            with delete_col:
                confirm_delete = st.checkbox("Confirm deletion", key="confirm_delete")
                if st.button("Delete Transaction", type="secondary", disabled=not confirm_delete):
                    database.delete_transaction(int(transaction_id))
                    st.success("Transaction deleted.")
                    st.rerun()

            with edit_col:
                selected_rows = transactions[transactions["id"] == int(transaction_id)]
                if not selected_rows.empty:
                    record = selected_rows.iloc[0]
                    with st.expander("Edit selected transaction"):
                        edit_date = st.date_input("Edit date", value=record["date"].date(), key="edit_date")
                        edit_type = st.selectbox("Edit type", ["Expense", "Income"], index=0 if record["type"] == "Expense" else 1, key="edit_type")
                        edit_categories = EXPENSE_CATEGORIES if edit_type == "Expense" else INCOME_CATEGORIES
                        edit_category = st.selectbox("Edit category", edit_categories,
                                                     index=edit_categories.index(record["category"])
                                                     if record["category"] in edit_categories else 0, key="edit_category")
                        edit_amount = st.number_input("Edit amount", min_value=0.01, value=float(record["amount"]), step=0.01, key="edit_amount")
                        edit_description = st.text_input("Edit description", value=record["description"], key="edit_description")
                        edit_account = st.selectbox("Edit account", list(account_options.keys()),
                                                    index=list(account_options.keys()).index(record["account"])
                                                    if record["account"] in account_options else 0, key="edit_account")
                        if st.button("Save Changes", key="save_changes"):
                            database.update_transaction(int(transaction_id), edit_date.strftime("%Y-%m-%d"), edit_type,
                                                       edit_category, edit_amount, edit_description,
                                                       account_options[edit_account])
                            st.success("Transaction updated.")
                            st.rerun()

elif page == "Budgets":
    render_page_header("Budgets", "Set monthly limits and track category spending")
    month = st.text_input("Month (YYYY-MM)", datetime.date.today().strftime("%Y-%m"))

    with st.form("budget_form"):
        budget_category = st.selectbox("Category", EXPENSE_CATEGORIES)
        budget_amount = st.number_input("Monthly limit", min_value=0.01, step=50.0)
        if st.form_submit_button("Save Budget"):
            database.set_budget(month, budget_category, budget_amount)
            st.success("Budget saved.")
            st.rerun()

    budget_rows = database.get_budgets(month)
    if budget_rows:
        st.plotly_chart(budget_chart(budget_rows, transactions), use_container_width=True,
                        config={"displayModeBar": False, "responsive": True})
        for row in budget_rows:
            spent = transactions[(transactions["type"] == "Expense")
                                 & (transactions["date"].dt.strftime("%Y-%m") == month)
                                 & (transactions["category"] == row["category"])]["amount"].sum()
            remaining = row["limit_amount"] - spent
            st.progress(min(float(spent / row["limit_amount"]), 1.0),
                        text=f"{row['category']}: {spent:,.2f} spent / {row['limit_amount']:,.2f} limit ({remaining:,.2f} remaining)")
    else:
        st.info("No budgets set for this month.")

elif page == "Recurring & Goals":
    render_page_header("Recurring & Goals", "Automate regular entries and build toward savings targets")
    recurring_col, goal_col = st.columns(2)

    with recurring_col:
        st.subheader("Recurring Transactions")
        with st.form("recurring_form", clear_on_submit=True):
            recurring_type = st.selectbox("Type", ["Expense", "Income"])
            recurring_category = st.selectbox("Category", EXPENSE_CATEGORIES if recurring_type == "Expense" else INCOME_CATEGORIES)
            recurring_amount = st.number_input("Amount", min_value=0.01, step=0.01)
            recurring_description = st.text_input("Description")
            recurring_start = st.date_input("Start date", datetime.date.today())
            recurring_frequency = st.selectbox("Frequency", ["Monthly", "Weekly"])
            recurring_account = st.selectbox("Account", list(account_options.keys()))
            if st.form_submit_button("Add Recurring Transaction"):
                if recurring_description.strip():
                    database.add_recurring(recurring_type, recurring_category, recurring_amount,
                                           recurring_description, recurring_start.strftime("%Y-%m-%d"),
                                           recurring_frequency, account_options[recurring_account])
                    st.success("Recurring transaction saved.")
                    st.rerun()

        recurring_rows = database.get_recurring()
        if recurring_rows:
            recurring_df = pd.DataFrame(recurring_rows)
            recurring_table = recurring_df[["id", "type", "category", "amount", "description", "start_date", "next_date", "frequency"]].copy()
            recurring_table.columns = ["ID", "Type", "Category", "Amount", "Description", "Start", "Next", "Frequency"]
            recurring_table["Amount"] = recurring_table["Amount"].map(lambda value: f"{value:,.2f}")
            render_html_table(recurring_table)

    with goal_col:
        st.subheader("Savings Goals")
        with st.form("goal_form", clear_on_submit=True):
            goal_name = st.text_input("Goal name")
            target_amount = st.number_input("Target amount", min_value=0.01, step=100.0)
            saved_amount = st.number_input("Already saved", min_value=0.0, step=100.0)
            target_date = st.date_input("Target date", value=datetime.date.today() + datetime.timedelta(days=365))
            if st.form_submit_button("Add Goal"):
                if goal_name.strip():
                    database.add_goal(goal_name, target_amount, saved_amount, target_date.strftime("%Y-%m-%d"))
                    st.success("Savings goal added.")
                    st.rerun()

        goals = database.get_goals()
        for goal in goals:
            progress = goal["saved_amount"] / goal["target_amount"]
            st.write(f"**{goal['name']}**")
            st.progress(min(progress, 1.0), text=f"{goal['saved_amount']:,.2f} / {goal['target_amount']:,.2f}")
            contribution = st.number_input("Contribution", min_value=0.0, step=50.0, key=f"goal_{goal['id']}")
            if st.button("Add Contribution", key=f"add_goal_{goal['id']}"):
                database.add_goal_progress(goal["id"], contribution)
                st.success("Contribution added.")
                st.rerun()

elif page == "Accounts & Import":
    render_page_header("Accounts & Import", "Organize accounts and bring in existing transaction data")
    account_col, import_col = st.columns(2)

    with account_col:
        st.subheader("Accounts")
        with st.form("account_form", clear_on_submit=True):
            account_name = st.text_input("Account name")
            starting_balance = st.number_input("Starting balance", step=100.0)
            if st.form_submit_button("Add Account"):
                if account_name.strip():
                    database.add_account(account_name, starting_balance)
                    st.success("Account added.")
                    st.rerun()
        accounts_table = pd.DataFrame(accounts).copy()
        if not accounts_table.empty:
            accounts_table["starting_balance"] = accounts_table["starting_balance"].map(lambda value: f"{value:,.2f}")
        render_html_table(accounts_table)

    with import_col:
        st.subheader("Import CSV")
        st.markdown('<div class="import-panel">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Choose a transaction CSV", type=["csv"])
        st.markdown('</div>', unsafe_allow_html=True)
        if uploaded_file:
            import_df = pd.read_csv(uploaded_file)
            render_html_table(import_df.head())
            required = {"date", "type", "category", "amount", "description"}
            if not required.issubset(import_df.columns):
                st.error(f"CSV must contain: {', '.join(sorted(required))}")
            elif st.button("Import Transactions"):
                valid = 0
                for row in import_df.itertuples(index=False):
                    try:
                        if row.type not in ("Income", "Expense") or float(row.amount) < 0:
                            continue
                        database.add_transaction(str(row.date), row.type, row.category,
                                                 float(row.amount), str(row.description),
                                                 account_options.get("Default", 1))
                        valid += 1
                    except Exception:
                        continue
                st.success(f"Imported {valid} transactions.")
                st.rerun()

else:
    render_page_header("Export Data", "Download a complete snapshot for reporting or backup")
    if transactions.empty:
        st.info("No transactions available to export.")
    else:
        export_df = transactions.copy()
        export_df["date"] = export_df["date"].dt.strftime("%Y-%m-%d")
        export_table = export_df[["id", "date", "type", "category", "amount", "account", "description"]].copy()
        export_table["amount"] = export_table["amount"].map(lambda value: f"{value:,.2f}")
        render_html_table(export_table)

        csv_col, excel_col, pdf_col = st.columns(3)
        with csv_col:
            st.download_button("Download CSV", export_df.to_csv(index=False), "transactions.csv", "text/csv")
        with excel_col:
            st.download_button("Download Excel", generate_excel(export_df), "transactions.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        with pdf_col:
            st.download_button("Download PDF Report", generate_pdf(transactions), "expense_report.pdf",
                               "application/pdf")
