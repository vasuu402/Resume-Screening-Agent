"""
Resume Screening Agent — Redesigned UI
ROOMAN AI Challenge | Creative Edition
"""

import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import re
import math
import logging
from io import BytesIO
from typing import List, Dict, Optional
from datetime import datetime

from src.resume_parser import ResumeParser
from src.jd_analyzer import JDAnalyzer
from src.skill_extractor import SkillExtractor
from src.matcher import ResumeJDMatcher
from src.scorer import ResumeScorer
from src.ranking import CandidateRanker
from src.llm_helper import LLMHelper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TalentLens — AI Resume Screener",
    page_icon="🔭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
def inject_css():
    st.markdown("""
    <style>
    /* ── Base & fonts ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* ── App background ── */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        min-height: 100vh;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: rgba(15,12,41,0.95) !important;
        border-right: 1px solid rgba(138,43,226,0.3);
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    /* ── Main text ── */
    h1,h2,h3,h4,h5,h6,p,li,label,span,div { color: #e2e8f0; }

    /* ── Hero banner ── */
    .hero-banner {
        background: linear-gradient(90deg,#7c3aed,#2563eb,#06b6d4);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 1.5rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(124,58,237,0.35);
    }
    .hero-banner h1 { font-size: 2.6rem; font-weight: 700; color: #fff !important; margin: 0; }
    .hero-banner p  { color: rgba(255,255,255,0.8) !important; font-size: 1.05rem; margin-top: .4rem; }

    /* ── Cards ── */
    .card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 14px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(12px);
        transition: box-shadow .2s;
    }
    .card:hover { box-shadow: 0 4px 24px rgba(124,58,237,0.25); }

    /* ── Score ring ── */
    .score-ring-wrap { text-align: center; padding: .5rem 0; }
    .score-ring-label { font-size: .8rem; color: #94a3b8 !important; margin-top: .2rem; }

    /* ── Rank badge ── */
    .rank-badge {
        display: inline-block; width: 32px; height: 32px; border-radius: 50%;
        line-height: 32px; text-align: center; font-weight: 700; font-size: .9rem;
        background: linear-gradient(135deg,#7c3aed,#2563eb); color: #fff !important;
    }

    /* ── Tag pills ── */
    .skill-pill {
        display: inline-block; background: rgba(124,58,237,0.25);
        border: 1px solid rgba(124,58,237,0.5); border-radius: 20px;
        padding: 2px 10px; font-size: .78rem; margin: 2px 3px;
        color: #c4b5fd !important;
    }
    .skill-pill-missing {
        background: rgba(239,68,68,0.18); border-color: rgba(239,68,68,0.45);
        color: #fca5a5 !important;
    }
    .skill-pill-match {
        background: rgba(16,185,129,0.18); border-color: rgba(16,185,129,0.45);
        color: #6ee7b7 !important;
    }

    /* ── Recommendation badge ── */
    .rec-strong  { background:#065f46; color:#6ee7b7!important; border-radius:8px; padding:3px 10px; font-size:.82rem; font-weight:600; }
    .rec-good    { background:#1e3a5f; color:#93c5fd!important; border-radius:8px; padding:3px 10px; font-size:.82rem; font-weight:600; }
    .rec-moderate{ background:#451a03; color:#fcd34d!important; border-radius:8px; padding:3px 10px; font-size:.82rem; font-weight:600; }
    .rec-low     { background:#450a0a; color:#fca5a5!important; border-radius:8px; padding:3px 10px; font-size:.82rem; font-weight:600; }

    /* ── Metric override ── */
    [data-testid="stMetricValue"] { color: #a78bfa !important; font-size: 2rem !important; }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; }
    [data-testid="stMetricDelta"] { color: #34d399 !important; }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(90deg,#7c3aed,#2563eb) !important;
        color: #fff !important; border: none !important;
        border-radius: 10px !important; font-weight: 600 !important;
        transition: opacity .2s !important;
    }
    .stButton > button:hover { opacity: .88 !important; }

    /* ── Inputs / textareas ── */
    .stTextArea textarea, .stTextInput input {
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important; color: #e2e8f0 !important;
    }

    /* ── File uploader ── */
    [data-testid="stFileUploader"] {
        border: 2px dashed rgba(124,58,237,0.45) !important;
        border-radius: 12px !important; background: rgba(124,58,237,0.06) !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] { background: rgba(255,255,255,0.04); border-radius: 12px; }
    .stTabs [data-baseweb="tab"] { color: #94a3b8 !important; }
    .stTabs [aria-selected="true"] { color: #a78bfa !important; border-bottom: 2px solid #7c3aed !important; }

    /* ── Divider ── */
    hr { border-color: rgba(255,255,255,0.1) !important; }

    /* ── Slider ── */
    .stSlider [data-baseweb="slider"] { background: rgba(124,58,237,0.3) !important; }

    /* ── Dataframe ── */
    [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

    /* ── Expander ── */
    .streamlit-expanderHeader { background: rgba(255,255,255,0.04) !important; border-radius: 10px !important; }

    /* ── Step header ── */
    .step-header {
        display: flex; align-items: center; gap: .7rem;
        background: rgba(124,58,237,0.12); border-left: 4px solid #7c3aed;
        border-radius: 0 10px 10px 0; padding: .7rem 1rem; margin-bottom: .8rem;
    }
    .step-num {
        background: #7c3aed; color: #fff !important; border-radius: 50%;
        width: 28px; height: 28px; line-height: 28px; text-align: center;
        font-weight: 700; font-size: .9rem; flex-shrink: 0;
    }
    .step-title { font-weight: 600; font-size: 1.05rem; color: #e2e8f0 !important; }

    /* ── Progress bar ── */
    .progress-bar-outer {
        background: rgba(255,255,255,0.08); border-radius: 999px; height: 10px; overflow: hidden;
    }
    .progress-bar-inner {
        height: 100%; border-radius: 999px;
        background: linear-gradient(90deg,#7c3aed,#06b6d4);
        transition: width .6s ease;
    }

    /* ── Shortlist status dot ── */
    .dot-shortlisted { color: #34d399 !important; }
    .dot-rejected    { color: #f87171 !important; }
    .dot-pending     { color: #fbbf24 !important; }

    /* ── Scrollable skill list ── */
    .skill-scroll { max-height: 160px; overflow-y: auto; padding-right: 4px; }
    </style>
    """, unsafe_allow_html=True)


# ── SVG score ring ─────────────────────────────────────────────────────────────
def score_ring_svg(score: float, size: int = 110) -> str:
    """Return an inline SVG circular progress ring for a 0-100 score."""
    score = max(0.0, min(100.0, float(score)))
    r = (size - 16) / 2
    cx = cy = size / 2
    circ = 2 * math.pi * r
    dash_val = (score / 100) * circ
    if score >= 80:
        color = "#34d399"
    elif score >= 65:
        color = "#60a5fa"
    elif score >= 50:
        color = "#fbbf24"
    else:
        color = "#f87171"
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">
      <circle cx="{cx}" cy="{cy}" r="{r}" fill="none"
              stroke="rgba(255,255,255,0.08)" stroke-width="8"/>
      <circle cx="{cx}" cy="{cy}" r="{r}" fill="none"
              stroke="{color}" stroke-width="8"
              stroke-dasharray="{dash_val:.2f} {circ:.2f}"
              stroke-linecap="round"
              transform="rotate(-90 {cx} {cy})"/>
      <text x="{cx}" y="{cy+1}" dominant-baseline="middle" text-anchor="middle"
            fill="{color}" font-size="18" font-weight="700" font-family="Inter,sans-serif">
        {score:.0f}
      </text>
    </svg>"""


def rec_badge(rec: str) -> str:
    cls = {
        "Strong Match": "rec-strong",
        "Good Match":   "rec-good",
        "Moderate Match": "rec-moderate",
        "Low Match":    "rec-low",
    }.get(rec, "rec-low")
    return f'<span class="{cls}">{rec}</span>'


def bar_html(pct: float, label: str = "") -> str:
    pct = max(0, min(100, pct))
    if pct >= 70:   col = "#34d399"
    elif pct >= 45: col = "#60a5fa"
    else:           col = "#f87171"
    return (f'<div style="margin-bottom:.35rem">'
            f'<div style="display:flex;justify-content:space-between;'
            f'font-size:.78rem;color:#94a3b8;margin-bottom:3px">'
            f'<span>{label}</span><span>{pct:.0f}%</span></div>'
            f'<div class="progress-bar-outer">'
            f'<div class="progress-bar-inner" style="width:{pct}%;background:{col}"></div>'
            f'</div></div>')


def pills_html(skills: List[str], kind: str = "") -> str:
    cls = {"missing": "skill-pill skill-pill-missing",
           "match":   "skill-pill skill-pill-match"}.get(kind, "skill-pill")
    return "".join(f'<span class="{cls}">{s}</span>' for s in skills)


def radar_chart(candidate: Dict, jd_analysis: Dict):
    """Render a radar/spider chart using plotly."""
    try:
        import plotly.graph_objects as go
        mr = candidate.get("match_result", {})
        categories = ["Skills", "NLP Sim.", "Experience", "Education", "Overall"]
        vals = [
            mr.get("skill_match", {}).get("match_percentage", 0),
            mr.get("nlp_similarity", 0),
            mr.get("experience_match", {}).get("score", 0),
            mr.get("education_match", {}).get("score", 0),
            mr.get("overall_score", 0),
        ]
        vals_closed = vals + [vals[0]]
        cats_closed = categories + [categories[0]]
        fig = go.Figure(go.Scatterpolar(
            r=vals_closed, theta=cats_closed, fill="toself",
            line_color="#7c3aed", fillcolor="rgba(124,58,237,0.18)",
            name=candidate.get("resume_data", {}).get("name", "Candidate")
        ))
        fig.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, range=[0, 100],
                                color="#64748b", gridcolor="rgba(255,255,255,0.08)"),
                angularaxis=dict(color="#94a3b8", gridcolor="rgba(255,255,255,0.08)")
            ),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=40, r=40, t=30, b=30), height=300,
        )
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        st.info("Install plotly for radar charts: pip install plotly")


def comparison_bar_chart(ranked: List[Dict]):
    """Horizontal bar chart comparing all candidate scores."""
    try:
        import plotly.graph_objects as go
        names  = [c.get("resume_data", {}).get("name", f"#{c.get('rank',0)}") for c in ranked]
        scores = [c.get("match_result", {}).get("overall_score", 0) for c in ranked]
        colors = ["#34d399" if s >= 80 else "#60a5fa" if s >= 65 else "#fbbf24" if s >= 50 else "#f87171"
                  for s in scores]
        fig = go.Figure(go.Bar(
            x=scores, y=names, orientation="h",
            marker_color=colors, text=[f"{s:.1f}" for s in scores],
            textposition="outside", textfont_color="#e2e8f0",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(range=[0, 110], color="#64748b",
                       gridcolor="rgba(255,255,255,0.06)", title="Score"),
            yaxis=dict(color="#94a3b8", autorange="reversed"),
            margin=dict(l=10, r=60, t=20, b=20), height=max(220, len(ranked)*38),
        )
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        st.info("Install plotly for charts: pip install plotly")


def score_distribution_chart(ranked: List[Dict]):
    """Donut chart showing distribution of recommendation tiers."""
    try:
        import plotly.graph_objects as go
        tiers = {"Strong Match": 0, "Good Match": 0, "Moderate Match": 0, "Low Match": 0}
        for c in ranked:
            r = c.get("match_result", {}).get("recommendation", "Low Match")
            tiers[r] = tiers.get(r, 0) + 1
        labels  = list(tiers.keys())
        values  = list(tiers.values())
        colors  = ["#34d399", "#60a5fa", "#fbbf24", "#f87171"]
        fig = go.Figure(go.Pie(
            labels=labels, values=values, hole=.55,
            marker_colors=colors, textinfo="label+percent",
            textfont_color="#e2e8f0",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10), height=240,
        )
        st.plotly_chart(fig, use_container_width=True)
    except ImportError:
        pass


# ── Session-state helpers ──────────────────────────────────────────────────────
def _init_session():
    defaults = {
        "results":       None,
        "jd_analysis":   None,
        "shortlist":     {},    # candidate_name -> "shortlisted"|"rejected"|"pending"
        "notes":         {},    # candidate_name -> str
        "salary_budget": 100000,
        "active_tab":    0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── Text extraction helper ─────────────────────────────────────────────────────
def _extract_text(uploaded_file, parser: ResumeParser) -> str:
    try:
        temp_path = f"_tmp_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        text = parser.extract_text(temp_path)
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return text
    except Exception as e:
        st.error(f"Could not read {uploaded_file.name}: {e}")
        return ""


# ── Salary estimator (rule-based) ─────────────────────────────────────────────
def estimate_salary(score: float, years_exp: int, budget: int) -> str:
    """Rough salary estimate based on score, experience, and hiring budget."""
    exp_factor = min(1.0, 0.5 + years_exp * 0.05)
    score_factor = score / 100
    estimate = budget * exp_factor * score_factor
    lo = int(estimate * 0.88 / 1000) * 1000
    hi = int(estimate * 1.12 / 1000) * 1000
    return f"${lo:,} – ${hi:,}"


# ── Interview question generator ──────────────────────────────────────────────
def generate_interview_questions(candidate: Dict, jd_analysis: Dict) -> List[str]:
    mr  = candidate.get("match_result", {})
    rd  = candidate.get("resume_data", {})
    missing = mr.get("skill_match", {}).get("missing_skills", [])[:3]
    matched = mr.get("skill_match", {}).get("matched_skills", [])[:3]
    exp_yrs = rd.get("years_experience", 0)
    req_yrs = jd_analysis.get("min_experience_years", 0)

    questions = [
        f"Walk me through a project where you used {matched[0]}." if matched else
        "Describe your most impactful project and the tech stack you used.",
        f"How would you approach learning {missing[0]} quickly if it's a day-one requirement?" if missing else
        "Which area of your skill set do you most want to develop next?",
        "Tell me about a time you had to deliver under a tight deadline.",
        f"You have {exp_yrs} years of experience — describe the most complex system you've designed.",
        "How do you stay current with industry trends and emerging technologies?",
    ]
    if exp_yrs < req_yrs:
        questions.append(
            f"The role requires {req_yrs} years but you have {exp_yrs}. "
            "What experiences compensate for this gap?"
        )
    return questions[:5]


# ── Skill gap analysis text ────────────────────────────────────────────────────
def skill_gap_summary(candidate: Dict, jd_analysis: Dict) -> str:
    mr      = candidate.get("match_result", {})
    missing = mr.get("skill_match", {}).get("missing_skills", [])
    matched = mr.get("skill_match", {}).get("matched_skills", [])
    pct     = mr.get("skill_match", {}).get("match_percentage", 0)
    if not missing:
        return "✅ Candidate covers all detected required skills."
    top_miss = ", ".join(missing[:5])
    if pct >= 70:
        return f"Strong coverage. Key gaps: **{top_miss}**. These are learnable on-the-job."
    elif pct >= 45:
        return f"Partial coverage ({pct:.0f}%). Gaps in: **{top_miss}**. Consider a structured ramp-up plan."
    else:
        return f"Significant gaps ({100-pct:.0f}% uncovered). Missing: **{top_miss}**. May need focused upskilling."


# ── Sidebar ────────────────────────────────────────────────────────────────────
def render_sidebar(scorer: ResumeScorer, llm: LLMHelper) -> Dict:
    st.sidebar.markdown("""
    <div style="text-align:center;padding:.5rem 0 1rem">
      <span style="font-size:2rem">🔭</span>
      <div style="font-weight:700;font-size:1.1rem;color:#a78bfa">TalentLens</div>
      <div style="font-size:.75rem;color:#64748b">AI Resume Screener</div>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("---")
    st.sidebar.subheader("⚖️ Scoring Weights")

    w_skills  = st.sidebar.slider("🛠 Skills",       0.0, 1.0, 0.50, 0.05)
    w_nlp     = st.sidebar.slider("🧠 NLP Similarity",0.0, 1.0, 0.25, 0.05)
    w_exp     = st.sidebar.slider("📅 Experience",    0.0, 1.0, 0.15, 0.05)
    w_edu     = st.sidebar.slider("🎓 Education",     0.0, 1.0, 0.10, 0.05)
    total     = w_skills + w_nlp + w_exp + w_edu

    if abs(total - 1.0) > 0.01:
        st.sidebar.error(f"⚠️ Weights must sum to 1.0 (now {total:.2f})")
        weights = None
    else:
        weights = {"skills": w_skills, "nlp_similarity": w_nlp,
                   "experience": w_exp, "education": w_edu}
        scorer.set_weights(weights)
        st.sidebar.success("✅ Weights valid")

    st.sidebar.markdown("---")
    st.sidebar.subheader("💼 Hiring Budget")
    st.session_state["salary_budget"] = st.sidebar.number_input(
        "Annual salary budget ($)", min_value=30000, max_value=500000,
        value=st.session_state["salary_budget"], step=5000,
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("🤖 AI Status")
    if llm.is_available():
        st.sidebar.success("✅ LLM active")
    else:
        st.sidebar.info("ℹ️ LLM offline — rule-based mode")
        st.sidebar.caption("Add OPENAI_API_KEY to .env for AI summaries")

    st.sidebar.markdown("---")
    st.sidebar.subheader("📐 Scoring Formula")
    if weights:
        st.sidebar.code(scorer._get_scoring_formula(), language="text")

    return weights


# ── Hero ───────────────────────────────────────────────────────────────────────
def render_hero():
    st.markdown("""
    <div class="hero-banner">
      <h1>🔭 TalentLens</h1>
      <p>AI-powered resume screening · Transparent scoring · Actionable insights</p>
    </div>
    """, unsafe_allow_html=True)


# ── Step header helper ────────────────────────────────────────────────────────
def step(n: int, title: str):
    st.markdown(f"""
    <div class="step-header">
      <div class="step-num">{n}</div>
      <div class="step-title">{title}</div>
    </div>""", unsafe_allow_html=True)


# ── Input panel ───────────────────────────────────────────────────────────────
def render_input_panel(parser: ResumeParser) -> tuple:
    """Returns (jd_text, uploaded_resumes)."""
    step(1, "Job Description")
    method = st.radio("Input method:", ["Paste text", "Upload file"], horizontal=True,
                      label_visibility="collapsed")
    jd_text = ""
    if method == "Paste text":
        jd_text = st.text_area("Paste job description here…",
                               height=200, label_visibility="collapsed",
                               placeholder="Paste the full job description…")
    else:
        jd_file = st.file_uploader("Upload JD (TXT / PDF / DOCX)",
                                   type=["txt", "pdf", "docx"], key="jd_upload")
        if jd_file:
            jd_text = _extract_text(jd_file, parser)
            if jd_text:
                st.success(f"✅ Loaded — {len(jd_text):,} characters")
                with st.expander("Preview"):
                    st.text(jd_text[:800] + ("…" if len(jd_text) > 800 else ""))

    st.markdown("<br>", unsafe_allow_html=True)
    step(2, "Upload Resumes")
    resumes = st.file_uploader(
        "Drop resume files here (PDF / DOCX / TXT)",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if resumes:
        cols = st.columns(min(len(resumes), 4))
        for i, r in enumerate(resumes):
            with cols[i % 4]:
                st.markdown(f"""
                <div class="card" style="padding:.7rem;text-align:center">
                  <div style="font-size:1.5rem">📄</div>
                  <div style="font-size:.78rem;color:#94a3b8;word-break:break-all">{r.name}</div>
                  <div style="font-size:.7rem;color:#64748b">{r.size/1024:.1f} KB</div>
                </div>""", unsafe_allow_html=True)

    return jd_text, resumes


# ── Processing pipeline ───────────────────────────────────────────────────────
def run_screening(jd_text: str, resumes: List,
                  parser: ResumeParser, jd_analyzer: JDAnalyzer,
                  extractor: SkillExtractor, matcher: ResumeJDMatcher,
                  scorer: ResumeScorer, ranker: CandidateRanker,
                  weights: Optional[Dict]) -> tuple:

    prog = st.progress(0, text="Analysing job description…")
    jd_analysis = jd_analyzer.analyze_job_description(jd_text)
    prog.progress(10, text=f"Found {len(jd_analysis.get('all_skills', []))} skills in JD")

    candidates = []
    total = len(resumes)
    for idx, ufile in enumerate(resumes):
        pct = 10 + int(80 * idx / total)
        prog.progress(pct, text=f"Processing {ufile.name} ({idx+1}/{total})…")
        try:
            temp_path = f"_tmp_{ufile.name}"
            with open(temp_path, "wb") as f:
                f.write(ufile.getbuffer())
            rd = parser.parse_resume(temp_path)
            rd["skills"] = extractor.extract_skills(rd.get("text", ""))
            if os.path.exists(temp_path):
                os.remove(temp_path)

            kw = {"weights": weights} if weights else {}
            match_result = matcher.calculate_overall_match(rd, jd_analysis, **kw)
            detailed     = scorer.calculate_final_score(match_result)
            candidates.append({"resume_data": rd, "match_result": match_result,
                                "detailed_scores": detailed})
        except Exception as e:
            st.warning(f"Skipped {ufile.name}: {e}")

    prog.progress(95, text="Ranking candidates…")
    ranked = ranker.rank_candidates(candidates)
    prog.progress(100, text="Done!")
    prog.empty()
    return ranked, jd_analysis


# ── Results: summary metrics row ──────────────────────────────────────────────
def render_summary_metrics(ranked: List[Dict], jd_analysis: Dict):
    scores = [c.get("match_result", {}).get("overall_score", 0) for c in ranked]
    strong = sum(1 for s in scores if s >= 80)
    good   = sum(1 for s in scores if 65 <= s < 80)
    avg    = sum(scores) / len(scores) if scores else 0
    top    = max(scores) if scores else 0
    req_sk = len(jd_analysis.get("all_skills", []))

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("👥 Candidates",   len(ranked))
    c2.metric("🟢 Strong Match", strong)
    c3.metric("🔵 Good Match",   good)
    c4.metric("📊 Avg Score",    f"{avg:.1f}")
    c5.metric("🏆 Top Score",    f"{top:.1f}")

    st.markdown("<br>", unsafe_allow_html=True)


# ── Results: leaderboard card grid ────────────────────────────────────────────
def render_leaderboard(ranked: List[Dict]):
    st.markdown("### 🏅 Candidate Leaderboard")
    cols_per_row = 3
    for row_start in range(0, len(ranked), cols_per_row):
        cols = st.columns(cols_per_row)
        for col_idx, candidate in enumerate(ranked[row_start:row_start + cols_per_row]):
            with cols[col_idx]:
                rd   = candidate.get("resume_data", {})
                mr   = candidate.get("match_result", {})
                name = rd.get("name", "Unknown")
                rank = candidate.get("rank", 0)
                score= mr.get("overall_score", 0)
                rec  = mr.get("recommendation", "Low Match")
                exp  = rd.get("years_experience", 0)
                n_sk = len(mr.get("skill_match", {}).get("matched_skills", []))
                status = st.session_state["shortlist"].get(name, "pending")
                dot = {"shortlisted":"🟢","rejected":"🔴","pending":"🟡"}[status]

                svg = score_ring_svg(score, 90)
                st.markdown(f"""
                <div class="card">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.5rem">
                    <span class="rank-badge">#{rank}</span>
                    <span style="font-size:.78rem;color:#94a3b8">{dot} {status.title()}</span>
                  </div>
                  <div style="font-weight:600;font-size:1rem;margin-bottom:.2rem">{name}</div>
                  <div style="font-size:.78rem;color:#64748b;margin-bottom:.6rem">
                    📅 {exp} yrs exp &nbsp;|&nbsp; 🛠 {n_sk} skills matched
                  </div>
                  <div style="display:flex;align-items:center;gap:.8rem">
                    <div class="score-ring-wrap">{svg}</div>
                    <div style="flex:1">
                      {bar_html(mr.get('skill_match',{}).get('match_percentage',0),'Skills')}
                      {bar_html(mr.get('nlp_similarity',0),'NLP Sim.')}
                      {bar_html(mr.get('experience_match',{}).get('score',0),'Experience')}
                    </div>
                  </div>
                  <div style="margin-top:.6rem">{rec_badge(rec)}</div>
                </div>""", unsafe_allow_html=True)


# ── Results: full analytics tab ───────────────────────────────────────────────
def render_analytics_tab(ranked: List[Dict], jd_analysis: Dict):
    st.markdown("### 📈 Score Analytics")
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("**Candidate Score Comparison**")
        comparison_bar_chart(ranked)
    with col_right:
        st.markdown("**Match Tier Distribution**")
        score_distribution_chart(ranked)

    st.markdown("---")
    st.markdown("### 📋 Full Results Table")
    ranker = CandidateRanker()
    df = ranker.format_for_display(ranked)
    # Add shortlist column
    df["Status"] = [
        st.session_state["shortlist"].get(
            c.get("resume_data", {}).get("name", ""), "pending"
        ).title() for c in ranked
    ]
    st.dataframe(df, use_container_width=True, hide_index=True)


# ── Results: deep-dive on one candidate ───────────────────────────────────────
def render_candidate_deepdive(ranked: List[Dict], jd_analysis: Dict, llm: LLMHelper):
    st.markdown("### 🔬 Deep Dive — Individual Candidate")
    names = [f"#{c.get('rank',0)}  {c.get('resume_data',{}).get('name','?')}"
             for c in ranked]
    idx = st.selectbox("Select a candidate:", range(len(names)),
                       format_func=lambda i: names[i])
    c   = ranked[idx]
    rd  = c.get("resume_data", {})
    mr  = c.get("match_result", {})
    name= rd.get("name", "Unknown")

    # Profile row
    t_profile, t_skills, t_radar, t_interview, t_salary = st.tabs(
        ["👤 Profile", "🛠 Skills Gap", "📡 Radar", "💬 Interview Q's", "💰 Salary Est."])

    # ── Profile ──
    with t_profile:
        col_info, col_score = st.columns([2, 1])
        with col_info:
            st.markdown(f"""
            <div class="card">
              <div style="font-size:1.3rem;font-weight:700;margin-bottom:.5rem">{name}</div>
              <div style="color:#94a3b8;font-size:.88rem;line-height:1.9">
                📧 {rd.get('email','N/A')}<br>
                📞 {rd.get('phone','N/A')}<br>
                📅 {rd.get('years_experience',0)} years experience<br>
                📁 {rd.get('filename','N/A')}
              </div>
              <div style="margin-top:.8rem">
                {rec_badge(mr.get('recommendation','Low Match'))}
              </div>
            </div>""", unsafe_allow_html=True)

            # Score breakdown bars
            st.markdown("**Score Breakdown**")
            st.markdown(bar_html(mr.get("skill_match",{}).get("match_percentage",0), "Skills (50%)"),        unsafe_allow_html=True)
            st.markdown(bar_html(mr.get("nlp_similarity",0),                          "NLP Similarity (25%)"), unsafe_allow_html=True)
            st.markdown(bar_html(mr.get("experience_match",{}).get("score",0),        "Experience (15%)"),   unsafe_allow_html=True)
            st.markdown(bar_html(mr.get("education_match",{}).get("score",0),         "Education (10%)"),    unsafe_allow_html=True)

        with col_score:
            svg = score_ring_svg(mr.get("overall_score",0), 140)
            st.markdown(f"""
            <div class="score-ring-wrap">{svg}
              <div class="score-ring-label">Overall Score</div>
            </div>""", unsafe_allow_html=True)

        # AI summary
        st.markdown("**AI Summary**")
        with st.spinner("Generating summary…"):
            summary = llm.generate_candidate_summary(rd, mr)
        st.info(summary)

        # Strengths / gaps
        col_s, col_g = st.columns(2)
        with col_s:
            st.markdown("**💪 Strengths**")
            ranker = CandidateRanker()
            for s in ranker._identify_strengths(rd, mr):
                st.markdown(f"✅ {s}")
        with col_g:
            st.markdown("**⚠️ Gaps**")
            for g in ranker._identify_gaps(rd, mr, jd_analysis):
                st.markdown(f"🔴 {g}")

        # Recruiter notes
        st.markdown("**📝 Recruiter Notes**")
        note = st.text_area("Add notes for this candidate:",
                            value=st.session_state["notes"].get(name, ""),
                            key=f"note_{name}", height=80,
                            label_visibility="collapsed")
        st.session_state["notes"][name] = note

        # Shortlist actions
        col_sl, col_rj, col_pend = st.columns(3)
        with col_sl:
            if st.button("✅ Shortlist", key=f"sl_{name}"):
                st.session_state["shortlist"][name] = "shortlisted"
                st.success("Shortlisted!")
        with col_rj:
            if st.button("❌ Reject", key=f"rj_{name}"):
                st.session_state["shortlist"][name] = "rejected"
                st.warning("Marked as rejected.")
        with col_pend:
            if st.button("🕐 Keep Pending", key=f"pend_{name}"):
                st.session_state["shortlist"][name] = "pending"
                st.info("Marked as pending.")

    # ── Skills gap ──
    with t_skills:
        matched  = mr.get("skill_match",{}).get("matched_skills",[])
        missing  = mr.get("skill_match",{}).get("missing_skills",[])
        pct      = mr.get("skill_match",{}).get("match_percentage",0)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"**✅ Matched ({len(matched)})**")
            st.markdown(f'<div class="skill-scroll">{pills_html(matched,"match")}</div>',
                        unsafe_allow_html=True)
        with c2:
            st.markdown(f"**❌ Missing ({len(missing)})**")
            st.markdown(f'<div class="skill-scroll">{pills_html(missing,"missing")}</div>',
                        unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Gap Analysis**")
        st.markdown(skill_gap_summary(c, jd_analysis))

        # All candidate skills
        with st.expander("All extracted resume skills"):
            all_sk = rd.get("skills", [])
            st.markdown(pills_html(all_sk), unsafe_allow_html=True)

    # ── Radar ──
    with t_radar:
        radar_chart(c, jd_analysis)

    # ── Interview questions ──
    with t_interview:
        st.markdown("**Suggested Interview Questions**")
        qs = generate_interview_questions(c, jd_analysis)
        for i, q in enumerate(qs, 1):
            st.markdown(f"""
            <div class="card" style="padding:.8rem 1rem">
              <span style="color:#7c3aed;font-weight:700">Q{i}.</span>
              <span style="margin-left:.4rem">{q}</span>
            </div>""", unsafe_allow_html=True)

    # ── Salary estimator ──
    with t_salary:
        budget  = st.session_state["salary_budget"]
        est     = estimate_salary(mr.get("overall_score",0),
                                  rd.get("years_experience",0), budget)
        st.markdown(f"""
        <div class="card" style="text-align:center;padding:2rem">
          <div style="font-size:.9rem;color:#94a3b8;margin-bottom:.4rem">
            Estimated Salary Range for {name}
          </div>
          <div style="font-size:2.4rem;font-weight:700;
                      background:linear-gradient(90deg,#a78bfa,#34d399);
                      -webkit-background-clip:text;-webkit-text-fill-color:transparent">
            {est}
          </div>
          <div style="font-size:.78rem;color:#64748b;margin-top:.5rem">
            Based on score {mr.get('overall_score',0):.0f}/100,
            {rd.get('years_experience',0)} yrs exp,
            and a ${budget:,} budget
          </div>
        </div>""", unsafe_allow_html=True)
        st.caption("⚠️ Estimates are illustrative only. Adjust budget in the sidebar.")


# ── Side-by-side candidate comparison ─────────────────────────────────────────
def render_comparison_tab(ranked: List[Dict], jd_analysis: Dict):
    st.markdown("### ⚖️ Side-by-Side Comparison")
    if len(ranked) < 2:
        st.info("Upload at least 2 resumes to use comparison mode.")
        return

    names = [f"#{c.get('rank',0)}  {c.get('resume_data',{}).get('name','?')}"
             for c in ranked]
    col_a, col_b = st.columns(2)
    with col_a:
        ia = st.selectbox("Candidate A:", range(len(names)),
                          format_func=lambda i: names[i], key="cmp_a")
    with col_b:
        ib = st.selectbox("Candidate B:", range(len(names)),
                          format_func=lambda i: names[i],
                          index=min(1, len(names)-1), key="cmp_b")

    ca, cb = ranked[ia], ranked[ib]
    ra, rb = ca.get("resume_data",{}), cb.get("resume_data",{})
    ma, mb = ca.get("match_result",{}), cb.get("match_result",{})

    cols = st.columns(2)
    for col, rd, mr, cand in [(cols[0], ra, ma, ca), (cols[1], rb, mb, cb)]:
        with col:
            name  = rd.get("name","?")
            score = mr.get("overall_score",0)
            svg   = score_ring_svg(score, 100)
            st.markdown(f"""
            <div class="card" style="text-align:center">
              <div style="font-weight:700;font-size:1.05rem;margin-bottom:.4rem">{name}</div>
              {svg}
              <div style="margin:.5rem 0">{rec_badge(mr.get('recommendation','Low Match'))}</div>
            </div>""", unsafe_allow_html=True)

            metrics = [
                ("Skills",      mr.get("skill_match",{}).get("match_percentage",0)),
                ("NLP Sim.",    mr.get("nlp_similarity",0)),
                ("Experience",  mr.get("experience_match",{}).get("score",0)),
                ("Education",   mr.get("education_match",{}).get("score",0)),
            ]
            for label, val in metrics:
                st.markdown(bar_html(val, label), unsafe_allow_html=True)

            matched = mr.get("skill_match",{}).get("matched_skills",[])
            missing = mr.get("skill_match",{}).get("missing_skills",[])
            st.markdown(f"**Skills ✅ {len(matched)} matched · ❌ {len(missing)} missing**")
            st.markdown(pills_html(matched[:8],"match")
                        + pills_html(missing[:5],"missing"), unsafe_allow_html=True)

    # Δ Difference card
    diff = ma.get("overall_score",0) - mb.get("overall_score",0)
    winner = ra.get("name","A") if diff >= 0 else rb.get("name","B")
    st.markdown(f"""
    <div class="card" style="text-align:center;margin-top:1rem">
      <div style="font-size:.88rem;color:#94a3b8">Score Δ</div>
      <div style="font-size:1.8rem;font-weight:700;color:#a78bfa">{abs(diff):.1f} pts</div>
      <div style="font-size:.85rem;color:#6ee7b7">🏆 {winner} leads</div>
    </div>""", unsafe_allow_html=True)


# ── Shortlist manager tab ──────────────────────────────────────────────────────
def render_shortlist_tab(ranked: List[Dict]):
    st.markdown("### 📌 Shortlist Manager")
    shortlisted = [c for c in ranked
                   if st.session_state["shortlist"].get(
                       c.get("resume_data",{}).get("name",""), "pending"
                   ) == "shortlisted"]
    rejected    = [c for c in ranked
                   if st.session_state["shortlist"].get(
                       c.get("resume_data",{}).get("name",""), "pending"
                   ) == "rejected"]
    pending     = [c for c in ranked
                   if st.session_state["shortlist"].get(
                       c.get("resume_data",{}).get("name",""), "pending"
                   ) == "pending"]

    t1, t2, t3 = st.tabs([
        f"✅ Shortlisted ({len(shortlisted)})",
        f"🕐 Pending ({len(pending)})",
        f"❌ Rejected ({len(rejected)})",
    ])
    for tab, group, kind in [(t1,shortlisted,"shortlisted"),
                              (t2,pending,"pending"),
                              (t3,rejected,"rejected")]:
        with tab:
            if not group:
                st.info(f"No candidates {kind} yet.")
            for c in group:
                rd   = c.get("resume_data",{})
                mr   = c.get("match_result",{})
                name = rd.get("name","?")
                note = st.session_state["notes"].get(name,"")
                score= mr.get("overall_score",0)
                svg  = score_ring_svg(score, 70)
                st.markdown(f"""
                <div class="card" style="display:flex;gap:1rem;align-items:center">
                  {svg}
                  <div style="flex:1">
                    <div style="font-weight:600">{name}</div>
                    <div style="font-size:.8rem;color:#94a3b8">
                      {rd.get('email','N/A')} &nbsp;|&nbsp;
                      {rd.get('years_experience',0)} yrs
                    </div>
                    {"<div style='font-size:.78rem;color:#60a5fa;margin-top:.3rem'>📝 " + note + "</div>" if note else ""}
                  </div>
                  <div>{rec_badge(mr.get('recommendation',''))}</div>
                </div>""", unsafe_allow_html=True)


# ── JD insights tab ───────────────────────────────────────────────────────────
def render_jd_insights(jd_analysis: Dict):
    st.markdown("### 📋 Job Description Insights")
    col1, col2, col3 = st.columns(3)
    col1.metric("📚 Total Skills Detected", len(jd_analysis.get("all_skills", [])))
    col2.metric("📅 Min Experience Required",
                f"{jd_analysis.get('min_experience_years', 0)} yrs")
    col3.metric("🎓 Education Keywords",
                len(jd_analysis.get("education_requirements", [])))

    st.markdown("**Detected Required Skills**")
    st.markdown(pills_html(jd_analysis.get("all_skills", [])),
                unsafe_allow_html=True)

    if jd_analysis.get("education_requirements"):
        st.markdown("**Education Keywords**")
        st.markdown(pills_html(jd_analysis["education_requirements"]),
                    unsafe_allow_html=True)


# ── Export tab ────────────────────────────────────────────────────────────────
def render_export_tab(ranked: List[Dict], jd_analysis: Dict):
    st.markdown("### 📁 Export & Reports")

    ranker = CandidateRanker()
    df     = ranker.format_for_display(ranked)
    # Inject shortlist status
    df["Status"] = [
        st.session_state["shortlist"].get(
            c.get("resume_data",{}).get("name",""), "pending"
        ).title() for c in ranked
    ]
    df["Notes"] = [
        st.session_state["notes"].get(
            c.get("resume_data",{}).get("name",""), ""
        ) for c in ranked
    ]

    col1, col2, col3 = st.columns(3)

    with col1:
        csv = df.to_csv(index=False)
        st.download_button("⬇️ Download CSV", data=csv,
                           file_name=f"talentlens_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                           mime="text/csv", use_container_width=True)

    with col2:
        detailed = ranker.generate_detailed_results(ranked, jd_analysis)
        # Merge shortlist + notes
        for entry in detailed.get("candidates", []):
            n = entry.get("name","")
            entry["status"] = st.session_state["shortlist"].get(n, "pending")
            entry["recruiter_notes"] = st.session_state["notes"].get(n, "")
        json_str = json.dumps(detailed, indent=2, default=str)
        st.download_button("⬇️ Download JSON", data=json_str,
                           file_name=f"talentlens_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                           mime="application/json", use_container_width=True)

    with col3:
        # Markdown report
        lines = [f"# TalentLens Report\n**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                 f"\n## Summary\n- Candidates: {len(ranked)}",
                 f"- Required Skills in JD: {len(jd_analysis.get('all_skills',[]))}",
                 "\n## Ranked Candidates\n"]
        for c in ranked:
            rd = c.get("resume_data",{})
            mr = c.get("match_result",{})
            n  = rd.get("name","?")
            lines.append(f"### #{c.get('rank',0)} {n}")
            lines.append(f"- Score: **{mr.get('overall_score',0):.1f}/100**")
            lines.append(f"- Recommendation: {mr.get('recommendation','')}")
            lines.append(f"- Status: {st.session_state['shortlist'].get(n,'pending').title()}")
            note = st.session_state["notes"].get(n,"")
            if note:
                lines.append(f"- Notes: {note}")
            lines.append("")
        md_report = "\n".join(lines)
        st.download_button("⬇️ Download Markdown Report", data=md_report,
                           file_name=f"talentlens_report_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                           mime="text/markdown", use_container_width=True)

    st.markdown("---")
    st.markdown("**Preview — Results Table**")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ── Results dashboard (all tabs) ──────────────────────────────────────────────
def render_results(ranked: List[Dict], jd_analysis: Dict, llm: LLMHelper):
    st.markdown("---")
    render_summary_metrics(ranked, jd_analysis)

    tab_leader, tab_analytics, tab_deepdive, tab_compare, tab_shortlist, tab_jd, tab_export = st.tabs([
        "🏅 Leaderboard",
        "📈 Analytics",
        "🔬 Deep Dive",
        "⚖️ Compare",
        "📌 Shortlist",
        "📋 JD Insights",
        "📁 Export",
    ])

    with tab_leader:
        render_leaderboard(ranked)

    with tab_analytics:
        render_analytics_tab(ranked, jd_analysis)

    with tab_deepdive:
        render_candidate_deepdive(ranked, jd_analysis, llm)

    with tab_compare:
        render_comparison_tab(ranked, jd_analysis)

    with tab_shortlist:
        render_shortlist_tab(ranked)

    with tab_jd:
        render_jd_insights(jd_analysis)

    with tab_export:
        render_export_tab(ranked, jd_analysis)


# ── Main app ───────────────────────────────────────────────────────────────────
def main():
    inject_css()
    _init_session()

    # Instantiate back-end
    parser    = ResumeParser()
    jd_an     = JDAnalyzer()
    extractor = SkillExtractor()
    matcher   = ResumeJDMatcher()
    scorer    = ResumeScorer()
    ranker    = CandidateRanker()
    llm       = LLMHelper()

    weights = render_sidebar(scorer, llm)
    render_hero()

    left, right = st.columns([3, 1])

    with left:
        jd_text, resumes = render_input_panel(parser)

        st.markdown("<br>", unsafe_allow_html=True)
        step(3, "Run Screening")
        run_btn = st.button("🚀 Screen Resumes", type="primary",
                            use_container_width=True)

        if run_btn:
            if not jd_text.strip():
                st.error("❌ Please provide a job description.")
            elif not resumes:
                st.error("❌ Please upload at least one resume.")
            elif weights is None:
                st.error("❌ Fix scoring weights in the sidebar first.")
            else:
                ranked, jd_analysis = run_screening(
                    jd_text, resumes, parser, jd_an, extractor,
                    matcher, scorer, ranker, weights
                )
                st.session_state["results"]     = ranked
                st.session_state["jd_analysis"] = jd_analysis
                # Reset per-run state
                st.session_state["shortlist"] = {}
                st.session_state["notes"]     = {}
                st.success(f"✅ Screened {len(ranked)} candidates!")

    with right:
        st.markdown("""
        <div class="card" style="margin-top:3.2rem">
          <div style="font-weight:600;font-size:.95rem;margin-bottom:.6rem">🌟 Features</div>
          <div style="font-size:.8rem;color:#94a3b8;line-height:2">
            ✅ TF-IDF NLP matching<br>
            ✅ Radar chart per candidate<br>
            ✅ Score rings with tiers<br>
            ✅ Side-by-side comparison<br>
            ✅ Shortlist / Reject actions<br>
            ✅ Recruiter notes<br>
            ✅ Interview Q generator<br>
            ✅ Salary estimator<br>
            ✅ JD skill insights<br>
            ✅ CSV / JSON / MD export<br>
            ✅ Configurable weights
          </div>
        </div>
        <div class="card" style="margin-top:.6rem">
          <div style="font-weight:600;font-size:.9rem;margin-bottom:.4rem">⚠️ Disclaimer</div>
          <div style="font-size:.75rem;color:#64748b;line-height:1.7">
            Screening assistance only.<br>
            Not a final hiring decision tool.<br>
            Requires human review.
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Show results if available
    if st.session_state["results"]:
        render_results(
            st.session_state["results"],
            st.session_state["jd_analysis"],
            llm,
        )


if __name__ == "__main__":
    main()
