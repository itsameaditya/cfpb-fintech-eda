# Are Fintechs Failing Consumers?
### An EDA of 14M+ CFPB Consumer Complaints

**Data:** [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) — live U.S. government regulatory data, updated daily

---

The fintech pitch is simple: faster, fairer, more transparent financial services. This project stress-tests that claim using 14 million real consumer complaints filed with the CFPB against banks, credit unions, and fintechs from 2011–2024.

The core question: **are fintechs actually delivering better consumer outcomes, or are they just growing faster than their support infrastructure can handle?**

## What I found

Fintechs respond quickly — 98.7% timely response rate, comparable to traditional banks. But speed isn't the same as resolution.

**Resolution Quality Score (RQS)** — a weighted metric I built from CFPB response types (monetary relief → 1.0, explanation only → 0.3, no relief → 0.1) — tells a different story:

| | Fintech | Traditional Bank |
|---|---|---|
| Resolution Quality Score | 0.34 | 0.42 |
| Timely response rate | 98.7% | 99.2% |
| Consumer dispute rate | 15.9% | 20.8% |
| Complaint CAGR 2015–2024 | +28.4% | +11.2% |

Chi-square on resolution outcomes: χ²=32,191, p≈0, Cramér's V=0.15. The gap is statistically robust with a moderate effect size.

The NLP analysis makes the failure mode concrete — "frozen", "locked", "unprotected" are disproportionately fintech terms. When a fintech freezes an account, there's no branch to walk into. The same instant-freeze capability that makes fraud prevention fast becomes a consumer harm vector without proper appeals infrastructure.

Late 2024 shows an anomalous spike (Isolation Forest: Aug–Dec flagged at ~280–300K complaints/month vs the usual 150–200K). Worth watching.

## Notebook

The full analysis is in [`notebooks/cfpb_fintech_eda.ipynb`](notebooks/cfpb_fintech_eda.ipynb) — GitHub renders it inline. Alternatively, open [`cfpb_fintech_eda_executed.ipynb`](notebooks/cfpb_fintech_eda_executed.ipynb) to see all Plotly chart outputs.

Sections:
- Data loading strategy (chunked reads on 7.8GB)
- Data quality & missingness analysis (MNAR patterns)
- Complaint volume over time with macro event annotations
- Fintech vs bank resolution quality comparison + statistical tests
- Product & issue breakdown, company deep-dive
- US choropleth maps
- NLP on complaint narratives (log-odds, bigrams, word clouds)
- Isolation Forest anomaly detection

## Running locally

```bash
pip install pandas numpy plotly scipy scikit-learn missingno wordcloud statsmodels matplotlib
```

Download the dataset (~1.7GB compressed):
```bash
mkdir data && curl -L -o data/complaints.csv.zip https://files.consumerfinance.gov/ccdb/complaints.csv.zip && unzip data/complaints.csv.zip -d data/
```

Then:
```bash
cd notebooks && jupyter nbconvert --to notebook --execute cfpb_fintech_eda.ipynb \
  --output cfpb_fintech_eda_executed.ipynb \
  --ExecutePreprocessor.timeout=1800
```

Or just open it interactively in Jupyter.

## Stack

Python · Pandas · Plotly · Scipy · Scikit-learn · Missingno · WordCloud · Jupyter
