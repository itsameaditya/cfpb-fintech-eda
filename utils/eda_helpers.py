import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
import warnings
warnings.filterwarnings("ignore")

FINTECH_COLOR  = "#6366f1"
BANK_COLOR     = "#f59e0b"
NEUTRAL_COLOR  = "#64748b"
DANGER_COLOR   = "#ef4444"
SUCCESS_COLOR  = "#22c55e"
BG_COLOR       = "#0f172a"
GRID_COLOR     = "#1e293b"
TEXT_COLOR     = "#e2e8f0"

PLOTLY_TEMPLATE = "plotly_dark"

FINTECH_COMPANIES = [
    "paypal", "venmo", "cash app", "square", "block", "chime",
    "robinhood", "coinbase", "apple", "google", "stripe", "sofi",
    "affirm", "klarna", "afterpay", "lendinglub", "upstart", "avant",
    "green dot", "netspend", "wise", "transferwise", "moneygram",
    "western union", "remitly", "zelle", "early warning", "varo",
    "current", "dave", "earnin", "brigit", "possible finance",
    "oportun", "prosper", "funding circle", "kabbage", "ondeck",
    "bluevine", "brex", "ramp", "mercury", "novo bank",
]

TRADITIONAL_BANKS = [
    "jpmorgan", "chase bank", "bank of america", "wells fargo",
    "citibank", "citigroup", "capital one", "synchrony", "discover",
    "american express", "u.s. bank", "us bank", "pnc bank",
    "td bank", "regions bank", "fifth third", "huntington",
    "citizens bank", "suntrust", "bb&t", "truist", "ally bank",
    "barclays", "hsbc", "navy federal", "usaa",
]

KEY_FINTECH_DISPLAY = {
    "paypal": "PayPal",
    "cash app": "Cash App",
    "chime": "Chime",
    "venmo": "Venmo",
    "coinbase": "Coinbase",
    "robinhood": "Robinhood",
    "sofi": "SoFi",
    "affirm": "Affirm",
    "klarna": "Klarna",
    "green dot": "Green Dot",
    "zelle": "Zelle / Early Warning",
}


def classify_company(company_name: str) -> str:
    if pd.isna(company_name):
        return "Unknown"
    name = company_name.lower()
    if any(f in name for f in FINTECH_COMPANIES):
        return "Fintech"
    if any(b in name for b in TRADITIONAL_BANKS):
        return "Traditional Bank"
    return "Other"


def get_fintech_label(company_name: str) -> str:
    if pd.isna(company_name):
        return None
    name = company_name.lower()
    for key, label in KEY_FINTECH_DISPLAY.items():
        if key in name:
            return label
    return None


def missing_summary(df: pd.DataFrame) -> pd.DataFrame:
    total = len(df)
    summary = pd.DataFrame({
        "missing_count": df.isna().sum(),
        "missing_pct":   (df.isna().sum() / total * 100).round(2),
        "dtype":         df.dtypes.astype(str),
        "unique_values": df.nunique(),
    }).sort_values("missing_pct", ascending=False)
    return summary


def describe_categorical(series: pd.Series, top_n: int = 15) -> pd.DataFrame:
    vc = series.value_counts().head(top_n)
    total = series.notna().sum()
    df = pd.DataFrame({
        "count": vc,
        "pct":   (vc / total * 100).round(2),
    })
    df["cumulative_pct"] = df["pct"].cumsum().round(2)
    return df


RESPONSE_SCORES = {
    "Closed with monetary relief":     1.0,
    "Closed with non-monetary relief": 0.6,
    "Closed with explanation":         0.3,
    "Closed without relief":           0.1,
    "Untimely response":               0.0,
    "In progress":                     np.nan,
}

def resolution_score(response: str) -> float:
    if pd.isna(response):
        return np.nan
    for key, score in RESPONSE_SCORES.items():
        if key.lower() in response.lower():
            return score
    return np.nan


def chi2_test(df: pd.DataFrame, col1: str, col2: str) -> dict:
    ct = pd.crosstab(df[col1], df[col2])
    chi2, p, dof, expected = stats.chi2_contingency(ct)
    n = ct.values.sum()
    cramers_v = np.sqrt(chi2 / (n * (min(ct.shape) - 1)))
    return {
        "chi2": round(chi2, 4),
        "p_value": p,
        "dof": dof,
        "cramers_v": round(cramers_v, 4),
        "significant": p < 0.05,
    }


def mannwhitney_test(group_a: pd.Series, group_b: pd.Series,
                     name_a: str = "A", name_b: str = "B") -> dict:
    a = group_a.dropna()
    b = group_b.dropna()
    u_stat, p = stats.mannwhitneyu(a, b, alternative="two-sided")
    n1, n2 = len(a), len(b)
    rank_biserial = 1 - (2 * u_stat) / (n1 * n2)
    return {
        "group_a": name_a,
        "group_b": name_b,
        "n_a": n1,
        "n_b": n2,
        "median_a": round(a.median(), 4),
        "median_b": round(b.median(), 4),
        "u_stat": round(u_stat, 2),
        "p_value": p,
        "rank_biserial_r": round(rank_biserial, 4),
        "significant": p < 0.05,
    }


def ks_normality_test(series: pd.Series) -> dict:
    clean = series.dropna()
    stat, p = stats.kstest(clean, "norm", args=(clean.mean(), clean.std()))
    return {"ks_stat": round(stat, 4), "p_value": p, "is_normal": p > 0.05}


def apply_dark_theme(fig: go.Figure, title: str = "", height: int = 500) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        title=dict(text=title, font=dict(size=18, color=TEXT_COLOR), x=0.02),
        paper_bgcolor=BG_COLOR,
        plot_bgcolor=GRID_COLOR,
        font=dict(color=TEXT_COLOR, family="Inter, system-ui, sans-serif"),
        height=height,
        margin=dict(l=60, r=30, t=60, b=60),
        legend=dict(bgcolor="rgba(0,0,0,0.3)", borderwidth=0),
    )
    fig.update_xaxes(gridcolor="#334155", showgrid=True, zeroline=False)
    fig.update_yaxes(gridcolor="#334155", showgrid=True, zeroline=False)
    return fig


def bar_chart(df: pd.DataFrame, x: str, y: str,
              title: str = "", color: str = FINTECH_COLOR,
              orientation: str = "v", height: int = 450) -> go.Figure:
    if orientation == "h":
        fig = px.bar(df, x=y, y=x, orientation="h",
                     color_discrete_sequence=[color])
    else:
        fig = px.bar(df, x=x, y=y, color_discrete_sequence=[color])
    return apply_dark_theme(fig, title, height)


def annotate_events(fig: go.Figure, events: list[dict]) -> go.Figure:
    for ev in events:
        fig.add_vline(
            x=ev["date"], line_dash="dot",
            line_color=ev.get("color", "#94a3b8"),
            line_width=1.5,
        )
        fig.add_annotation(
            x=ev["date"], yref="paper", y=0.98,
            text=ev["label"],
            showarrow=False,
            font=dict(size=10, color=ev.get("color", "#94a3b8")),
            textangle=-90, xanchor="right",
        )
    return fig


KEY_EVENTS = [
    {"date": "2020-03-01", "label": "COVID-19 Lockdowns",   "color": "#ef4444"},
    {"date": "2021-01-01", "label": "Stimulus Checks",      "color": "#22c55e"},
    {"date": "2021-11-01", "label": "Crypto ATH",           "color": "#f59e0b"},
    {"date": "2022-03-01", "label": "Fed Rate Hikes Begin", "color": "#a78bfa"},
    {"date": "2022-11-01", "label": "FTX Collapse",         "color": "#ef4444"},
    {"date": "2023-03-01", "label": "SVB Failure",          "color": "#f97316"},
]
