import base64
import html
import re
import time

import streamlit as st

from core.engine import run_pipeline
from data.exercises import DEMO_EXERCISE
from db.store import init_db

STEPS = 5
ICONS = {"Supported": "✅", "Misleading": "⚠️", "False": "❌"}

CSS = """
<style>
.stApp{background:radial-gradient(circle at 85% 8%,#30215c 0%,transparent 32%),radial-gradient(circle at 10% 45%,#102b43 0%,transparent 35%),#0b1020}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:960px;padding-top:42px;padding-bottom:70px}
.stApp h1,.stApp h3,[data-testid="stRadio"] p,[data-testid="stMetric"] *,[data-testid="stMarkdownContainer"]>p,[data-testid="stMarkdownContainer"] li{color:#f4f7ff}
[data-testid="stCaptionContainer"] p{color:#a2abc3}
[data-testid="stAlertContainer"]{background:#1d2745}
[data-testid="stAlertContainer"] p{color:#f4f7ff}
.brand h1{font-size:48px;margin:12px 0 4px}
.brand p,.meta{color:#a2abc3}
.logo{display:inline-grid;place-items:center;width:48px;height:48px;border-radius:15px;background:linear-gradient(135deg,#a78bfa,#38bdf8);font-size:24px}
.stepper{display:flex;align-items:center;margin:20px 0 30px}
.dot{display:grid;place-items:center;width:36px;height:36px;border-radius:12px;font-weight:800;background:#202940;color:#a2abc3}
.dot.active{background:#a78bfa;color:#130c26;box-shadow:0 0 22px #a78bfa99}
.dot.done{background:#123d36;color:#6ee7b7}
.line{height:1px;background:#34405d;flex:1;margin:0 8px}
.card{background:#151d33;border:1px solid #2b3350;border-radius:20px;padding:24px;color:#f4f7ff;line-height:1.7;animation:rise .5s ease both;transition:transform .2s,border-color .2s}
.card:hover{transform:translateY(-4px);border-color:#a78bfa}
.source{min-height:220px}
.badge{display:inline-block;background:#2d2850;color:#c4b5fd;padding:3px 12px;border-radius:20px;font-size:11px;font-weight:700}
.title{font-size:19px;font-weight:750;margin-top:12px}
.meta{font-size:12px}
.quote{font-size:30px;font-weight:750;line-height:1.4}
.big{font-size:44px;font-weight:800;text-align:center}
.center{text-align:center}
mark{background:#fde047;color:#1a1400;padding:0 5px;border-radius:5px;font-weight:800}
.stButton>button{border-radius:12px;min-height:50px;font-weight:700;background:#202940;color:#f4f7ff;border:1px solid #34405d}
.stButton>button[kind="primary"]{background:linear-gradient(110deg,#8b5cf6,#6366f1);color:white;border:0}
.stButton>button:hover{transform:translateY(-2px)}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
</style>
"""

PICTURE = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 220" font-family="sans-serif">
<rect width="900" height="220" rx="20" fill="#1a2242"/>
<rect x="90" y="35" width="200" height="150" rx="16" fill="#f4f7ff"/>
<circle cx="122" cy="66" r="15" fill="#8b5cf6"/>
<g fill="#aab4d4"><rect x="148" y="56" width="90" height="8" rx="4"/><rect x="148" y="72" width="55" height="7" rx="3"/>
<rect x="110" y="105" width="160" height="10" rx="5"/><rect x="110" y="127" width="130" height="10" rx="5"/><rect x="110" y="149" width="90" height="10" rx="5"/></g>
<path d="M320 110H520" stroke="#a78bfa" stroke-width="5" stroke-dasharray="12 12" fill="none"/>
<text x="420" y="88" font-size="54" font-weight="bold" text-anchor="middle" fill="#fde047">?</text>
<rect x="560" y="35" width="180" height="150" rx="10" fill="#f4f7ff"/>
<g fill="#aab4d4"><rect x="582" y="60" width="130" height="9" rx="4"/><rect x="582" y="82" width="110" height="9" rx="4"/></g>
<g fill="#38bdf8"><rect x="590" y="135" width="22" height="32"/><rect x="622" y="118" width="22" height="49"/><rect x="654" y="105" width="22" height="62"/></g>
<circle cx="735" cy="125" r="50" fill="#38bdf8" fill-opacity="0.2" stroke="#a78bfa" stroke-width="12"/>
<path d="M772 162L815 202" stroke="#a78bfa" stroke-width="18" stroke-linecap="round"/>
</svg>
"""


# ---------- helpers ----------
def show_html(markup):
    """Render HTML. Indented or blank lines would otherwise show as code."""
    lines = (line.strip() for line in markup.splitlines())
    st.markdown("\n".join(line for line in lines if line), unsafe_allow_html=True)


def show_picture():
    data = base64.b64encode(PICTURE.encode()).decode()
    show_html(f"""
        <img alt="A social post being checked against a source"
             src="data:image/svg+xml;base64,{data}" style="width:100%;margin-bottom:16px">
    """)


def highlight_numbers(text):
    safe = html.escape(str(text), quote=False)
    return re.sub(r"(\d+(?:[.,]\d+)*%?)", r"<mark>\1</mark>", safe)


def go_to(step):
    st.session_state.step = step
    st.rerun()


def stepper(current):
    parts = []
    for number in range(1, STEPS + 1):
        state = "done" if number < current else "active" if number == current else ""
        symbol = "✓" if number < current else number
        parts.append(f'<div class="dot {state}">{symbol}</div>')
    show_html(f'<div class="stepper">{"<div class=line></div>".join(parts)}</div>')


# ---------- screens ----------
def claim_screen():
    st.markdown("### 👀 Start with the claim")
    st.caption("Read the post carefully. Don't decide yet.")
    show_picture()
    show_html(f"""
        <div class="card">
            <div class="meta">@campusbuzz · fictional post</div>
            <div class="quote">“{DEMO_EXERCISE["claim"]}”</div>
        </div>
    """)
    st.write("")
    if st.button("Continue to evidence →", type="primary", use_container_width=True):
        go_to(2)


def sources_screen():
    st.markdown("### 📚 Explore the evidence")
    st.caption("Notice how differently the same topic can be presented.")
    columns = st.columns(2)
    for index, source in enumerate(DEMO_EXERCISE["sources"]):
        with columns[index % 2]:
            show_html(f"""
                <div class="card source">
                    <span class="badge">SOURCE {index + 1}</span>
                    <div class="title">{source["title"]}</div>
                    <div class="meta">{source["publisher"]} · {source["source_type"]}</div>
                    <div>{source["text"]}</div>
                </div>
            """)
            st.write("")
    back, forward = st.columns(2)
    if back.button("← Back", use_container_width=True):
        go_to(1)
    if forward.button("I've checked the sources →", type="primary", use_container_width=True):
        go_to(3)


def choice_screen():
    st.markdown("### 🧠 What do you think?")
    st.caption("Make your own judgement before seeing the answer.")
    show_picture()
    sources = DEMO_EXERCISE["sources"]
    choice = st.radio(
        "Which source do you trust the most?",
        range(len(sources)),
        format_func=lambda i: f"Source {i + 1} — {sources[i]['title']}",
    )
    verdict = st.radio(
        "What is your verdict?", list(ICONS), horizontal=True
    )
    back, forward = st.columns(2)
    if back.button("← Sources", use_container_width=True):
        go_to(2)
    if forward.button("Check my answer →", type="primary", use_container_width=True):
        with st.spinner("Checking the evidence..."):
            time.sleep(1.2)
            st.session_state.result = run_pipeline(
                DEMO_EXERCISE,
                learner_verdict=verdict,
                learner_source_index=choice,
                enable_ai=False,
            )
        st.session_state.verdict = verdict
        go_to(4)


def result_screen():
    result = st.session_state.result
    verdict = result["final_verdict"]
    strongest = DEMO_EXERCISE["sources"][result["strongest_source_index"]]

    st.markdown("### 🔎 Here's what the evidence shows")
    show_html(f"""
        <div class="card center">
            <div class="big">{ICONS.get(verdict, "❓")} {verdict}</div>
            <div>{result["explanation"]}</div>
        </div>
    """)

    st.markdown("### 🔍 Context Lens")
    st.caption("Compare the highlighted numbers. Do they measure the same thing?")
    post, original = st.columns(2)
    with post:
        show_html(f"""
            <div class="card source">
                <span class="badge">THE POST SAYS</span>
                <div class="title">{highlight_numbers(DEMO_EXERCISE["claim"])}</div>
            </div>
        """)
    with original:
        show_html(f"""
            <div class="card source">
                <span class="badge">THE STRONGEST SOURCE SAYS</span>
                <div>{highlight_numbers(strongest["text"])}</div>
            </div>
        """)

    st.markdown("### 🏆 Why this source is stronger")
    st.success(f'**{strongest["title"]}** — {strongest["publisher"]}')
    st.write(strongest["why_strongest"])

    yours, confidence, score = st.columns(3)
    yours.metric("Your answer", st.session_state.verdict)
    confidence.metric("Confidence", f'{result["confidence"]:.0%}')
    score.metric("Score", f'{result["learning_score"]}/100')

    if st.button("Show me what I should learn →", type="primary", use_container_width=True):
        go_to(5)
    if st.button("← Try again", use_container_width=True):
        go_to(3)


def takeaway_screen():
    st.markdown("### 🎓 Your fact-checking takeaway")
    show_html("""
        <div class="card">
            <b>Don't trust the headline. Follow the evidence.</b><br>
            Check the numbers, context, limitations, dates and what was actually measured.
        </div>
    """)
    st.markdown("""
### 🔁 The method to remember
1. **Identify the exact claim.** What is being said?
2. **Find the original evidence.** Don't stop at reposts.
3. **Compare the wording.** Does the source really support it?
4. **Look for missing context.** Check limits and uncertainty.
5. **Decide.** Supported, misleading or false.
""")
    score = st.session_state.result["learning_score"]
    if score >= 100:
        st.success("🏆 Excellent! You identified the evidence and the verdict.")
    elif score >= 60:
        st.info("👍 Good work! You identified the main issue.")
    else:
        st.warning("💡 That's okay. Now you know how to check the original context.")
    if st.button("🔄 Start another investigation", type="primary", use_container_width=True):
        st.session_state.result = None
        go_to(1)


# ---------- app ----------
st.set_page_config(page_title="ContextCheck", page_icon="🛡️", layout="wide")
init_db()
st.session_state.setdefault("step", 1)
st.session_state.setdefault("result", None)

show_html(CSS)
show_html("""
    <div class="brand">
        <div class="logo">🛡️</div>
        <h1>ContextCheck</h1>
        <p>Learn to question claims. Follow the evidence.</p>
    </div>
""")
stepper(st.session_state.step)

screens = [claim_screen, sources_screen, choice_screen, result_screen, takeaway_screen]
screens[st.session_state.step - 1]()