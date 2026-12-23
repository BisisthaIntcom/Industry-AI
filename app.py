import streamlit as st
import pandas as pd
import plotly.express as px
from data import STORIES, INDUSTRIES, ROI_CATEGORIES, GCP_SERVICES, INDUSTRY_COLORS, ROI_CATEGORY_COLORS
from pipeline import get_pipeline, PIPELINES, USE_CASE_TYPES
import rag_engine

st.set_page_config(
    page_title="GCP Gen AI ROI Stories",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&display=swap');
  html, body, [class*="css"] { font-family: 'Google Sans', sans-serif; }

  /* hide default sidebar toggle */
  [data-testid="collapsedControl"] { display: none; }
  section[data-testid="stSidebar"] { display: none; }

  .hero {
    background: linear-gradient(135deg, #1a73e8 0%, #0d47a1 60%, #4285F4 100%);
    border-radius: 16px; padding: 2rem 2.5rem; color: white;
    box-shadow: 0 8px 32px rgba(26,115,232,0.25); margin-bottom: 1.2rem;
    display: flex; align-items: center; gap: 1.5rem;
  }
  .hero-logo { font-size: 3rem; }
  .hero h1  { font-size: 2rem; font-weight: 700; margin: 0; line-height: 1.2; }
  .hero p   { font-size: 0.95rem; opacity: 0.88; margin: 0.3rem 0 0; }

  .metric-card {
    background: white; border-radius: 12px; padding: 1rem 0.8rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.07); border-top: 4px solid #1a73e8;
    text-align: center;
  }
  .metric-card .val { font-size: 1.7rem; font-weight: 700; color: #1a73e8; }
  .metric-card .lbl { font-size: 0.75rem; color: #666; margin-top: 2px; }

  /* filter bar */
  .filter-bar {
    background: #f8f9fa; border-radius: 12px; padding: 1rem 1.2rem;
    margin: 1rem 0; border: 1px solid #e0e0e0;
  }
  .filter-label { font-size: 0.75rem; color: #555; font-weight: 600;
                  text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 3px; }

  /* example chips */
  .chip-row { display: flex; flex-wrap: wrap; gap: 6px; margin: 0.6rem 0 0.2rem; }
  .chip {
    display: inline-block; padding: 4px 14px; border-radius: 20px; cursor: pointer;
    font-size: 0.8rem; font-weight: 600; border: 1.5px solid #dadce0;
    background: white; color: #3c4043; transition: all 0.15s;
  }
  .chip:hover { background: #E8F0FE; border-color: #1a73e8; color: #1a73e8; }

  /* story cards */
  .badge {
    display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 600; margin: 2px 2px 0 0;
    background: #E8F0FE; color: #1a73e8;
  }
  .badge-cat {
    display: inline-block; padding: 2px 10px; border-radius: 20px;
    font-size: 0.72rem; font-weight: 600; margin: 2px 2px 0 0;
  }
  .stExpander { border: 1px solid #E8F0FE !important; border-radius: 10px !important; }
  .impact-bar  { height: 5px; border-radius: 3px; background: #E8F0FE; margin-top: 5px; }
  .impact-fill { height: 5px; border-radius: 3px; background: linear-gradient(90deg,#1a73e8,#34A853); }

  .section-title {
    font-size: 1.15rem; font-weight: 700; color: #202124;
    margin: 1.2rem 0 0.6rem; border-bottom: 2px solid #E8F0FE; padding-bottom: 0.3rem;
  }
  .result-count { font-size: 0.85rem; color: #666; margin: 0.4rem 0 0.8rem; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-logo">☁️</div>
  <div>
    <h1>Google Cloud: 25 Gen AI ROI Customer Stories</h1>
    <p>How the world's leading organizations achieve transformational ROI with Vertex AI, Gemini & Google Cloud</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Top metrics row ───────────────────────────────────────────────────────────
m1, m2, m3, m4, m5, m6 = st.columns(6)
for col, val, lbl in [
    (m1, "25",    "Customer Stories"),
    (m2, "21",    "Industries"),
    (m3, "9",     "Countries"),
    (m4, "$100M+","Top Cost Saving"),
    (m5, "400%",  "Top Productivity Gain"),
    (m6, "99%",   "Top Cost Reduction"),
]:
    col.markdown(f'<div class="metric-card"><div class="val">{val}</div><div class="lbl">{lbl}</div></div>', unsafe_allow_html=True)

st.markdown("<div style='margin-top:1rem;'></div>", unsafe_allow_html=True)

# ── Horizontal filter bar ─────────────────────────────────────────────────────
st.markdown('<div class="filter-bar">', unsafe_allow_html=True)

fc1, fc2, fc3, fc4, fc5 = st.columns([3, 2, 2, 2, 1.5])
with fc1:
    st.markdown('<div class="filter-label">Search</div>', unsafe_allow_html=True)
    search = st.text_input("search", label_visibility="collapsed",
                           placeholder="Company, use case, keyword…", key="search_main")
with fc2:
    st.markdown('<div class="filter-label">Industry</div>', unsafe_allow_html=True)
    sel_industry = st.multiselect("industry", label_visibility="collapsed",
                                  options=INDUSTRIES, default=[], placeholder="All industries", key="ind")
with fc3:
    st.markdown('<div class="filter-label">ROI Category</div>', unsafe_allow_html=True)
    sel_roi_cat = st.multiselect("roi", label_visibility="collapsed",
                                 options=ROI_CATEGORIES, default=[], placeholder="All categories", key="roi")
with fc4:
    st.markdown('<div class="filter-label">GCP Service</div>', unsafe_allow_html=True)
    sel_service = st.multiselect("service", label_visibility="collapsed",
                                 options=GCP_SERVICES, default=[], placeholder="All services", key="svc")
with fc5:
    st.markdown('<div class="filter-label">Sort by</div>', unsafe_allow_html=True)
    sort_by = st.selectbox("sort", label_visibility="collapsed",
                           options=["Impact ↓", "Company A→Z", "ROI Type", "Industry"], key="sort")

st.markdown('</div>', unsafe_allow_html=True)

# ── Example query chips ───────────────────────────────────────────────────────
st.markdown("**Try an example:**", unsafe_allow_html=False)
chip_cols = st.columns(10)
chip_examples = [
    ("🏆 All stories",   ""),
    ("⚡ 99% cost cut",  "audit"),
    ("🏦 Banking AI",    "bank"),
    ("🛒 Retail search", "search"),
    ("🏥 Healthcare",    "health"),
    ("🚚 Logistics",     "delivery"),
    ("🔒 Security ops",  "security"),
    ("🤖 AI agents",     "agent"),
    ("💰 $100M savings", "general mills"),
    ("📺 Media AI",      "globo"),
]
active_chip = ""
for idx, (label, query) in enumerate(chip_examples):
    with chip_cols[idx]:
        if st.button(label, key=f"chip_{idx}", use_container_width=True):
            active_chip = query

# Chip overrides text search
effective_search = active_chip if active_chip != "" or st.session_state.get("_chip_active") else search

# ── Filter logic ──────────────────────────────────────────────────────────────
filtered = STORIES[:]

q = effective_search.lower().strip()
if q:
    filtered = [
        s for s in filtered
        if q in s["company"].lower()
        or q in s["use_case"].lower()
        or q in s["description"].lower()
        or q in s["industry"].lower()
        or any(q in svc.lower() for svc in s["gcp_services"])
    ]

if sel_industry:
    filtered = [s for s in filtered if s["industry"] in sel_industry]
if sel_roi_cat:
    filtered = [s for s in filtered if s["roi_category"] in sel_roi_cat]
if sel_service:
    filtered = [s for s in filtered if any(svc in s["gcp_services"] for svc in sel_service)]

if sort_by == "Impact ↓":
    filtered = sorted(filtered, key=lambda x: x["impact_score"], reverse=True)
elif sort_by == "Company A→Z":
    filtered = sorted(filtered, key=lambda x: x["company"])
elif sort_by == "ROI Type":
    filtered = sorted(filtered, key=lambda x: x["roi_category"])
elif sort_by == "Industry":
    filtered = sorted(filtered, key=lambda x: x["industry"])

# ── Tabs ──────────────────────────────────────────────────────────────────────
st.markdown("<div style='margin-top:0.6rem;'></div>", unsafe_allow_html=True)
# Initialise RAG engine once
rag_engine.init_rag(STORIES)

# Session state for demo selection
if "demo_story_id" not in st.session_state:
    st.session_state.demo_story_id = None

tab_stories, tab_analytics, tab_table, tab_pipeline, tab_chat = st.tabs([
    "📋  Story Cards", "📊  Analytics", "📄  Data Table",
    "🤖  Pipeline Demo", "💬  Chatbot (10 Languages)"
])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — STORY CARDS
# ════════════════════════════════════════════════════════════════════════════════
with tab_stories:
    active_q = q or ", ".join(sel_industry) or ", ".join(sel_roi_cat)
    if active_q:
        st.markdown(f'<div class="result-count">🔎 <strong>{len(filtered)}</strong> of {len(STORIES)} stories match <em>"{active_q}"</em></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="result-count">Showing all <strong>{len(filtered)}</strong> stories</div>', unsafe_allow_html=True)

    if not filtered:
        st.info("No stories match your filters. Try clearing some filters or use the **All stories** chip above.")
    else:
        for i in range(0, len(filtered), 2):
            cols = st.columns(2, gap="medium")
            for j, col in enumerate(cols):
                if i + j >= len(filtered):
                    break
                s = filtered[i + j]
                cat_color = ROI_CATEGORY_COLORS.get(s["roi_category"], "#1a73e8")
                ind_color = INDUSTRY_COLORS.get(s["industry"], "#1a73e8")
                impact_pct = int(s["impact_score"] * 10)

                with col:
                    with st.expander(f"**#{s['id']} {s['company']}** · {s['roi_headline']}", expanded=False):
                        st.markdown(f"""
                        <div style="margin-bottom:0.5rem;">
                          <span class="badge-cat" style="background:{cat_color}20;color:{cat_color};border:1px solid {cat_color}44;">{s['roi_category']}</span>
                          <span class="badge-cat" style="background:{ind_color}20;color:{ind_color};border:1px solid {ind_color}44;">{s['industry']}</span>
                          <span class="badge">🌍 {s['country']}</span>
                        </div>
                        <p style="font-size:0.9rem;font-weight:600;color:#1a73e8;margin:0 0 0.4rem;">🎯 {s['use_case']}</p>
                        <p style="font-size:0.85rem;color:#333;line-height:1.55;margin:0 0 0.8rem;">{s['description']}</p>
                        """, unsafe_allow_html=True)

                        st.markdown("**📈 Key ROI Metrics**")
                        for k, v in s["roi_metrics"].items():
                            st.markdown(f"- **{k}**: {v}")

                        svc_badges = "".join(f'<span class="badge">⚙️ {svc}</span>' for svc in s["gcp_services"])
                        st.markdown(f"**🛠 GCP Services**<br>{svc_badges}", unsafe_allow_html=True)

                        st.markdown(f"""
                        <p style="font-size:0.76rem;color:#888;margin:0.8rem 0 0.15rem;">Impact Score: {s['impact_score']}/10</p>
                        <div class="impact-bar"><div class="impact-fill" style="width:{impact_pct}%;"></div></div>
                        <br><a href="{s['source']}" target="_blank" style="font-size:0.78rem;color:#1a73e8;text-decoration:none;">📰 Read full story →</a>
                        """, unsafe_allow_html=True)

                        if st.button(f"🚀 Demo Pipeline — {s['company']}", key=f"demo_{s['id']}", use_container_width=True):
                            st.session_state.demo_story_id = s["id"]
                            st.info(f"Pipeline loaded for **{s['company']}** — go to the **🤖 Pipeline Demo** tab to run it.")

# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — ANALYTICS
# ════════════════════════════════════════════════════════════════════════════════
with tab_analytics:
    df = pd.DataFrame(STORIES)

    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        st.markdown('<div class="section-title">Stories by ROI Category</div>', unsafe_allow_html=True)
        cat_counts = df["roi_category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig_cat = px.pie(cat_counts, values="Count", names="Category",
                         color="Category", color_discrete_map=ROI_CATEGORY_COLORS,
                         hole=0.42, template="plotly_white")
        fig_cat.update_layout(height=360, margin=dict(l=0,r=0,t=10,b=10))
        fig_cat.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(fig_cat, use_container_width=True)

    with col_r:
        st.markdown('<div class="section-title">Impact Score by Company</div>', unsafe_allow_html=True)
        df_sorted = df.sort_values("impact_score", ascending=True)
        fig_imp = px.bar(df_sorted, x="impact_score", y="company", orientation="h",
                         color="roi_category", color_discrete_map=ROI_CATEGORY_COLORS,
                         template="plotly_white",
                         labels={"impact_score":"Score","company":"","roi_category":"Category"})
        fig_imp.update_layout(height=360, margin=dict(l=0,r=10,t=10,b=10), legend=dict(orientation="h",y=-0.15))
        st.plotly_chart(fig_imp, use_container_width=True)

    st.markdown('<div class="section-title">GCP Services — Usage Frequency</div>', unsafe_allow_html=True)
    svc_flat = [svc for s in STORIES for svc in s["gcp_services"]]
    svc_counts = pd.Series(svc_flat).value_counts().reset_index()
    svc_counts.columns = ["Service", "Count"]
    fig_svc = px.bar(svc_counts, x="Service", y="Count",
                     color_discrete_sequence=["#1a73e8"], template="plotly_white")
    fig_svc.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=10), xaxis_tickangle=-30)
    st.plotly_chart(fig_svc, use_container_width=True)

    col3, col4 = st.columns(2, gap="large")

    with col3:
        st.markdown('<div class="section-title">Stories by Industry</div>', unsafe_allow_html=True)
        ind_counts = df["industry"].value_counts().reset_index()
        ind_counts.columns = ["Industry", "Count"]
        fig_ind = px.bar(ind_counts, x="Count", y="Industry", orientation="h",
                         color="Industry", color_discrete_map=INDUSTRY_COLORS, template="plotly_white")
        fig_ind.update_layout(showlegend=False, height=480,
                              margin=dict(l=0,r=10,t=10,b=10), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_ind, use_container_width=True)

    with col4:
        st.markdown('<div class="section-title">Stories by Country</div>', unsafe_allow_html=True)
        country_counts = df["country"].value_counts().reset_index()
        country_counts.columns = ["Country", "Count"]
        fig_co = px.bar(country_counts, x="Country", y="Count",
                        color_discrete_sequence=["#34A853"], template="plotly_white")
        fig_co.update_layout(height=240, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig_co, use_container_width=True)

        st.markdown('<div class="section-title">Category × Industry Breakdown</div>', unsafe_allow_html=True)
        cat_df = df.groupby(["roi_category","industry"]).size().reset_index(name="count")
        fig_sun = px.sunburst(cat_df, path=["roi_category","industry"], values="count",
                              color="roi_category", color_discrete_map=ROI_CATEGORY_COLORS,
                              template="plotly_white")
        fig_sun.update_layout(height=240, margin=dict(l=0,r=0,t=10,b=10))
        st.plotly_chart(fig_sun, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 — DATA TABLE
# ════════════════════════════════════════════════════════════════════════════════
with tab_table:
    st.markdown('<div class="section-title">All Stories — Sortable & Exportable</div>', unsafe_allow_html=True)

    table_data = [{
        "#": s["id"],
        "Company": s["company"],
        "Country": s["country"],
        "Industry": s["industry"],
        "Use Case": s["use_case"],
        "ROI Headline": s["roi_headline"],
        "ROI Category": s["roi_category"],
        "GCP Services": ", ".join(s["gcp_services"]),
        "Impact Score": s["impact_score"],
    } for s in filtered]

    df_table = pd.DataFrame(table_data)
    st.dataframe(
        df_table, use_container_width=True, height=520,
        column_config={
            "#": st.column_config.NumberColumn(width="small"),
            "Impact Score": st.column_config.ProgressColumn(min_value=0, max_value=10, format="%d/10"),
            "ROI Headline": st.column_config.TextColumn(width="large"),
        },
    )

    col_dl1, col_dl2, _ = st.columns([1, 1, 4])
    with col_dl1:
        st.download_button("⬇️ Download CSV", data=df_table.to_csv(index=False),
                           file_name="gcp_genai_roi_stories.csv", mime="text/csv")
    with col_dl2:
        st.download_button("⬇️ Download JSON",
                           data=pd.DataFrame(STORIES).to_json(orient="records", indent=2),
                           file_name="gcp_genai_roi_stories.json", mime="application/json")

# ════════════════════════════════════════════════════════════════════════════════
# TAB 4 — PIPELINE DEMO
# ════════════════════════════════════════════════════════════════════════════════
with tab_pipeline:
    st.markdown('<div class="section-title">🤖 Agentic Pipeline Generator</div>', unsafe_allow_html=True)
    st.markdown("Select any of the 25 GCP use cases to see the full AI pipeline — then run a live demo query using **BM25 + ChromaDB hybrid search**.")

    # Story selector
    story_options = {f"#{s['id']} {s['company']} — {s['use_case']}": s["id"] for s in STORIES}
    default_label = next((k for k, v in story_options.items() if v == st.session_state.demo_story_id), list(story_options.keys())[0])
    selected_label = st.selectbox("Choose a use case:", list(story_options.keys()), index=list(story_options.keys()).index(default_label))
    selected_id = story_options[selected_label]
    selected_story = next(s for s in STORIES if s["id"] == selected_id)
    pipeline = get_pipeline(selected_id)

    pl_color = pipeline["color"]

    # Pipeline header
    st.markdown(f"""
    <div style="background:{pl_color}18;border-left:5px solid {pl_color};border-radius:10px;padding:1rem 1.4rem;margin:0.8rem 0;">
      <div style="font-size:1.1rem;font-weight:700;color:{pl_color};">{pipeline['label']}</div>
      <div style="font-size:0.87rem;color:#444;margin-top:0.4rem;">{pipeline['description']}</div>
    </div>
    """, unsafe_allow_html=True)

    # Pipeline steps diagram
    st.markdown("**Pipeline Steps:**")
    steps = pipeline["steps"]
    n = len(steps)
    step_cols = st.columns(n)
    for i, (col, step) in enumerate(zip(step_cols, steps)):
        with col:
            arrow = "→" if i < n - 1 else ""
            st.markdown(f"""
            <div style="background:white;border:2px solid {pl_color}44;border-radius:10px;padding:0.6rem 0.4rem;text-align:center;min-height:120px;">
              <div style="font-size:1.6rem;">{step['icon']}</div>
              <div style="font-size:0.72rem;font-weight:700;color:{pl_color};margin:4px 0 2px;">{step['name']}</div>
              <div style="font-size:0.65rem;color:#666;line-height:1.3;">{step['tech']}</div>
            </div>
            <div style="text-align:center;font-size:1.2rem;color:{pl_color};margin-top:4px;">{'↓' if i < n-1 else ''}</div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Step details expander
    with st.expander("📋 Step-by-step details"):
        for i, step in enumerate(steps):
            st.markdown(f"**Step {i+1}: {step['icon']} {step['name']}**")
            c1, c2 = st.columns(2)
            c1.markdown(f"- **Tech:** {step['tech']}")
            c2.markdown(f"- **Output:** {step['output']}")

    st.markdown("---")

    # ── Live RAG Demo ──
    st.markdown(f"### 🔬 Live Demo: BM25 + ChromaDB Hybrid Search")
    st.markdown("Run a real query against the 25 GCP stories corpus. See how BM25 keyword search and ChromaDB semantic search find different results, then get fused by Reciprocal Rank Fusion.")

    # Example queries
    example_qs = pipeline["example_queries"]
    st.markdown("**Example queries for this use case:**")
    eq_cols = st.columns(len(example_qs))
    chosen_query = ""
    for i, (col, q) in enumerate(zip(eq_cols, example_qs)):
        with col:
            if st.button(q[:50] + ("…" if len(q) > 50 else ""), key=f"eq_{selected_id}_{i}", use_container_width=True):
                chosen_query = q

    demo_query = st.text_input("Or type your own query:", value=chosen_query, placeholder="e.g. Which companies reduced costs using AI agents?")

    if st.button("▶️ Run Pipeline", type="primary", use_container_width=False) and demo_query:
        with st.spinner("Running BM25... ChromaDB... Hybrid fusion..."):
            bm25_results   = rag_engine.bm25_search(demo_query, top_k=5)
            chroma_results = rag_engine.chroma_search(demo_query, top_k=5)
            hybrid_results = rag_engine.hybrid_search(demo_query, top_k=5)

        rc1, rc2, rc3 = st.columns(3)

        for col, results, title, color in [
            (rc1, bm25_results,   "🔑 BM25 (Keyword)", "#FF8F00"),
            (rc2, chroma_results, "🗄 ChromaDB (Semantic)", "#1a73e8"),
            (rc3, hybrid_results, "⚡ Hybrid RRF (Best)", "#34A853"),
        ]:
            with col:
                st.markdown(f"<div style='font-weight:700;color:{color};font-size:0.95rem;margin-bottom:6px;'>{title}</div>", unsafe_allow_html=True)
                if not results:
                    st.info("No matches found")
                for r in results:
                    s = r["story"]
                    st.markdown(f"""
                    <div style="background:white;border:1px solid {color}44;border-radius:8px;padding:0.5rem 0.7rem;margin-bottom:6px;">
                      <div style="font-weight:600;font-size:0.82rem;">#{s['id']} {s['company']}</div>
                      <div style="font-size:0.75rem;color:#555;">{s['use_case']}</div>
                      <div style="font-size:0.72rem;color:{color};margin-top:2px;">Score: {r['score']}</div>
                    </div>
                    """, unsafe_allow_html=True)

        # Show simulated LLM response
        st.markdown("---")
        st.markdown("**🤖 Simulated LLM Response** *(based on top hybrid result)*")
        if hybrid_results:
            top = hybrid_results[0]["story"]
            st.info(f"""**Query:** {demo_query}

**Retrieved context:** {top['company']} — {top['use_case']}
> "{top['description']}"

**Key ROI:** {top['roi_headline']}

**GCP Services used:** {', '.join(top['gcp_services'])}

*In a production system, this context would be passed to Gemini/GPT to generate a grounded, cited natural language answer.*""")

# ════════════════════════════════════════════════════════════════════════════════
# TAB 5 — MULTILINGUAL CHATBOT
# ════════════════════════════════════════════════════════════════════════════════
LANGUAGES = {
    "🇬🇧 English":    "en",
    "🇪🇸 Spanish":    "es",
    "🇫🇷 French":     "fr",
    "🇩🇪 German":     "de",
    "🇵🇹 Portuguese": "pt",
    "🇯🇵 Japanese":   "ja",
    "🇨🇳 Chinese":    "zh",
    "🇮🇳 Hindi":      "hi",
    "🇸🇦 Arabic":     "ar",
    "🇮🇹 Italian":    "it",
}

LANG_UI = {
    "en": {"placeholder": "Ask about any GCP customer story…",   "searching": "Searching…", "found": "Found", "stories": "relevant stories", "no_match": "No matching stories found. Try different keywords."},
    "es": {"placeholder": "Pregunta sobre historias de clientes GCP…", "searching": "Buscando…", "found": "Encontré", "stories": "historias relevantes", "no_match": "No se encontraron resultados. Intente otras palabras."},
    "fr": {"placeholder": "Posez une question sur les clients GCP…", "searching": "Recherche…", "found": "Trouvé", "stories": "histoires pertinentes", "no_match": "Aucun résultat trouvé. Essayez d'autres mots-clés."},
    "de": {"placeholder": "Fragen Sie nach GCP-Kundengeschichten…",  "searching": "Suche…",     "found": "Gefunden", "stories": "relevante Geschichten", "no_match": "Keine Ergebnisse. Versuchen Sie andere Suchbegriffe."},
    "pt": {"placeholder": "Pergunte sobre histórias de clientes GCP…","searching": "Buscando…", "found": "Encontrei", "stories": "histórias relevantes", "no_match": "Nenhum resultado encontrado. Tente outras palavras."},
    "ja": {"placeholder": "GCP顧客事例について質問してください…",   "searching": "検索中…",   "found": "見つかりました", "stories": "件の関連事例", "no_match": "一致する結果がありませんでした。"},
    "zh": {"placeholder": "询问GCP客户案例…",                      "searching": "搜索中…",   "found": "找到", "stories": "个相关案例", "no_match": "未找到匹配结果，请尝试其他关键词。"},
    "hi": {"placeholder": "GCP ग्राहक कहानियों के बारे में पूछें…",  "searching": "खोज रहे हैं…","found": "मिली", "stories": "प्रासंगिक कहानियाँ", "no_match": "कोई परिणाम नहीं मिला।"},
    "ar": {"placeholder": "اسأل عن قصص عملاء GCP…",               "searching": "جارٍ البحث…","found": "وجدت", "stories": "قصص ذات صلة", "no_match": "لم يتم العثور على نتائج."},
    "it": {"placeholder": "Chiedi delle storie clienti GCP…",      "searching": "Ricerca…",   "found": "Trovato", "stories": "storie rilevanti", "no_match": "Nessun risultato trovato. Prova altre parole chiave."},
}

QUICK_QUESTIONS = {
    "en": ["Which companies reduced costs by 99%?", "Show me banking AI stories", "What's the best productivity improvement?", "Which use cases use ChromaDB?", "Show healthcare examples"],
    "es": ["¿Qué empresa redujo costos en 99%?", "Historias de IA en banca", "¿Cuál es la mejor mejora de productividad?", "Casos de uso en salud"],
    "fr": ["Quelle entreprise a réduit les coûts de 99% ?", "Histoires IA dans la banque", "Meilleure amélioration de productivité ?", "Exemples de santé"],
    "de": ["Welches Unternehmen reduzierte Kosten um 99%?", "KI-Geschichten im Bankwesen", "Beste Produktivitätsverbesserung?", "Gesundheitsbeispiele"],
    "pt": ["Qual empresa reduziu custos em 99%?", "Histórias de IA no setor bancário", "Melhor melhoria de produtividade?", "Exemplos de saúde"],
    "ja": ["コストを99%削減した企業は？", "銀行AIの事例", "最高の生産性向上は？", "医療事例を見せて"],
    "zh": ["哪家公司成本降低了99%？", "银行业AI案例", "最佳生产力提升是什么？", "医疗健康案例"],
    "hi": ["किस कंपनी ने 99% लागत कम की?", "बैंकिंग AI कहानियाँ", "सर्वोत्तम उत्पादकता सुधार?", "स्वास्थ्य सेवा उदाहरण"],
    "ar": ["أي شركة خفضت التكاليف بنسبة 99%؟", "قصص الذكاء الاصطناعي في البنوك", "أفضل تحسين في الإنتاجية؟", "أمثلة الرعاية الصحية"],
    "it": ["Quale azienda ha ridotto i costi del 99%?", "Storie IA nel settore bancario", "Miglior aumento di produttività?", "Esempi di sanità"],
}

with tab_chat:
    st.markdown('<div class="section-title">💬 Multilingual Chatbot — 10 Languages</div>', unsafe_allow_html=True)
    st.markdown("Search the 25 GCP stories using natural language in any of the 10 supported languages. Powered by **BM25 + ChromaDB hybrid search**.")

    # Language selector
    lang_name = st.selectbox("🌐 Choose your language:", list(LANGUAGES.keys()), key="lang_sel")
    lang_code = LANGUAGES[lang_name]
    ui = LANG_UI[lang_code]

    # Quick question chips
    st.markdown("**Quick questions:**")
    qq_list = QUICK_QUESTIONS.get(lang_code, QUICK_QUESTIONS["en"])
    qq_cols = st.columns(len(qq_list))
    qq_chosen = ""
    for i, (col, qq) in enumerate(zip(qq_cols, qq_list)):
        with col:
            if st.button(qq, key=f"qq_{lang_code}_{i}", use_container_width=True):
                qq_chosen = qq

    # Chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Input
    user_input = st.text_input(ui["placeholder"], value=qq_chosen, key=f"chat_input_{lang_code}", placeholder=ui["placeholder"])

    col_send, col_clear = st.columns([1, 5])
    with col_send:
        send = st.button("Send ➤", type="primary", use_container_width=True)
    with col_clear:
        if st.button("🗑 Clear chat", use_container_width=False):
            st.session_state.chat_history = []

    if send and user_input.strip():
        # Run hybrid search
        results = rag_engine.hybrid_search(user_input, top_k=3)
        st.session_state.chat_history.append({"role": "user", "text": user_input, "lang": lang_code})

        if results:
            response_parts = [f"{ui['found']} **{len(results)}** {ui['stories']}:\n"]
            for r in results:
                s = r["story"]
                response_parts.append(
                    f"**#{s['id']} {s['company']}** ({s['industry']}, {s['country']})\n"
                    f"📌 _{s['use_case']}_\n"
                    f"📈 {s['roi_headline']}\n"
                    f"🛠 {', '.join(s['gcp_services'][:3])}\n"
                )
            response = "\n---\n".join(response_parts)
        else:
            response = ui["no_match"]

        st.session_state.chat_history.append({"role": "bot", "text": response, "lang": lang_code})

    # Render chat history
    st.markdown("<div style='margin-top:1rem;'></div>", unsafe_allow_html=True)
    for msg in reversed(st.session_state.chat_history[-10:]):
        if msg["role"] == "user":
            st.markdown(f"""
            <div style="display:flex;justify-content:flex-end;margin-bottom:8px;">
              <div style="background:#1a73e8;color:white;border-radius:14px 14px 2px 14px;padding:0.6rem 1rem;max-width:70%;font-size:0.88rem;">
                {msg['text']}
              </div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display:flex;justify-content:flex-start;margin-bottom:8px;">
              <div style="background:#f1f3f4;color:#202124;border-radius:14px 14px 14px 2px;padding:0.6rem 1rem;max-width:80%;font-size:0.85rem;">
                ☁️ {msg['text']}
              </div>
            </div>""", unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#aaa;font-size:0.76rem;'>"
    "Data from <a href='https://cloud.google.com/transform/25-of-my-favorite-roi-customer-stories-gen-ai' "
    "target='_blank' style='color:#1a73e8;'>GCP Blog: 25 Favorite ROI Stories</a> &nbsp;·&nbsp; "
    "<a href='https://cloud.google.com/resources/content/roi-of-ai-2025' target='_blank' "
    "style='color:#1a73e8;'>ROI of AI 2025 Report</a>"
    "</p>", unsafe_allow_html=True,
)
