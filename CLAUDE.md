# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Portfolio EDA project analyzing 14.15M CFPB consumer complaints to investigate whether fintechs resolve consumer issues less effectively than traditional banks.

**Dataset:** `data/complaints.csv` — 7.8GB, downloaded from `https://files.consumerfinance.gov/ccdb/complaints.csv.zip`. Do not re-download unless explicitly asked.

## Running the Notebook

```bash
# Interactive
jupyter notebook notebooks/cfpb_fintech_eda.ipynb

# Non-interactive execution (~5 min, processes 14M rows) — must run from notebooks/
cd notebooks && jupyter nbconvert --to notebook --execute cfpb_fintech_eda.ipynb \
  --output cfpb_fintech_eda_executed.ipynb \
  --ExecutePreprocessor.timeout=1800 \
  --ExecutePreprocessor.kernel_name=python3

# Export to HTML
cd notebooks && jupyter nbconvert --to html cfpb_fintech_eda_executed.ipynb
```

**Must run from `notebooks/`** — nbconvert resolves the output path relative to the input, so running from the project root doubles the directory prefix.

## Architecture

```
utils/eda_helpers.py               ← imported via sys.path.append("../utils")
notebooks/cfpb_fintech_eda.ipynb   ← source notebook (no outputs)
notebooks/cfpb_fintech_eda_executed.ipynb  ← with outputs
outputs/figures/                   ← wordcloud.png and any other saved statics
data/complaints.csv                ← raw data, never modified
```

### Data loading

The notebook uses a **two-pass strategy** — never load all 14M rows at once:

1. **Pass 1:** `pd.read_csv(..., chunksize=200_000)` over the full CSV, minimal columns. Produces `agg_df` used for all aggregate analysis.
2. **Pass 2:** 1M rows sampled proportionally by year from `agg_df`.
3. **Narrative pass:** Separate chunked read filtered to rows with `Consumer consent provided? == "Consent provided"` for NLP.

`parse_dates` must only include columns also present in `usecols`. `"Date sent to company"` is not in Pass 1's `usecols` — don't add it to `parse_dates` there.

### `utils/eda_helpers.py`

No docstrings by design. Key exports:

| Export | Purpose |
|---|---|
| `classify_company(name)` | Returns `"Fintech"`, `"Traditional Bank"`, or `"Other"` via substring match |
| `get_fintech_label(name)` | Clean display name for known fintechs (e.g. `"Cash App"`), or `None` |
| `resolution_score(response)` | Maps CFPB response strings to a 0–1 Resolution Quality Score (RQS) |
| `chi2_test(df, col1, col2)` | Chi-square test returning χ², p-value, dof, Cramér's V |
| `mannwhitney_test(a, b)` | Mann–Whitney U with rank-biserial effect size |
| `apply_dark_theme(fig, title)` | Dark navy Plotly theme |
| `annotate_events(fig, events)` | Dotted vertical lines for macro events on time-series charts |
| `KEY_EVENTS` | Pre-defined COVID/FTX/SVB/etc. events list |

### Conventions

- All charts use **Plotly** (interactive). Matplotlib only for the wordcloud.
- Colors come from `eda_helpers.py` constants (`FINTECH_COLOR`, `BANK_COLOR`, etc.) — don't hardcode hex in the notebook.
- To add a company: append lowercase name to `FINTECH_COMPANIES`; for a display label also add to `KEY_FINTECH_DISPLAY`.
- `rqs` column is computed in the notebook (`agg_df["rqs"] = agg_df[...].apply(resolution_score)`) — it doesn't exist in the raw CSV.

### Style — intentional choices

The notebook and helpers were deliberately written to avoid AI-generated patterns. Do not "improve" these back:
- No `# ── section ───────` decorative dividers in code
- No section numbering (0., 1., 2. …)
- No formal H₀/H₁ notation in print statements — use plain English
- No docstrings on helper functions
- Print statements are terse and lowercase, not narrating what the cell just did
