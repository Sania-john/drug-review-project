import os
import html
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from pymongo import MongoClient

# ============================================================
# DrugLens AI — Big Data Drug Review Analytics
# ============================================================
st.set_page_config(
    page_title="DrugLens AI | Intelligence Hub",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------- Theme ---------------------------
# MediCore-style dark healthcare UI: near-black canvas, emerald accent,
# glass panels, rounded cards, bold white headlines.
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #04080a;
        --panel: rgba(13, 22, 24, .85);
        --panel-2: #0b1416;
        --line: rgba(148, 190, 180, .14);
        --line-strong: rgba(16, 217, 122, .35);
        --text: #f3f8f6;
        --muted: #8aa39b;
        --green: #10d97a;
        --green-soft: rgba(16, 217, 122, .12);
        --teal: #2dd4bf;
        --amber: #f59e0b;
        --red: #f97316;
    }

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp {
        background:
            radial-gradient(ellipse 60% 40% at 15% -5%, rgba(16, 217, 122, .10), transparent 60%),
            radial-gradient(ellipse 50% 40% at 95% 10%, rgba(45, 212, 191, .07), transparent 60%),
            #04080a;
        color: var(--text);
    }
    .block-container { padding-top: 1.4rem; max-width: 1280px; }
    [data-testid="stHeader"] { background: transparent; }

    /* ---------- Sidebar (icon-rail feel) ---------- */
    [data-testid="stSidebar"] {
        background: #060c0e;
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
    .brand { display:flex; align-items:center; gap:.6rem; margin-bottom:.2rem; }
    .brand-logo {
        width: 34px; height: 34px; border-radius: 10px;
        display:grid; place-items:center; font-size: 1.05rem;
        background: var(--green-soft); border: 1px solid var(--line-strong);
    }
    .brand-name { font-weight: 800; font-size: 1.25rem; color: var(--text); letter-spacing: -.02em; }
    .brand-name span { color: var(--green); }
    .brand-sub { color: var(--muted); font-size: .68rem; letter-spacing: .16em; font-weight: 600; margin: 0 0 .4rem 2.65rem; }

    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color: var(--muted); font-size: .68rem; font-weight: 700; letter-spacing: .16em;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: .2rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: .55rem .75rem; border-radius: 12px; border: 1px solid transparent;
        transition: all .18s ease; width: 100%;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: var(--green-soft); border-color: var(--line);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: var(--green-soft); border-color: var(--line-strong);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: var(--green) !important; font-weight: 600; }
    /* hide the radio circle, keep only the label text */
    [data-testid="stSidebar"] [role="radiogroup"] label > div:not(:has([data-testid="stMarkdownContainer"])),
    [data-testid="stSidebar"] [role="radiogroup"] label[data-baseweb="radio"] > div:first-child,
    [data-testid="stSidebar"] [role="radiogroup"] label > span:first-child { display: none !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label { cursor: pointer; }

    /* ---------- Typography ---------- */
    h1, h2, h3 { color: var(--text) !important; font-family: 'Inter', sans-serif !important; letter-spacing: -.03em; font-weight: 700 !important; }
    h2 { font-size: 1.7rem !important; }
    h3 { font-size: 1.15rem !important; }
    p, label, [data-testid="stCaptionContainer"] { color: #b4c7c0; }
    .small-note { color: var(--green); font-size: .7rem; font-weight: 700; letter-spacing: .2em; text-transform: uppercase; }

    /* ---------- Hero ---------- */
    .hero-wrap { display: grid; grid-template-columns: 1.05fr 1fr; gap: 2rem; align-items: center; margin: .6rem 0 2rem; }
    @media (max-width: 960px) { .hero-wrap { grid-template-columns: 1fr; } }
    .hero-pill {
        display: inline-flex; align-items: center; gap: .5rem;
        padding: .3rem .8rem; border-radius: 999px;
        border: 1px solid var(--line-strong); background: var(--green-soft);
        color: var(--green); font-size: .72rem; font-weight: 700; letter-spacing: .12em;
    }
    .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); box-shadow: 0 0 10px var(--green); animation: pulse 1.8s infinite; }
    @keyframes pulse { 50% { opacity: .35; } }
    .hero-title {
        font: 800 clamp(2.6rem, 5.2vw, 4.3rem)/1.04 'Inter', sans-serif;
        letter-spacing: -.045em; color: #fff; margin: 1rem 0 1rem;
    }
    .hero-title em { font-style: normal; color: var(--green); }
    .hero-copy { color: #9bb3ab; font-size: 1.05rem; max-width: 520px; margin: 0 0 1.6rem; line-height: 1.6; }
    .feature-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: .8rem; max-width: 560px; }
    .feature { text-align: left; }
    .feature .ico {
        width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center;
        background: var(--green-soft); border: 1px solid var(--line); font-size: 1.15rem; margin-bottom: .5rem;
    }
    .feature b { display: block; color: var(--text); font-size: .8rem; font-weight: 600; }
    .feature span { color: var(--muted); font-size: .7rem; }

    /* Preview "dashboard" card in hero */
    .preview {
        border: 1px solid var(--line); border-radius: 22px; padding: 1.1rem;
        background: linear-gradient(160deg, rgba(14, 26, 28, .95), rgba(7, 14, 15, .95));
        box-shadow: 0 30px 80px rgba(0,0,0,.5), 0 0 0 1px rgba(16,217,122,.04), 0 0 60px rgba(16,217,122,.07);
    }
    .preview-head { display:flex; justify-content:space-between; align-items:center; margin-bottom: .9rem; }
    .preview-head b { color: var(--text); font-size: .95rem; }
    .preview-head small { color: var(--muted); display:block; font-size: .7rem; }
    .live { color: var(--green); font-size: .65rem; font-weight: 700; background: var(--green-soft); padding: .15rem .5rem; border-radius: 6px; }
    .kpi-grid { display: grid; grid-template-columns: 1fr 1fr; gap: .7rem; }
    .kpi { border: 1px solid var(--line); border-radius: 14px; padding: .8rem .9rem; background: rgba(255,255,255,.015); }
    .kpi .lbl { color: var(--muted); font-size: .68rem; font-weight: 600; }
    .kpi .val { color: #fff; font-size: 1.7rem; font-weight: 700; letter-spacing: -.03em; line-height: 1.2; }
    .kpi .val.g { color: var(--green); }
    .kpi .sub { color: var(--muted); font-size: .66rem; }
    .dist { margin-top: .7rem; border: 1px solid var(--line); border-radius: 14px; padding: .8rem .9rem; }
    .dist .lbl { color: var(--muted); font-size: .68rem; font-weight: 600; margin-bottom: .5rem; display:flex; justify-content:space-between; }
    .bars { display:flex; align-items:flex-end; gap: 6px; height: 64px; }
    .bars div { flex: 1; border-radius: 4px 4px 0 0; background: linear-gradient(180deg, var(--green), rgba(16,217,122,.25)); min-height: 3px; }
    .bar-axis { display:flex; gap:6px; margin-top: 4px; }
    .bar-axis span { flex:1; text-align:center; color: var(--muted); font-size:.6rem; }

    /* Compact page header (non-overview pages) */
    .page-head { display:flex; align-items:center; gap:.8rem; margin: .2rem 0 1.2rem; }
    .page-head h1 { margin: 0; font-size: 1.9rem !important; }

    /* ---------- Cards / metrics ---------- */
    [data-testid="stMetric"] {
        background: var(--panel); border: 1px solid var(--line);
        padding: 18px 20px; border-radius: 18px;
        transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease;
    }
    [data-testid="stMetric"]:hover { transform: translateY(-3px); border-color: var(--line-strong); box-shadow: 0 10px 40px rgba(16,217,122,.08); }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 600; }
    [data-testid="stMetricValue"] { color: #fff !important; font-weight: 700; letter-spacing: -.03em; }
    [data-testid="stMetricDelta"] { color: var(--green) !important; }
    [data-testid="stVerticalBlockBorderWrapper"] > div { border-color: var(--line) !important; border-radius: 18px !important; }
    div[data-testid="stPlotlyChart"] {
        background: var(--panel); border: 1px solid var(--line);
        border-radius: 18px; padding: .6rem .6rem .2rem;
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 14px; overflow: hidden; }

    /* ---------- Buttons & inputs ---------- */
    .stButton > button, .stDownloadButton > button {
        border: 0; border-radius: 12px; background: var(--green); color: #03120a;
        font-weight: 700; padding: .55rem 1.2rem; transition: all .2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: #2cf095; color: #03120a; transform: translateY(-1px);
        box-shadow: 0 8px 28px rgba(16, 217, 122, .3);
    }
    .stDownloadButton > button:disabled { background: #1a2a28; color: #55706a; }
    [data-testid="stSelectbox"] > div > div,
    [data-testid="stTextInput"] input {
        background-color: var(--panel-2) !important; border: 1px solid var(--line) !important; border-radius: 12px !important; color: var(--text) !important;
    }
    [data-testid="stSelectbox"] > div > div:focus-within,
    [data-testid="stTextInput"] input:focus { border-color: var(--green) !important; box-shadow: 0 0 0 1px var(--green) !important; }
    [data-testid="stAlert"] { border-radius: 14px; border: 1px solid var(--line); background: var(--panel); }
    hr { border-color: var(--line) !important; }
    a { color: var(--green) !important; }
    code { color: var(--green) !important; background: var(--green-soft) !important; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Shared Plotly look: transparent canvas, emerald palette.
import plotly.graph_objects as go
import plotly.io as pio

pio.templates["druglens"] = go.layout.Template(pio.templates["plotly_dark"])
pio.templates["druglens"].layout.update(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#b4c7c0"),
    colorway=["#10d97a", "#f59e0b", "#2dd4bf", "#f97316", "#60a5fa"],
    xaxis=dict(gridcolor="rgba(148,190,180,.08)", zerolinecolor="rgba(148,190,180,.12)"),
    yaxis=dict(gridcolor="rgba(148,190,180,.08)", zerolinecolor="rgba(148,190,180,.12)"),
    title=dict(font=dict(size=15, color="#f3f8f6")),
)
GREEN_SCALE = ["#0b4d33", "#10d97a"]
WARN_SCALE = ["#7c2d12", "#f59e0b"]
PAIR_COLORS = ["#10d97a", "#f59e0b"]

# ----------------------- File locations ----------------------
PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_CANDIDATES = [
    PROJECT_DIR / "drug_reviews_processed.csv",
    PROJECT_DIR / "powerbi_data" / "drug_reviews_processed.csv",
    PROJECT_DIR / "drug review dataset.csv",
    PROJECT_DIR / "drug_review_dataset.csv",
    PROJECT_DIR / "powerbi_data" / "drug review dataset.csv",
    PROJECT_DIR / "powerbi_data" / "drug_review_dataset.csv",
    Path.home() / "Downloads" / "drug_reviews_processed.csv",
    Path.home() / "Downloads" / "drug review dataset.csv",
]
DEFAULT_PBIX_CANDIDATES = [
    PROJECT_DIR / "bgdata.pbix",
    PROJECT_DIR / "drug_review.pbix",
    PROJECT_DIR / "powerbi_data" / "bgdata.pbix",
    Path.home() / "Downloads" / "bgdata.pbix",
    Path.home() / "Downloads" / "drug_review.pbix",
]
POWERBI_EMBED_URL = os.getenv("POWERBI_EMBED_URL", "").strip()
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")


def first_existing(paths):
    for path in paths:
        try:
            if path.is_file():
                return path
        except OSError:
            continue
    return None


# ---------------------- MongoDB connection -------------------
@st.cache_resource
def connect_mongodb(uri):
    client = MongoClient(uri, serverSelectionTimeoutMS=2500)
    client.admin.command("ping")
    return client, client["drug_db"]


mongo_client = None
db = None
mongo_error = None
try:
    mongo_client, db = connect_mongodb(MONGO_URI)
except Exception as exc:
    mongo_error = str(exc)


def load_collection(collection_name):
    """Load a MongoDB collection as a DataFrame; return empty on failure."""
    if db is None:
        return pd.DataFrame()
    try:
        records = list(db[collection_name].find())
        if not records:
            return pd.DataFrame()
        # Keep all user fields while dropping MongoDB's internal _id field.
        return pd.DataFrame(
            [{key: value for key, value in row.items() if key != "_id"}
             for row in records]
        )
    except Exception:
        return pd.DataFrame()


# ---------------------- Local CSV dataset --------------------
@st.cache_data(show_spinner="Loading drug review dataset...")
def load_raw_dataset(path_string, modified_time):
    # modified_time participates in the cache key so file updates reload.
    del modified_time
    frame = pd.read_csv(path_string, low_memory=False)
    # Accept both the original Drug Review dataset and the CSV exported from Colab.
    frame.columns = [str(column).strip() for column in frame.columns]
    lower_to_original = {column.lower(): column for column in frame.columns}
    aliases = {
        "drug": "drugName",
        "drugname": "drugName",
        "condition": "condition",
        "review": "review",
        "rating": "rating",
    }
    rename_map = {}
    for lower_name, target_name in aliases.items():
        if lower_name in lower_to_original and target_name not in frame.columns:
            rename_map[lower_to_original[lower_name]] = target_name
    if rename_map:
        frame = frame.rename(columns=rename_map)
    required = {"drugName", "condition", "review", "rating"}
    if not required.issubset(frame.columns):
        raise ValueError(
            "CSV must contain drug/drugName, condition, review, and rating columns. "
            f"Found: {', '.join(map(str, frame.columns))}"
        )
    frame["drugName"] = frame["drugName"].fillna("").astype(str).str.strip()
    frame["condition"] = frame["condition"].fillna("").astype(str).str.strip()
    frame["review"] = frame["review"].fillna("").astype(str).map(html.unescape)
    frame["rating"] = pd.to_numeric(frame["rating"], errors="coerce")
    frame = frame.dropna(subset=["rating"])
    frame = frame[
        (frame["drugName"] != "") &
        (frame["condition"] != "") &
        (frame["review"] != "")
    ].copy()
    frame["drug_lower"] = frame["drugName"].str.lower()
    frame["condition_lower"] = frame["condition"].str.lower()
    frame["review_lower"] = frame["review"].str.lower()
    return frame


dataset_path = first_existing(DEFAULT_DATASET_CANDIDATES)
raw_reviews = pd.DataFrame()
dataset_error = None
if dataset_path:
    try:
        raw_reviews = load_raw_dataset(
            str(dataset_path), dataset_path.stat().st_mtime
        )
    except Exception as exc:
        dataset_error = str(exc)

# ---------------------- Other collections --------------------
summary = load_collection("drug_summary")
mongo_effects = load_collection("side_effect_counts")

if not summary.empty:
    if "avg_rating" in summary.columns:
        summary["avg_rating"] = pd.to_numeric(summary["avg_rating"], errors="coerce")
    if "review_count" in summary.columns:
        summary["review_count"] = pd.to_numeric(summary["review_count"], errors="coerce")
    for col in ("condition", "drug"):
        if col in summary.columns:
            summary[col] = summary[col].fillna("").astype(str).str.strip()
    if not {"condition", "drug", "avg_rating"}.issubset(summary.columns):
        summary = pd.DataFrame()

if not mongo_effects.empty:
    if "_id" in mongo_effects.columns and "term" not in mongo_effects.columns:
        mongo_effects = mongo_effects.rename(columns={"_id": "term"})
    if "value" in mongo_effects.columns and "mentions" not in mongo_effects.columns:
        mongo_effects = mongo_effects.rename(columns={"value": "mentions"})
    if {"term", "mentions"}.issubset(mongo_effects.columns):
        mongo_effects["mentions"] = pd.to_numeric(
            mongo_effects["mentions"], errors="coerce"
        )
        mongo_effects = mongo_effects.dropna(subset=["mentions"])
    else:
        mongo_effects = pd.DataFrame()


# ---------------- Side-effect keyword analysis ----------------
SIDE_EFFECT_TERMS = [
    "nausea", "headache", "dizziness", "fatigue", "insomnia",
    "drowsiness", "rash", "weight gain", "dry mouth", "anxiety",
    "vomiting", "diarrhea", "constipation", "sweating", "depression",
    "pain", "itching", "cramps",
]


@st.cache_data(show_spinner="Calculating review keyword mentions...")
def calculate_side_effect_comparison(frame, terms):
    if frame.empty:
        return pd.DataFrame()
    rows = []
    total_reviews = len(frame)
    low = frame[frame["rating"] <= 4]
    for term in terms:
        all_mentions = frame["review_lower"].str.contains(
            term, regex=False, na=False
        )
        low_mentions = low["review_lower"].str.contains(
            term, regex=False, na=False
        )
        rows.append({
            "term": term,
            "all_reviews_mentions": int(all_mentions.sum()),
            "all_reviews_pct": round(100 * all_mentions.sum() / total_reviews, 3)
                if total_reviews else 0,
            "low_rated_mentions": int(low_mentions.sum()),
            "low_rated_pct": round(100 * low_mentions.sum() / len(low), 3)
                if len(low) else 0,
            "all_review_count": total_reviews,
            "low_rated_review_count": len(low),
        })
    return pd.DataFrame(rows).sort_values(
        "all_reviews_mentions", ascending=False
    )


side_effect_comparison = calculate_side_effect_comparison(
    raw_reviews, SIDE_EFFECT_TERMS
)

# Prefer the user's existing Power BI comparison export when available.
# Expected columns: term, all_reviews_pct, low_rated_pct.
# Extra count columns are retained if the CSV includes them.
SIDE_EFFECT_COMPARE_CANDIDATES = [
    PROJECT_DIR / "powerbi_data" / "side_effects_compare.csv",
    PROJECT_DIR / "side_effects_compare.csv",
]
side_effect_compare_path = first_existing(SIDE_EFFECT_COMPARE_CANDIDATES)
if side_effect_compare_path:
    try:
        powerbi_compare = pd.read_csv(side_effect_compare_path)
        powerbi_compare.columns = [
            str(column).strip().lower() for column in powerbi_compare.columns
        ]
        # Accommodate common alternative column labels from exported reports.
        rename_map = {}
        if "side_effect" in powerbi_compare.columns and "term" not in powerbi_compare.columns:
            rename_map["side_effect"] = "term"
        if "all_reviews_percentage" in powerbi_compare.columns and "all_reviews_pct" not in powerbi_compare.columns:
            rename_map["all_reviews_percentage"] = "all_reviews_pct"
        if "low_rated_percentage" in powerbi_compare.columns and "low_rated_pct" not in powerbi_compare.columns:
            rename_map["low_rated_percentage"] = "low_rated_pct"
        powerbi_compare = powerbi_compare.rename(columns=rename_map)

        if {"term", "all_reviews_pct", "low_rated_pct"}.issubset(powerbi_compare.columns):
            powerbi_compare["term"] = powerbi_compare["term"].astype(str)
            for column in ["all_reviews_pct", "low_rated_pct",
                           "all_reviews_mentions", "low_rated_mentions"]:
                if column in powerbi_compare.columns:
                    powerbi_compare[column] = pd.to_numeric(
                        powerbi_compare[column], errors="coerce"
                    )
            side_effect_comparison = powerbi_compare
    except Exception:
        # Keep the locally calculated comparison if the optional export is malformed.
        pass


# ---------------------- Local Spark outputs -------------------
SPARK_OUTPUT_DIR = PROJECT_DIR / "spark_output"
SPARK_OUTPUT_CANDIDATES = {
    "drug_summary": [
        SPARK_OUTPUT_DIR / "drug_summary.csv",
        PROJECT_DIR / "drug_summary.csv",
    ],
    "side_effect_counts": [
        SPARK_OUTPUT_DIR / "side_effect_counts.csv",
        PROJECT_DIR / "side_effect_counts.csv",
    ],
    "low_rating_side_effects": [
        SPARK_OUTPUT_DIR / "low_rating_side_effects.csv",
        PROJECT_DIR / "low_rating_side_effects.csv",
    ],
    "drug_side_effects": [
        SPARK_OUTPUT_DIR / "drug_side_effects.csv",
        PROJECT_DIR / "drug_side_effects.csv",
    ],
}


@st.cache_data(show_spinner="Loading Spark analytics outputs...")
def load_spark_csv(path_string, modified_time):
    del modified_time
    return pd.read_csv(path_string, low_memory=False)


def get_spark_output(key):
    path = first_existing(SPARK_OUTPUT_CANDIDATES[key])
    if path is None:
        return pd.DataFrame(), None
    try:
        frame = load_spark_csv(str(path), path.stat().st_mtime)
        frame.columns = [str(column).strip().lower() for column in frame.columns]
        return frame, path
    except Exception as exc:
        return pd.DataFrame(), f"ERROR: {exc}"


spark_drug_summary, spark_summary_path = get_spark_output("drug_summary")
spark_effect_counts, spark_effect_path = get_spark_output("side_effect_counts")
spark_low_effects, spark_low_effect_path = get_spark_output("low_rating_side_effects")
spark_drug_effects, spark_drug_effect_path = get_spark_output("drug_side_effects")


def normalize_spark_columns():
    # Coerce numeric output columns and normalize text columns for reliable charts.
    for frame, numeric_cols, text_cols in [
        (spark_drug_summary, ["avg_rating", "review_count"], ["condition", "drug"]),
        (spark_effect_counts, ["reviews", "mentions", "count"], ["term"]),
        (spark_low_effects, ["reviews", "mentions", "count"], ["term"]),
        (spark_drug_effects, ["reviews", "mentions", "count"], ["drug", "term"]),
    ]:
        for col in numeric_cols:
            if col in frame.columns:
                frame[col] = pd.to_numeric(frame[col], errors="coerce")
        for col in text_cols:
            if col in frame.columns:
                frame[col] = frame[col].fillna("").astype(str).str.strip()


normalize_spark_columns()

# ----------------------- Sidebar navigation -------------------
st.sidebar.markdown(
    '<div class="brand"><div class="brand-logo">🧬</div>'
    '<div class="brand-name">DrugLens <span>AI</span></div></div>'
    '<div class="brand-sub">DRUG INTELLIGENCE</div>',
    unsafe_allow_html=True,
)
st.sidebar.divider()

NAV_ITEMS = {
    "📊  Overview": "Overview",
    "⚡  Spark Processing": "Spark Processing",
    "🔎  Drug Explorer": "Drug Explorer",
    "🧪  Side-Effect Intelligence": "Side-Effect Intelligence",
    "📈  Power BI Dashboard": "Power BI Dashboard",
    "🧠  About Project": "About Project",
}
page = NAV_ITEMS[st.sidebar.radio("NAVIGATION", list(NAV_ITEMS.keys()))]

st.sidebar.divider()
st.sidebar.caption("SYSTEM STATUS")
if db is not None:
    st.sidebar.success("MongoDB connected")
else:
    st.sidebar.warning("MongoDB unavailable")

if dataset_path:
    st.sidebar.success("Review CSV found")
else:
    st.sidebar.warning("Review CSV not found")

st.sidebar.caption("Google Colab / Spark • Python • Pandas • MongoDB • Power BI")

# ---------------------------- Header --------------------------
def hero_stats():
    """Real numbers for the hero preview card, with graceful fallbacks."""
    stats = {"reviews": "—", "drugs": "—", "conditions": "—", "rating": "—", "dist": []}
    if not raw_reviews.empty:
        stats["reviews"] = f"{len(raw_reviews):,}"
        stats["drugs"] = f"{raw_reviews['drugName'].nunique():,}"
        stats["conditions"] = f"{raw_reviews['condition'].nunique():,}"
        stats["rating"] = f"{raw_reviews['rating'].mean():.2f}"
        counts = raw_reviews["rating"].round().clip(1, 10).value_counts()
        stats["dist"] = [int(counts.get(i, 0)) for i in range(1, 11)]
    elif not summary.empty:
        if "review_count" in summary.columns:
            stats["reviews"] = f"{int(summary['review_count'].fillna(0).sum()):,}"
        stats["drugs"] = f"{summary['drug'].nunique():,}"
        stats["conditions"] = f"{summary['condition'].nunique():,}"
        stats["rating"] = f"{summary['avg_rating'].mean():.2f}"
    return stats


if page == "Overview":
    hs_ = hero_stats()
    peak = max(hs_["dist"]) if hs_["dist"] else 0
    bars = "".join(
        f'<div style="height:{max(5, round(100 * v / peak))}%"></div>' for v in hs_["dist"]
    ) if peak else ""
    axis = "".join(f"<span>{i}</span>" for i in range(1, 11)) if peak else ""
    dist_block = (
        f'<div class="dist"><div class="lbl"><span>Rating distribution</span><span>1 – 10</span></div>'
        f'<div class="bars">{bars}</div><div class="bar-axis">{axis}</div></div>'
    ) if peak else ""

    st.markdown(
        f"""
        <section class="hero-wrap">
          <div>
            <span class="hero-pill"><span class="dot"></span>PHARMACEUTICAL ANALYTICS</span>
            <div class="hero-title">DrugLens <em>AI</em><br><span style="font-size:.52em;letter-spacing:-.03em;display:inline-block;margin-top:.25em;">Big Data Analytics<br>for Drug Reviews</span></div>
            <p class="hero-copy">Big-data analytics on patient drug reviews — ratings, conditions and
            side-effect signals, processed with Spark and MongoDB.</p>
            <div class="feature-row">
              <div class="feature"><div class="ico">⭐</div><b>Rating Analytics</b><span>Best drug by condition</span></div>
              <div class="feature"><div class="ico">🧪</div><b>Side-Effect Mining</b><span>Review text signals</span></div>
              <div class="feature"><div class="ico">⚡</div><b>Spark Processing</b><span>Scalable pipelines</span></div>
              <div class="feature"><div class="ico">🗄️</div><b>MongoDB Storage</b><span>Document analytics</span></div>
            </div>
          </div>
          <div class="preview">
            <div class="preview-head">
              <div><b>Review Intelligence</b><small>Live from your dataset</small></div>
              <span class="live">● LIVE</span>
            </div>
            <div class="kpi-grid">
              <div class="kpi"><div class="lbl">Total Reviews</div><div class="val">{hs_["reviews"]}</div><div class="sub">patient-reported</div></div>
              <div class="kpi"><div class="lbl">Mean Rating</div><div class="val g">{hs_["rating"]}</div><div class="sub">out of 10</div></div>
              <div class="kpi"><div class="lbl">Unique Drugs</div><div class="val">{hs_["drugs"]}</div><div class="sub">tracked</div></div>
              <div class="kpi"><div class="lbl">Conditions</div><div class="val">{hs_["conditions"]}</div><div class="sub">covered</div></div>
            </div>
            {dist_block}
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
else:
    page_titles = {
        "Spark Processing": "Spark Processing",
        "Drug Explorer": "Drug Explorer",
        "Side-Effect Intelligence": "Side-Effect Intelligence",
        "Power BI Dashboard": "Power BI Dashboard",
        "About Project": "About Project",
    }
    st.markdown(
        f'<div class="page-head"><span class="hero-pill"><span class="dot"></span>DRUGLENS AI</span>'
        f'<h1>{page_titles.get(page, page)}</h1></div>',
        unsafe_allow_html=True,
    )

# ---------------------- Spark Processing ----------------------
if page == "Spark Processing":
    st.markdown(
        "This page displays the CSV outputs generated by `spark_jobs.py`. "
        "Run the Spark job first; the dashboard reads the saved results from `spark_output/`."
    )

    spark_frames = [
        ("Drug summary", spark_drug_summary, spark_summary_path),
        ("Side-effect counts", spark_effect_counts, spark_effect_path),
        ("Low-rating side effects", spark_low_effects, spark_low_effect_path),
        ("Drug / side-effect pairs", spark_drug_effects, spark_drug_effect_path),
    ]
    present_count = sum(not frame.empty for _, frame, _ in spark_frames)
    if present_count:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Spark output tables", f"{present_count}/4")
        m2.metric("Drug-condition pairs", f"{len(spark_drug_summary):,}")
        m3.metric(
            "Side-effect terms",
            f"{spark_effect_counts['term'].nunique():,}" if "term" in spark_effect_counts.columns else "N/A",
        )
        m4.metric("Drug-effect pairs", f"{len(spark_drug_effects):,}")
        st.caption(f"Spark output directory: `{SPARK_OUTPUT_DIR}`")

        if not spark_drug_summary.empty:
            st.markdown("### ⭐ Drug rating summary")
            if {"drug", "condition", "avg_rating"}.issubset(spark_drug_summary.columns):
                summary_view = spark_drug_summary.copy()
                condition_values = sorted(summary_view["condition"].replace("", pd.NA).dropna().unique().tolist())
                selected_spark_condition = st.selectbox(
                    "Filter Spark summary by condition",
                    ["All conditions"] + condition_values,
                    key="spark_condition_filter",
                )
                if selected_spark_condition != "All conditions":
                    summary_view = summary_view[summary_view["condition"] == selected_spark_condition]
                if not summary_view.empty:
                    top_spark = summary_view.nlargest(10, "avg_rating")
                    fig = px.bar(
                        top_spark.sort_values("avg_rating"),
                        x="avg_rating", y="drug", orientation="h",
                        color="avg_rating",
                        hover_data=[c for c in ["condition", "review_count"] if c in top_spark.columns],
                        title="Top 10 Average-Rated Drug Entries",
                        labels={"avg_rating": "Average rating", "drug": "Drug"},
                        color_continuous_scale=GREEN_SCALE,
                    )
                    fig.update_layout(template="druglens", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig, use_container_width=True)
                st.dataframe(summary_view, use_container_width=True)
            else:
                st.warning("drug_summary.csv must contain condition, drug, and avg_rating columns.")

        if not spark_effect_counts.empty and "term" in spark_effect_counts.columns:
            st.markdown("### 🧪 Most-mentioned side-effect terms")
            effect_count_col = next((c for c in ["reviews", "mentions", "count"] if c in spark_effect_counts.columns), None)
            if effect_count_col:
                top_effects = spark_effect_counts.nlargest(15, effect_count_col).sort_values(effect_count_col)
                fig = px.bar(
                    top_effects, x=effect_count_col, y="term", orientation="h",
                    title="Top Side-Effect Keyword Mentions (Spark)",
                    labels={effect_count_col: "Reviews / mentions", "term": "Term"},
                    color=effect_count_col, color_continuous_scale=GREEN_SCALE,
                )
                fig.update_layout(template="druglens", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            st.dataframe(spark_effect_counts, use_container_width=True)

        if not spark_low_effects.empty and "term" in spark_low_effects.columns:
            st.markdown("### ⚠️ Side effects in low-rated reviews (rating ≤ 4)")
            low_count_col = next((c for c in ["reviews", "mentions", "count"] if c in spark_low_effects.columns), None)
            if low_count_col:
                low_view = spark_low_effects.nlargest(15, low_count_col).sort_values(low_count_col)
                fig = px.bar(
                    low_view, x=low_count_col, y="term", orientation="h",
                    title="Most-mentioned Terms in Low-rated Reviews",
                    labels={low_count_col: "Low-rated reviews / mentions", "term": "Term"},
                    color=low_count_col, color_continuous_scale=WARN_SCALE,
                )
                fig.update_layout(template="druglens", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            st.dataframe(spark_low_effects, use_container_width=True)

        if not spark_drug_effects.empty:
            st.markdown("### 🔬 Drug-specific side-effect terms")
            if {"drug", "term"}.issubset(spark_drug_effects.columns):
                drug_names = sorted(spark_drug_effects["drug"].replace("", pd.NA).dropna().unique().tolist())
                selected_spark_drug = st.selectbox(
                    "Select a drug to inspect keyword mentions",
                    ["All drugs"] + drug_names,
                    key="spark_drug_effect_filter",
                )
                drug_effect_view = spark_drug_effects.copy()
                if selected_spark_drug != "All drugs":
                    drug_effect_view = drug_effect_view[drug_effect_view["drug"] == selected_spark_drug]
                count_col = next((c for c in ["reviews", "mentions", "count"] if c in drug_effect_view.columns), None)
                if count_col and not drug_effect_view.empty:
                    plot_view = drug_effect_view.nlargest(15, count_col).sort_values(count_col)
                    fig = px.bar(
                        plot_view, x=count_col, y="term", orientation="h",
                        title="Side-effect keywords by drug",
                        labels={count_col: "Reviews / mentions", "term": "Term"},
                        color=count_col, color_continuous_scale=GREEN_SCALE,
                    )
                    fig.update_layout(template="druglens", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig, use_container_width=True)
                st.dataframe(drug_effect_view, use_container_width=True)

        for label, frame, path in spark_frames:
            if isinstance(path, str) and path.startswith("ERROR:"):
                st.error(f"{label}: {path}")

        st.download_button(
            "Download Spark drug summary",
            data=spark_drug_summary.to_csv(index=False).encode("utf-8"),
            file_name="drug_summary.csv",
            mime="text/csv",
            disabled=spark_drug_summary.empty,
        )
    else:
        st.warning("No Spark output CSVs were found yet.")
        st.code(
            '$env:JAVA_HOME = "$env:LOCALAPPDATA\\Programs\\Eclipse Adoptium\\jdk-21.0.12.101-hotspot"\n'
            '$env:Path = "$env:JAVA_HOME\\bin;$env:Path"\n'
            '$env:PYTHONHASHSEED = "0"\n'
            "python spark_jobs.py",
            language="powershell",
        )
        st.info(
            "After the job completes, check that `spark_output` contains "
            "`drug_summary.csv`, `side_effect_counts.csv`, "
            "`low_rating_side_effects.csv`, and `drug_side_effects.csv`, "
            "then refresh this Streamlit page."
        )

# -------------------------- Overview --------------------------
if page == "Overview":
    st.markdown("### Analytics Overview")

    if not summary.empty:
        total_pairs = len(summary)
        total_summary_reviews = (
            int(summary["review_count"].fillna(0).sum())
            if "review_count" in summary.columns else 0
        )
        avg_rating = summary["avg_rating"].mean()
        conditions_count = summary["condition"].nunique()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Drug-condition pairs", f"{total_pairs:,}")
        c2.metric("Reviews represented", f"{total_summary_reviews:,}")
        c3.metric("Conditions", f"{conditions_count:,}")
        c4.metric(
            "Mean average rating",
            f"{avg_rating:.2f} / 10" if pd.notna(avg_rating) else "N/A",
        )

        st.markdown("### Rating Intelligence")
        condition_options = sorted(
            summary["condition"].replace("", pd.NA).dropna().unique().tolist()
        )
        selected_condition = st.selectbox(
            "Filter by condition", ["All conditions"] + condition_options
        )
        view = summary.copy()
        if selected_condition != "All conditions":
            view = view[view["condition"] == selected_condition]

        if not view.empty:
            top = view.nlargest(10, "avg_rating").copy()
            fig = px.bar(
                top.sort_values("avg_rating"),
                x="avg_rating",
                y="drug",
                color="avg_rating",
                orientation="h",
                hover_data=["condition", "review_count"]
                if "review_count" in top.columns else ["condition"],
                color_continuous_scale=GREEN_SCALE,
                title="Top 10 Highest-Rated Drug Entries",
                labels={"avg_rating": "Average rating", "drug": "Drug"},
            )
            fig.update_layout(
                template="druglens",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No records match the selected condition.")
    elif not raw_reviews.empty:
        c1, c2, c3 = st.columns(3)
        c1.metric("Clean review records", f"{len(raw_reviews):,}")
        c2.metric("Unique drugs", f"{raw_reviews['drugName'].nunique():,}")
        c3.metric("Conditions", f"{raw_reviews['condition'].nunique():,}")
        st.info(
            "The local CSV is loaded. Run your MongoDB processing scripts "
            "to populate the drug_summary collection for rating summaries."
        )
    else:
        st.warning(
            "No summary data or source CSV was found. Put 'drug review dataset.csv' "
            "in the same folder as app.py, or start MongoDB and populate drug_db."
        )

    if dataset_path:
        st.caption(f"Source CSV: {dataset_path}")

# ------------------------- Drug Explorer ----------------------
elif page == "Drug Explorer":

    if not summary.empty:
        drug_options = sorted(
            summary["drug"].replace("", pd.NA).dropna().unique().tolist()
        )
        if drug_options:
            selected_drug = st.selectbox("Search or select a drug", drug_options)
            result = summary[summary["drug"] == selected_drug].copy()

            c1, c2, c3 = st.columns(3)
            c1.metric("Conditions listed", f"{result['condition'].nunique():,}")
            mean_rating = result["avg_rating"].mean()
            c2.metric(
                "Mean rating",
                f"{mean_rating:.2f} / 10" if pd.notna(mean_rating) else "N/A",
            )
            if "review_count" in result.columns:
                c3.metric(
                    "Reviews represented",
                    f"{int(result['review_count'].fillna(0).sum()):,}",
                )

            fig = px.bar(
                result.sort_values("avg_rating"),
                x="avg_rating",
                y="condition",
                color="avg_rating",
                orientation="h",
                color_continuous_scale=GREEN_SCALE,
                title="Average Rating by Condition",
                labels={"avg_rating": "Average rating", "condition": "Condition"},
            )
            fig.update_layout(
                template="druglens",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(result, use_container_width=True)
        else:
            st.info("No drug names are available in drug_summary.")

    elif not raw_reviews.empty:
        drug_options = sorted(raw_reviews["drugName"].unique().tolist())
        selected_drug = st.selectbox("Search or select a drug", drug_options)
        result = raw_reviews[raw_reviews["drugName"] == selected_drug]
        c1, c2 = st.columns(2)
        c1.metric("Review records", f"{len(result):,}")
        c2.metric("Mean rating", f"{result['rating'].mean():.2f} / 10")
        st.dataframe(
            result[[c for c in ["condition", "rating", "date", "usefulCount", "review"]
                    if c in result.columns]].head(100),
            use_container_width=True,
        )
    else:
        st.warning("Drug data is unavailable. Add the source CSV or populate MongoDB.")

# ------------------- Side-Effect Intelligence -----------------
elif page == "Side-Effect Intelligence":
    st.markdown(
        "Compare how often tracked terms appear in all reviews and in low-rated "
        "reviews (rating ≤ 4). These are text mentions, not verified clinical rates."
    )

    # Prefer local source CSV for a meaningful comparison. It can calculate
    # both all-review and low-rated percentages from the original review text.
    if not side_effect_comparison.empty:
        a, b, c = st.columns(3)
        if {"all_review_count", "low_rated_review_count"}.issubset(side_effect_comparison.columns):
            total = int(side_effect_comparison["all_review_count"].iloc[0])
            low_total = int(side_effect_comparison["low_rated_review_count"].iloc[0])
            a.metric("Reviews analyzed", f"{total:,}")
            b.metric("Low-rated reviews (≤ 4)", f"{low_total:,}")
        else:
            a.metric("Comparison source", "Power BI CSV" if side_effect_compare_path else "CSV analysis")
            b.metric("Percentage metrics", "Available")
        c.metric("Tracked terms", f"{len(side_effect_comparison):,}")

        if side_effect_compare_path:
            st.caption(f"Using existing Power BI export: {side_effect_compare_path}")

        st.divider()
        search_term = st.text_input(
            "Search a side-effect term",
            placeholder="e.g. headache, nausea, dizziness",
        )
        view = side_effect_comparison.copy()
        if search_term.strip():
            view = view[
                view["term"].str.contains(search_term.strip(), case=False, regex=False)
            ]

        metric_choice = st.radio(
            "Compare by",
            ["Percentage of reviews", "Number of mentions"],
            horizontal=True,
        )
        if metric_choice == "Percentage of reviews":
            chart_view = view.melt(
                id_vars=["term"],
                value_vars=["all_reviews_pct", "low_rated_pct"],
                var_name="review_group",
                value_name="percentage",
            )
            chart_view["review_group"] = chart_view["review_group"].map({
                "all_reviews_pct": "All reviews",
                "low_rated_pct": "Low-rated reviews (≤ 4)",
            })
            fig = px.bar(
                chart_view,
                x="term",
                y="percentage",
                color="review_group",
                barmode="group",
                title="Side-Effect Term Prevalence: All vs Low-Rated Reviews",
                labels={"term": "Tracked term", "percentage": "Reviews mentioning term (%)",
                        "review_group": "Review group"},
                color_discrete_sequence=PAIR_COLORS,
            )
        else:
            if {"all_reviews_mentions", "low_rated_mentions"}.issubset(view.columns):
                count_columns = ["all_reviews_mentions", "low_rated_mentions"]
            elif {"all_reviews_count", "low_rated_count"}.issubset(view.columns):
                count_columns = ["all_reviews_count", "low_rated_count"]
            else:
                count_columns = []

            if count_columns:
                chart_view = view.melt(
                    id_vars=["term"],
                    value_vars=count_columns,
                    var_name="review_group",
                    value_name="mentions",
                )
                chart_view["review_group"] = chart_view["review_group"].map({
                    count_columns[0]: "All reviews",
                    count_columns[1]: "Low-rated reviews (≤ 4)",
                })
                fig = px.bar(
                    chart_view,
                    x="term",
                    y="mentions",
                    color="review_group",
                    barmode="group",
                    title="Side-Effect Keyword Mentions: All vs Low-Rated Reviews",
                    labels={"term": "Tracked term", "mentions": "Reviews mentioning term",
                            "review_group": "Review group"},
                    color_discrete_sequence=PAIR_COLORS,
                )
            else:
                st.info(
                    "The selected Power BI CSV contains percentages but no mention counts. "
                    "Choose 'Percentage of reviews' to chart the available fields."
                )
                st.stop()

        fig.update_layout(
            template="druglens",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis_tickangle=-35,
            legend_title_text="",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(view, use_container_width=True)

        st.download_button(
            "Download comparison CSV",
            data=view.to_csv(index=False).encode("utf-8"),
            file_name="side_effects_compare.csv",
            mime="text/csv",
        )
        st.caption(
            "A review is counted once per term if the term occurs anywhere in its text. "
            "Terms can appear in positive, negative, or negated statements; the chart "
            "does not determine whether a medicine caused a symptom."
        )

    elif not mongo_effects.empty:
        st.info(
            "The source review CSV was not found, so this page is showing MongoDB "
            "keyword counts only. The comparison chart needs the original review CSV."
        )
        st.metric("Tracked terms", f"{mongo_effects['term'].nunique():,}")
        fig = px.bar(
            mongo_effects.nlargest(15, "mentions").sort_values("mentions"),
            x="mentions",
            y="term",
            orientation="h",
            color="mentions",
            color_continuous_scale=GREEN_SCALE,
            title="Most Mentioned Side-Effect Terms",
            labels={"mentions": "Keyword mentions", "term": "Term"},
        )
        fig.update_layout(
            template="druglens",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(mongo_effects, use_container_width=True)
    else:
        st.warning(
            "Side-effect analysis needs 'drug review dataset.csv' beside app.py "
            "or the side_effect_counts collection in MongoDB."
        )
        if dataset_error:
            st.error(dataset_error)

# ---------------------- Power BI Dashboard --------------------
elif page == "Power BI Dashboard":
    st.markdown(
        "Your Power BI report is `bgdata.pbix`. A local `.pbix` file cannot be "
        "rendered directly inside Streamlit; open it in Power BI Desktop, or use "
        "an authorized embed URL to display it inside this page."
    )

    pbix_path = first_existing(DEFAULT_PBIX_CANDIDATES)

    if POWERBI_EMBED_URL:
        st.success("Power BI embed URL detected.")
        st.components.v1.iframe(
            POWERBI_EMBED_URL,
            height=760,
            scrolling=True,
        )
        st.caption(
            "Make sure the embed method is authorized for your audience and data. "
            "Do not publish private report data publicly."
        )
    else:
        st.info("No Power BI embed URL is configured.")
        if pbix_path:
            st.success(f"Power BI file found: {pbix_path}")
            try:
                with open(pbix_path, "rb") as file_handle:
                    st.download_button(
                        "Download / copy Power BI report",
                        data=file_handle.read(),
                        file_name=pbix_path.name,
                        mime="application/octet-stream",
                    )
            except OSError as exc:
                st.warning(f"Could not read the PBIX file: {exc}")

            st.markdown("**To open the dashboard:**")
            st.code(str(pbix_path), language="text")
            st.markdown(
                "1. Open Power BI Desktop.\n"
                "2. Select **File → Open report**.\n"
                "3. Choose `bgdata.pbix` from the path shown above.\n"
                "4. Use your existing report pages: Best Drug by Condition, "
                "Side-Effect Analysis, and Drug Lookup."
            )
        else:
            st.warning(
                "Could not locate bgdata.pbix automatically. Copy it into the "
                "same folder as app.py, or into the Downloads folder for the "
                "Windows account running Streamlit."
            )
            st.caption(
                "Expected locations include the project folder and "
                "~/Downloads/bgdata.pbix."
            )

        st.markdown("#### Optional: embed a published report")
        st.markdown(
            "If you have a suitable Power BI embed URL, set the environment "
            "variable before starting Streamlit. Example for PowerShell:"
        )
        st.code(
            '$env:POWERBI_EMBED_URL="YOUR_AUTHORIZED_EMBED_URL"\n'
            "streamlit run app.py",
            language="powershell",
        )
        st.caption(
            "Do not put passwords, access tokens, or private credentials in app.py. "
            "A public Publish to web link can expose the report to anyone."
        )

    st.divider()
    st.markdown("#### Power BI data files")
    expected_csvs = [
        PROJECT_DIR / "powerbi_data" / "drug_summary.csv",
        PROJECT_DIR / "powerbi_data" / "side_effects_compare.csv",
        PROJECT_DIR / "powerbi_data" / "drug_side_effects.csv",
        PROJECT_DIR / "drug_summary.csv",
        PROJECT_DIR / "side_effects_compare.csv",
        PROJECT_DIR / "drug_side_effects.csv",
    ]
    found_csvs = []
    seen = set()
    for path in expected_csvs:
        if path.is_file() and str(path.resolve()) not in seen:
            found_csvs.append(path)
            seen.add(str(path.resolve()))

    if found_csvs:
        for path in found_csvs:
            st.write(f"✅ `{path}`")
    else:
        st.write(
            "No Power BI CSV exports found beside app.py or in powerbi_data/. "
            "The app calculates the side-effect comparison directly from the "
            "source review CSV when available."
        )

# --------------------------- About ----------------------------
elif page == "About Project":
    st.markdown("""
    **Project title:** DrugLens AI — Big Data Analytics of Drug Reviews

    **Objective:** Process drug-review data, summarize ratings by drug and
    condition, and identify frequently mentioned terms in review text.

    **Technology stack**
    - Python and Pandas — data cleaning and preparation
    - MongoDB — document storage and aggregation
    - MapReduce / aggregation pipelines — data processing
    - Streamlit and Plotly — interactive application and visualizations
    - Power BI — business intelligence reporting

    **Data workflow**

    `CSV → Cleaning → MongoDB → MapReduce / Aggregation → Analytics → Dashboard`

    **Interpretation note:** User ratings and review text reflect reported
    experiences. Keyword counts are not verified clinical side-effect rates
    and do not establish that a medicine caused a symptom.
    """)

# ---------------------------- Footer -------------------------
st.divider()
st.markdown(
    "<p class='small-note' style='text-align:center;'>"
    "DRUGLENS AI • BIG DATA INTELLIGENCE • ACADEMIC PROJECT"
    "</p>",
    unsafe_allow_html=True,
)