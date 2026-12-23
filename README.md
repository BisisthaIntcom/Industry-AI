# GCP25 — Gen AI ROI Stories

A Streamlit application showcasing **25 real-world Gen AI ROI stories** from global enterprises, organised across **21 industries** and **4 ROI categories**.

## Live Demo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://industry-ai.streamlit.app)

---

## What's Inside

| Metric | Value |
|---|---|
| Customer stories | 25 |
| Industries covered | 21 |
| ROI categories | 4 (Cost Reduction, Productivity, Ops Efficiency, Revenue Growth) |
| Countries | 12+ |

**Featured companies:** AES, General Mills, Wayfair, Mercado Libre, Commerzbank, Deutsche Bank, The Home Depot, Kraft Heinz, L'Oréal, Honeywell, MEDITECH, Etsy, Rivian, and more.

---

## Features

- **Browse & Filter** — filter by industry, ROI category, GCP service, or free-text search
- **Story Deep-Dive** — full company profile, ROI metrics, GCP services used
- **Pipeline Demo** — visualise the AI pipeline behind each use case (RAG, Agentic, Search, etc.)
- **Hybrid RAG Search** — BM25 + ChromaDB semantic search with Reciprocal Rank Fusion
- **Analytics Dashboard** — impact scores, ROI distribution charts, industry breakdown

---

## Run Locally

```bash
git clone https://github.com/BisisthaIntcom/Industry-AI.git
cd Industry-AI
pip install -r requirements.txt
streamlit run app.py
```

---

## Deploy on Streamlit Cloud

1. Fork or push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Set **Main file path** to `app.py`
5. Click **Deploy** — no secrets or environment variables needed

---

## Project Structure

```
├── app.py              # Main Streamlit application
├── data.py             # All 25 customer stories (static dataset)
├── pipeline.py         # Pipeline templates per use-case type
├── rag_engine.py       # Hybrid BM25 + ChromaDB RAG search engine
├── scrape.py           # Scraper used to collect the original stories
├── flyer.html          # Printable one-page flyer (all 25 stories)
├── requirements.txt    # Python dependencies
├── .streamlit/
│   └── config.toml     # Streamlit theme configuration
└── marketing/
    └── flyer.html      # Marketing one-pager
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Search | BM25 (`rank-bm25`) + ChromaDB (in-memory) |
| Fusion | Reciprocal Rank Fusion (RRF) |
| Charts | Plotly Express |
| Data | Static Python dict (no DB required) |

---

## Source

Stories sourced from: [25 of my favourite Gen AI ROI customer stories](https://cloud.google.com/transform/25-of-my-favorite-roi-customer-stories-gen-ai) by Oliver Parker, VP Global Gen AI GTM, Google Cloud (July 2025).
