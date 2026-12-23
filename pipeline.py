"""
Pipeline templates for each GCP use case type.
Each story maps to a pipeline_type, which defines steps shown in the Demo tab.
"""

# ── Use case type classification ─────────────────────────────────────────────
USE_CASE_TYPES = {
    1:  "agentic",        # AES - audit agents
    2:  "data_analytics", # General Mills - BigQuery + Vertex AI
    3:  "search",         # Wayfair - product attributes
    4:  "conversational", # LiveX AI - customer support agents
    5:  "data_analytics", # Gordon Food Service - data unification
    6:  "media_gen",      # Mercer International - video generation
    7:  "search",         # Mercado Libre - product search
    8:  "nlp_rag",        # Commerzbank - call summaries → RAG
    9:  "data_analytics", # United Wholesale Mortgage - underwriting
    10: "data_analytics", # The Home Depot - inventory insights
    11: "media_gen",      # Kraft Heinz - campaign creation
    12: "data_analytics", # Dun & Bradstreet - data quality
    13: "conversational", # DBS - call centre
    14: "code_gen",       # Nokia - coding tool
    15: "nlp_rag",        # Deutsche Bank - research reports → RAG
    16: "media_gen",      # L'Oréal - image/video generation
    17: "agentic",        # Honeywell - product lifecycle agents
    18: "nlp_rag",        # Nevada DETR - appeals AI assistant → RAG
    19: "workspace_ai",   # MEDITECH - Workspace + Gemini
    20: "recommender",    # Globo - content recommendations
    21: "security",       # Vertiv - SecOps
    22: "search",         # Fanatics - commerce search
    23: "workspace_ai",   # Globe Telecom - Workspace + Gemini
    24: "workspace_ai",   # Etsy - Gemini for all employees
    25: "workspace_ai",   # Rivian - NotebookLM + Workspace
}

# ── Pipeline step definitions ─────────────────────────────────────────────────
PIPELINES = {
    "nlp_rag": {
        "label": "NLP / RAG Pipeline",
        "color": "#1a73e8",
        "description": "Natural Language Processing with Retrieval-Augmented Generation — combines BM25 keyword search with ChromaDB vector search for hybrid retrieval, then passes context to an LLM for generation.",
        "steps": [
            {"id": "input",    "name": "User Query",          "icon": "💬", "tech": "Free text input",                        "output": "Raw query string"},
            {"id": "bm25",     "name": "BM25 Keyword Search", "icon": "🔑", "tech": "rank-bm25 (sparse retrieval)",           "output": "Top-k keyword matches + scores"},
            {"id": "embed",    "name": "Query Embedding",     "icon": "🧮", "tech": "sentence-transformers (all-MiniLM-L6)",  "output": "384-dim dense vector"},
            {"id": "chroma",   "name": "ChromaDB Semantic Search","icon":"🗄","tech": "ChromaDB cosine similarity",            "output": "Top-k semantically similar docs"},
            {"id": "hybrid",   "name": "Hybrid Fusion",       "icon": "⚡", "tech": "Reciprocal Rank Fusion (RRF)",           "output": "Merged, deduplicated candidates"},
            {"id": "rerank",   "name": "Reranker",            "icon": "🏆", "tech": "Cross-encoder scoring",                  "output": "Top-3 ranked context passages"},
            {"id": "llm",      "name": "LLM Generation",      "icon": "🤖", "tech": "Gemini / GPT (prompt + context)",        "output": "Grounded natural language response"},
            {"id": "output",   "name": "Final Answer",        "icon": "✅", "tech": "Structured response with citations",     "output": "Answer + source references"},
        ],
        "demo_queries": {
            8:  ["Summarize the key points from this investment advisory call with client X", "What investment risks were discussed in today's call?", "Generate a compliance-ready call summary"],
            15: ["Summarize the latest market outlook for European bonds", "What are the key risks in the Q3 earnings report?", "Create a 1-page research brief from these 50 documents"],
            18: ["Review appeal case #4521 and determine eligibility", "What evidence supports this unemployment claim?", "Compare this case to precedent ruling #890"],
        }
    },
    "agentic": {
        "label": "Agentic AI Pipeline",
        "color": "#34A853",
        "description": "Multi-agent orchestration where a Planner agent breaks the task into sub-tasks, dispatches Executor agents with tool access, validates results, and loops until the goal is complete.",
        "steps": [
            {"id": "task",      "name": "Task Input",          "icon": "📋", "tech": "Natural language goal specification",    "output": "Structured task definition"},
            {"id": "planner",   "name": "Planner Agent",       "icon": "🧠", "tech": "Gemini / LLM with chain-of-thought",    "output": "Sub-task DAG + agent assignments"},
            {"id": "executor1", "name": "Executor Agent A",    "icon": "⚙️", "tech": "Specialized domain agent + tools",      "output": "Sub-task result A"},
            {"id": "executor2", "name": "Executor Agent B",    "icon": "⚙️", "tech": "Specialized domain agent + tools",      "output": "Sub-task result B"},
            {"id": "tools",     "name": "Tool Calls",          "icon": "🔧", "tech": "APIs, databases, calculators, search",  "output": "Real-world data / actions"},
            {"id": "validator", "name": "Validator Agent",     "icon": "✔️", "tech": "LLM-as-judge + rule checks",           "output": "Pass / revise feedback"},
            {"id": "human",     "name": "Human-in-the-Loop",   "icon": "👤", "tech": "Review checkpoint (optional)",          "output": "Approval / correction"},
            {"id": "output",    "name": "Final Output",        "icon": "✅", "tech": "Structured report + audit trail",       "output": "Completed task + provenance"},
        ],
        "demo_queries": {
            1:  ["Run safety audit for Site 7 — transformer station", "Audit all 12 substations for compliance with IEC 61850", "Flag any anomalies in last month's audit logs"],
            17: ["Generate product lifecycle report for HVAC Series X", "Analyze performance degradation across 500 field units", "Create updated product spec for Model Z revision"],
        }
    },
    "search": {
        "label": "AI-Powered Search Pipeline",
        "color": "#FBBC04",
        "description": "Multi-stage retrieval combining embedding-based semantic search with structured ranking, personalisation signals, and business rules to surface the most relevant results.",
        "steps": [
            {"id": "query",    "name": "Search Query",         "icon": "🔍", "tech": "Text / voice / image input",            "output": "Normalized query"},
            {"id": "embed",    "name": "Query Embedding",      "icon": "🧮", "tech": "Vertex AI Embeddings API",              "output": "Dense vector representation"},
            {"id": "index",    "name": "Vector Index Lookup",  "icon": "📦", "tech": "Vertex AI Search / FAISS / Matching Engine","output": "Top-k candidate items"},
            {"id": "filter",   "name": "Business Rules Filter","icon": "📏", "tech": "Availability, price, category rules",   "output": "Filtered candidate set"},
            {"id": "rank",     "name": "Ranking Model",        "icon": "🏆", "tech": "Learning-to-rank (XGBoost / DNN)",      "output": "Scored, ordered results"},
            {"id": "personalize","name": "Personalisation",    "icon": "👤", "tech": "User history + collaborative filtering","output": "Re-ranked personalised list"},
            {"id": "output",   "name": "Search Results",       "icon": "✅", "tech": "JSON response → UI render",             "output": "Ranked results with metadata"},
        ],
        "demo_queries": {
            3:  ["Update 10,000 product attributes for furniture category", "Find all products missing dimension data", "Enrich catalog with AI-generated descriptions"],
            7:  ["Find wireless headphones under $50 with 4+ stars", "Show me similar items to product ID 8842901", "What are trending electronics this week?"],
            22: ["Find signed LeBron James jerseys size XL", "Show me rare Pokémon cards under $100", "What fan memorabilia is trending for the Super Bowl?"],
        }
    },
    "data_analytics": {
        "label": "Data Analytics & AI Insights Pipeline",
        "color": "#EA4335",
        "description": "End-to-end data pipeline from raw ingestion through BigQuery processing to ML-powered insights, enabling real-time decision-making at enterprise scale.",
        "steps": [
            {"id": "ingest",   "name": "Data Ingestion",       "icon": "📥", "tech": "Pub/Sub, Dataflow, batch connectors",  "output": "Raw data streams / files"},
            {"id": "store",    "name": "Data Lake / Warehouse", "icon": "🗄", "tech": "BigQuery + Cloud Storage",             "output": "Structured tables + object storage"},
            {"id": "transform","name": "Transform & Clean",    "icon": "⚙️", "tech": "dbt / Dataform / Spark on Dataproc",  "output": "Clean, normalised datasets"},
            {"id": "feature",  "name": "Feature Engineering",  "icon": "🧪", "tech": "Vertex AI Feature Store",              "output": "ML-ready feature vectors"},
            {"id": "model",    "name": "ML Model / LLM",       "icon": "🤖", "tech": "Vertex AI AutoML / Gemini / custom",  "output": "Predictions / embeddings / summaries"},
            {"id": "insight",  "name": "Insight Layer",        "icon": "💡", "tech": "Looker Studio / Streamlit dashboard",  "output": "Actionable business insights"},
            {"id": "action",   "name": "Automated Action",     "icon": "✅", "tech": "Workflows / Cloud Functions trigger",  "output": "Alert / API call / report"},
        ],
        "demo_queries": {
            2:  ["What was our COGS trend last quarter across all SKUs?", "Summarize inventory risk in North America", "Find anomalies in our supply chain spend"],
            5:  ["How many orders came through the app vs phone last week?", "Which distribution centre had the highest stockout rate?", "Predict demand for dairy products next month"],
            10: ["Which stores are at risk of running out of power tools?", "What's the average call centre handle time by region?", "Flag any website availability incidents in the last 24h"],
            12: ["How many data quality checks failed this week?", "Which data products have the longest publishing delay?", "Show me the response time trend for API endpoint /v2/companies"],
        }
    },
    "conversational": {
        "label": "Conversational AI Agent Pipeline",
        "color": "#9C27B0",
        "description": "Real-time dialogue pipeline where speech or text is processed through intent detection, context management, knowledge retrieval, and response generation to deliver human-like conversations.",
        "steps": [
            {"id": "input",    "name": "User Message",         "icon": "💬", "tech": "Text / Speech-to-Text (Chirp)",         "output": "Transcribed utterance"},
            {"id": "intent",   "name": "Intent Detection",     "icon": "🎯", "tech": "Dialogflow CX / LLM classifier",        "output": "Intent + entities + confidence"},
            {"id": "context",  "name": "Context Manager",      "icon": "🧠", "tech": "Session state + conversation history",  "output": "Full dialogue context window"},
            {"id": "retrieve", "name": "Knowledge Retrieval",  "icon": "🔍", "tech": "RAG over product / policy knowledge base","output": "Relevant context passages"},
            {"id": "generate", "name": "Response Generation",  "icon": "🤖", "tech": "Gemini / Claude via Vertex AI",         "output": "Draft response"},
            {"id": "safety",   "name": "Safety & Compliance",  "icon": "🛡", "tech": "Content filters + PII redaction",       "output": "Scrubbed, policy-compliant response"},
            {"id": "output",   "name": "Agent Response",       "icon": "✅", "tech": "Text / TTS (WaveNet) / rich card",      "output": "Final customer-facing reply"},
        ],
        "demo_queries": {
            4:  ["My subscription was cancelled but I was still charged", "How do I reset my password?", "I want to cancel my account — what are my options?"],
            13: ["What is my current account balance?", "I'd like to dispute a transaction from last Thursday", "Can you tell me the nearest branch with safe deposit boxes?"],
        }
    },
    "media_gen": {
        "label": "Generative Media Pipeline",
        "color": "#FF5722",
        "description": "AI-driven content creation pipeline from brief to final asset — generating images, video, and copy using foundation models, then validating brand compliance before publishing.",
        "steps": [
            {"id": "brief",    "name": "Creative Brief",       "icon": "📝", "tech": "Structured prompt + brand guidelines", "output": "Validated creative prompt"},
            {"id": "text_gen", "name": "Copy Generation",      "icon": "✍️", "tech": "Gemini text generation",               "output": "Headlines, body copy, CTAs"},
            {"id": "img_gen",  "name": "Image Generation",     "icon": "🖼", "tech": "Imagen 3 / Imagen 4",                  "output": "High-res product/lifestyle images"},
            {"id": "vid_gen",  "name": "Video Generation",     "icon": "🎬", "tech": "Veo 2 / Veo 3",                        "output": "5–30s video clips"},
            {"id": "brand",    "name": "Brand Compliance Check","icon": "✔️","tech": "Gemini vision + brand rulebook",       "output": "Approved / flagged assets"},
            {"id": "variants", "name": "Personalised Variants","icon": "🎨", "tech": "Conditional generation + A/B config",  "output": "N audience-specific creative variants"},
            {"id": "publish",  "name": "Publish & Track",      "icon": "✅", "tech": "DAM + campaign management system",     "output": "Live assets + performance tracking"},
        ],
        "demo_queries": {
            6:  ["Create a 2-minute safety training video for the North Vancouver mill", "Generate Spanish and French versions of the forklift safety module", "Update the fire evacuation video with new assembly point locations"],
            11: ["Create 10 social ad variants for Heinz ketchup targeting Gen Z", "Generate a 30s video for the new Kraft Mac & Cheese flavour", "Write 5 headline options for the Back to School campaign"],
            16: ["Generate 20 product hero images for the new L'Oréal foundation shade range", "Create a 15s Veo video for the Lancôme Idôle campaign", "Produce localised ad copy in 8 languages for the new perfume launch"],
        }
    },
    "code_gen": {
        "label": "AI Code Generation Pipeline",
        "color": "#00897B",
        "description": "Developer-augmentation pipeline where the AI understands codebase context, generates or reviews code, runs automated tests, and proposes a pull request with documentation.",
        "steps": [
            {"id": "context",  "name": "Codebase Context",     "icon": "📂", "tech": "Gemini Code Assist — repo indexing",   "output": "Repo-aware context window"},
            {"id": "prompt",   "name": "Developer Prompt",     "icon": "💬", "tech": "Natural language instruction",          "output": "Intent + relevant code context"},
            {"id": "generate", "name": "Code Generation",      "icon": "⌨️", "tech": "Gemini Code Assist / Claude",          "output": "Syntactically valid code diff"},
            {"id": "test",     "name": "Automated Testing",    "icon": "🧪", "tech": "Unit test generation + test runner",   "output": "Test results + coverage delta"},
            {"id": "review",   "name": "AI Code Review",       "icon": "🔍", "tech": "Static analysis + LLM reviewer",       "output": "Security / quality findings"},
            {"id": "docs",     "name": "Doc Generation",       "icon": "📚", "tech": "Docstring + changelog generation",     "output": "Updated documentation"},
            {"id": "pr",       "name": "Pull Request",         "icon": "✅", "tech": "Git + CI/CD integration",              "output": "PR with diff, tests, and docs"},
        ],
        "demo_queries": {
            14: ["Write a REST API endpoint for 5G network status polling", "Refactor this legacy C++ module to modern C++17", "Generate unit tests for the network slicing controller"],
        }
    },
    "workspace_ai": {
        "label": "Workspace AI Productivity Pipeline",
        "color": "#0288D1",
        "description": "In-the-flow productivity pipeline where Gemini augments everyday tasks — summarising long documents, drafting replies, finding information across emails and files — without leaving the workspace.",
        "steps": [
            {"id": "trigger",  "name": "User Trigger",         "icon": "▶️", "tech": "Gemini side panel / shortcut",         "output": "Task request"},
            {"id": "context",  "name": "Document Context",     "icon": "📄", "tech": "Drive / Gmail / Docs / Sheets content","output": "Relevant document chunks"},
            {"id": "retrieve", "name": "Enterprise Search",    "icon": "🔍", "tech": "Workspace semantic search + RAG",      "output": "Related files / emails / data"},
            {"id": "process",  "name": "AI Processing",        "icon": "🤖", "tech": "Gemini 1.5 Pro / Flash",               "output": "Summary / draft / analysis"},
            {"id": "refine",   "name": "User Refinement",      "icon": "✏️", "tech": "Suggested edits + accept/reject UI",   "output": "Approved content"},
            {"id": "output",   "name": "Final Deliverable",    "icon": "✅", "tech": "Doc / email / sheet update",           "output": "Ready-to-send or publish content"},
        ],
        "demo_queries": {
            19: ["Summarise today's patient handover notes into a structured SOAP format", "Draft a response to this insurance pre-authorisation request", "Create a meeting agenda from the last 5 emails in this thread"],
            23: ["Summarise Q3 network performance report (120 pages)", "Find all emails mentioning the BTS upgrade project last month", "Draft a team update based on this week's incident tickets"],
            24: ["Analyse customer sentiment from these 500 support tickets", "Summarise trends from the last 30 days of Etsy seller feedback", "What are the top 3 buyer complaints this month?"],
            25: ["Summarise our EV battery tech spec doc for the marketing team", "Create a creative brief from these 3 engineering documents", "What questions about NotebookLM came up most in last week's onboarding?"],
        }
    },
    "recommender": {
        "label": "AI Recommendation Engine Pipeline",
        "color": "#AD1457",
        "description": "Real-time personalisation pipeline combining collaborative filtering, content-based signals, and LLM re-ranking to serve hyper-personalised content recommendations at scale.",
        "steps": [
            {"id": "signal",   "name": "User Signals",         "icon": "📡", "tech": "Clickstream + watch time + search history","output": "Behavioural feature vector"},
            {"id": "collab",   "name": "Collaborative Filter", "icon": "👥", "tech": "Matrix factorisation (ALS / WALS)",     "output": "User-item affinity scores"},
            {"id": "content",  "name": "Content-Based Filter", "icon": "🎞", "tech": "Item embeddings (Vertex AI)",           "output": "Content similarity scores"},
            {"id": "merge",    "name": "Score Fusion",         "icon": "⚡", "tech": "Weighted ensemble",                     "output": "Combined candidate scores"},
            {"id": "llm_rank", "name": "LLM Re-ranker",        "icon": "🤖", "tech": "Gemini context-aware re-ranking",       "output": "Final personalised ranking"},
            {"id": "serve",    "name": "Real-Time Serving",    "icon": "⚡", "tech": "Vertex AI Matching Engine (<10ms)",     "output": "Top-N recommendations"},
            {"id": "output",   "name": "User Experience",      "icon": "✅", "tech": "Streaming UI / push notification",      "output": "Personalised content rail"},
        ],
        "demo_queries": {
            20: ["What should a user who just watched 3 football documentaries watch next?", "Recommend content for a new user in Brazil with no history", "Re-rank the homepage for a user who prefers Brazilian soap operas"],
        }
    },
    "security": {
        "label": "AI Security Operations Pipeline",
        "color": "#37474F",
        "description": "Autonomous threat detection and response pipeline that ingests log data at scale, uses AI to surface anomalies, generates detection rules, and auto-remediates tier-1 threats.",
        "steps": [
            {"id": "ingest",   "name": "Log Ingestion",        "icon": "📥", "tech": "Chronicle / SIEM connectors (22× scale)","output": "Normalised log stream"},
            {"id": "detect",   "name": "Anomaly Detection",    "icon": "🔍", "tech": "ML-based behavioural analytics",        "output": "Suspicious event candidates"},
            {"id": "triage",   "name": "AI Triage",            "icon": "🤖", "tech": "Gemini in SecOps — event correlation",  "output": "Prioritised alert with context"},
            {"id": "rules",    "name": "Auto Rule Generation", "icon": "📏", "tech": "LLM writes YARA-L / Sigma rules",       "output": "New detection rules (reviewed)"},
            {"id": "respond",  "name": "Auto Remediation",     "icon": "⚡", "tech": "SOAR playbook + AI decision",           "output": "Isolated workload / blocked IP"},
            {"id": "report",   "name": "Incident Report",      "icon": "📋", "tech": "Gemini-generated executive summary",    "output": "Human-readable incident report"},
            {"id": "close",    "name": "Case Closure",         "icon": "✅", "tech": "SOC dashboard + audit trail",           "output": "Closed case + lessons-learned doc"},
        ],
        "demo_queries": {
            21: ["Investigate suspicious lateral movement detected in VRTV-PROD-07", "Summarise all critical alerts from the last 24 hours", "Generate a detection rule for this new ransomware pattern"],
        }
    },
}

def get_pipeline(story_id: int) -> dict:
    pipeline_type = USE_CASE_TYPES.get(story_id, "data_analytics")
    pipeline = PIPELINES[pipeline_type].copy()
    pipeline["type"] = pipeline_type
    # Get demo queries specific to this story, or fall back to generic
    all_queries = pipeline.get("demo_queries", {})
    pipeline["example_queries"] = all_queries.get(story_id, list(all_queries.values())[0] if all_queries else ["Run demo query"])
    return pipeline
