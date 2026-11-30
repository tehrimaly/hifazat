import os
import json
import html
from datetime import datetime

import streamlit as st

# ---------------------------------------------------------------
# MODEL LAYER (the only place that calls an AI model).
# On Dec 4, swap _call_model for AWS Bedrock and nothing else changes.
# ---------------------------------------------------------------
MODEL = "openai/gpt-oss-120b"  # change if Groq lists a different name

SYSTEM_PROMPT = """You are Hifazat, a safety assistant for women facing online harassment in Pakistan.
The user pastes a message they received (English, Urdu, or Roman Urdu, often mixed).
Never blame the user. Never advise paying, negotiating with, or confronting the sender.
Reply with ONLY valid JSON in this exact shape:
{
 "category": "harassment | threat | blackmail_sextortion | stalking | scam | safe",
 "severity": "low | medium | high",
 "explanation": "2 short sentences, plain language",
 "red_flags": ["short phrase", "short phrase"],
 "steps": ["clear action 1", "clear action 2", "clear action 3", "clear action 4"],
 "immediate_danger": true or false,
 "language": "English | Urdu | Roman Urdu | Mixed"
}
Steps must include preserving evidence (screenshots with date and username), blocking and reporting on the platform, and who to contact in Pakistan.
If the message is safe, severity is low and steps are brief."""


def _call_model(message: str) -> str:
    from groq import Groq

    key = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY", "")
    client = Groq(api_key=key)
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
    )
    return resp.choices[0].message.content


def analyze(message: str) -> dict:
    raw = _call_model(message)
    data = json.loads(raw)
    data.setdefault("category", "harassment")
    data.setdefault("severity", "medium")
    data.setdefault("explanation", "")
    data.setdefault("red_flags", [])
    data.setdefault("steps", [])
    data.setdefault("immediate_danger", False)
    data.setdefault("language", "Mixed")
    return data


def build_report(message: str, r: dict) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "HIFAZAT EVIDENCE SUMMARY",
        f"Generated: {now}",
        "",
        "MESSAGE RECEIVED",
        message,
        "",
        f"CATEGORY: {r['category']}",
        f"SEVERITY: {r['severity'].upper()}",
        f"LANGUAGE: {r['language']}",
        "",
        "WHY",
        r["explanation"],
        "",
        "RED FLAGS",
        *[f"- {x}" for x in r["red_flags"]],
        "",
        "RECOMMENDED STEPS",
        *[f"{i}. {s}" for i, s in enumerate(r["steps"], 1)],
        "",
        "HELPLINES (verify before use)",
        "FIA Cyber Crime: 1991 | nr3c.gov.pk",
        "Digital Rights Foundation helpline: 0800-39393",
        "",
        "Keep original screenshots with dates and usernames. This summary supports them, it does not replace them.",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------
# THEME
# ---------------------------------------------------------------
st.set_page_config(page_title="Hifazat", page_icon="🛡️", layout="centered")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Space+Grotesk:wght@400;500;700&family=Silkscreen:wght@400;700&display=swap');

:root { --lime:#C8FF3D; --bg:#0B0B0B; --ink:#F4F4F2; --card:#1E1E1E; }

#MainMenu, header, footer {visibility:hidden;}
.stApp {
  background-color: var(--bg);
  background-image:
    linear-gradient(rgba(200,255,61,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(200,255,61,0.04) 1px, transparent 1px);
  background-size: 32px 32px;
  color: var(--ink);
  font-family: 'Space Grotesk', sans-serif;
}
.block-container {max-width: 760px; padding-top: 1.6rem; padding-bottom: 3rem;}

.px {font-family:'Silkscreen', monospace; text-transform:uppercase; letter-spacing:1px;}
.topbar {display:flex; justify-content:space-between; font-family:'Silkscreen',monospace;
  text-transform:uppercase; font-size:0.85rem; padding-bottom:10px; border-bottom:2px solid var(--lime);}
.hero {font-family:'Anton',sans-serif; text-transform:uppercase; line-height:0.95;
  font-size:clamp(3rem, 11vw, 5.6rem); margin:28px 0 8px 0; color:var(--ink);}
.hero .lime {color:var(--lime);}
.hero .outline {color:transparent; -webkit-text-stroke:2px var(--ink);}
.sub {font-size:1.05rem; margin-bottom:18px; color:var(--ink);}

.win {background:var(--card); border:2px solid var(--ink); box-shadow:8px 8px 0 var(--lime);
  margin:22px 8px 26px 0;}
.win-bar {background:var(--ink); color:#0B0B0B; display:flex; justify-content:space-between;
  align-items:center; padding:6px 10px; font-family:'Silkscreen',monospace; font-size:0.8rem; text-transform:uppercase;}
.win-btns span {display:inline-block; width:12px; height:12px; border:2px solid #0B0B0B; margin-left:6px;}
.win-btns span.f {background:#0B0B0B;}
.win-body {padding:16px 18px; font-size:1rem; line-height:1.55;}

.badge {display:inline-block; font-family:'Silkscreen',monospace; text-transform:uppercase;
  padding:6px 12px; border:2px solid #0B0B0B; font-size:0.95rem; margin-right:8px;}
.sev-low {background:var(--lime); color:#0B0B0B;}
.sev-medium {background:#FFB020; color:#0B0B0B;}
.sev-high {background:#FF4D4D; color:#0B0B0B;}
.cat {background:var(--ink); color:#0B0B0B;}

.chip {display:inline-block; border:2px solid var(--lime); color:var(--lime); padding:3px 10px;
  margin:4px 6px 0 0; font-family:'Silkscreen',monospace; font-size:0.72rem; text-transform:uppercase;}

.step {display:flex; gap:14px; align-items:flex-start; border:2px solid var(--lime);
  background:#111; padding:12px 14px; margin-top:10px;}
.step .n {font-family:'Anton',sans-serif; font-size:1.7rem; color:#0B0B0B; background:var(--lime);
  min-width:38px; text-align:center; line-height:1.3;}
.step .t {padding-top:4px;}

.alert {background:#FF4D4D; color:#0B0B0B; border:2px solid #0B0B0B; box-shadow:8px 8px 0 var(--ink);
  padding:14px 18px; margin:20px 8px 10px 0; font-weight:700;}
.alert .px {display:block; margin-bottom:4px;}

.section-h {font-family:'Anton',sans-serif; text-transform:uppercase; font-size:2.2rem; line-height:1; margin:26px 0 6px 0;}
.section-h .lime {color:var(--lime);}

.tag {display:inline-block; background:var(--lime); color:#0B0B0B; font-family:'Silkscreen',monospace;
  text-transform:uppercase; padding:6px 10px; font-size:0.8rem;}
.footer {display:flex; justify-content:space-between; align-items:center; margin-top:40px;
  font-family:'Silkscreen',monospace; text-transform:uppercase; font-size:0.8rem;}

/* Streamlit widgets */
.stTextArea textarea {background:var(--card) !important; color:var(--ink) !important;
  border:2px solid var(--ink) !important; border-radius:0 !important;
  font-family:'Space Grotesk',sans-serif !important; font-size:1rem !important;}
.stTextArea textarea:focus {border-color:var(--lime) !important; box-shadow:6px 6px 0 var(--lime) !important;}
.stTextArea label p {font-family:'Silkscreen',monospace; text-transform:uppercase; font-size:0.8rem;}

.stButton > button, .stDownloadButton > button {
  background:var(--lime) !important; color:#0B0B0B !important; border:2px solid #0B0B0B !important;
  border-radius:0 !important; box-shadow:5px 5px 0 var(--ink) !important;
  font-family:'Silkscreen',monospace !important; text-transform:uppercase; font-weight:700 !important;
  padding:0.6rem 1rem !important; transition:transform .05s;}
.stButton > button:hover, .stDownloadButton > button:hover {transform:translate(2px,2px); box-shadow:3px 3px 0 var(--ink) !important;}
.sample .stButton > button {background:var(--card) !important; color:var(--lime) !important;
  border:2px solid var(--lime) !important; box-shadow:none !important; font-size:0.75rem !important;}
.stSpinner p {font-family:'Silkscreen',monospace; text-transform:uppercase; color:var(--lime);}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

SAMPLES = {
    "Blackmail": "Tumhari photos mere paas hain. Agar 20000 nahi bheje to sab ko bhej dunga, family ko bhi. Aaj raat tak time hai.",
    "Stalking": "Maine dekha tum aaj 4 baje university se nikli, blue suit mein. Kal bhi tumhare peeche aaunga, mujhse bach nahi sakti.",
    "Harassment": "Hey beautiful, send me your pics or I'll keep messaging you all day. Why are you ignoring me? Reply now.",
    "Safe": "Hi, can you share the notes from yesterday's lecture? Thanks!",
}

if "msg" not in st.session_state:
    st.session_state.msg = ""
if "result" not in st.session_state:
    st.session_state.result = None
if "analyzed_msg" not in st.session_state:
    st.session_state.analyzed_msg = ""

# ---------------------------------------------------------------
# HEADER AND HERO
# ---------------------------------------------------------------
st.markdown(
    """
<div class="topbar"><span>🛡 HIFAZAT.EXE</span><span>حفاظت · PROTOTYPE V0.1</span></div>
<div class="hero">GOT A SCARY<br>MESSAGE?<br><span class="lime">PASTE IT.</span><br><span class="outline">KNOW WHAT'S NEXT.</span></div>
<div class="sub">Hifazat reads abusive messages in English, Urdu and Roman Urdu, rates how serious they are, and gives you clear safety steps plus an evidence report.</div>

<div class="win"><div class="win-bar"><span>PRIVACY.TXT</span><span class="win-btns"><span></span><span class="f"></span></span></div>
<div class="win-body">Nothing is stored. Your message is sent for analysis and shown only on this screen. This is guidance, not legal advice. If you are in danger right now, contact local emergency services.</div></div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# INPUT
# ---------------------------------------------------------------
st.markdown('<div class="px" style="margin-bottom:6px;">Try a sample</div>', unsafe_allow_html=True)
st.markdown('<div class="sample">', unsafe_allow_html=True)
cols = st.columns(4)
for col, (name, text) in zip(cols, SAMPLES.items()):
    if col.button(name, use_container_width=True, key=f"s_{name}"):
        st.session_state.msg = text
        st.session_state.result = None
st.markdown("</div>", unsafe_allow_html=True)

message = st.text_area(
    "Message or chat excerpt",
    key="msg",
    height=170,
    placeholder="Paste the message you received here...",
)

go = st.button("ANALYZE MESSAGE >>>", use_container_width=True)

if go:
    if not message.strip():
        st.warning("Paste a message first.")
    else:
        try:
            with st.spinner("SCANNING..."):
                st.session_state.result = analyze(message.strip())
                st.session_state.analyzed_msg = message.strip()
        except Exception as e:
            st.session_state.result = None
            st.error(f"Analysis failed: {e}")

# ---------------------------------------------------------------
# RESULT
# ---------------------------------------------------------------
r = st.session_state.result
if r:
    sev = str(r["severity"]).lower()
    if sev not in ("low", "medium", "high"):
        sev = "medium"
    cat = html.escape(str(r["category"]).replace("_", " "))

    if r.get("immediate_danger"):
        st.markdown(
            '<div class="alert"><span class="px">WARNING // IMMEDIATE DANGER</span>'
            "This may involve a risk to your safety right now. Tell a trusted person near you, move to a safe place, "
            "and contact the FIA Cyber Crime line (1991) or local emergency services.</div>",
            unsafe_allow_html=True,
        )

    chips = "".join(f'<span class="chip">{html.escape(str(x))}</span>' for x in r["red_flags"])
    st.markdown(
        f"""
<div class="win"><div class="win-bar"><span>ANALYSIS.RESULT</span><span class="win-btns"><span></span><span class="f"></span></span></div>
<div class="win-body">
<span class="badge sev-{sev}">SEVERITY: {sev}</span><span class="badge cat">{cat}</span>
<p style="margin-top:14px;">{html.escape(str(r["explanation"]))}</p>
<div>{chips}</div>
<div class="px" style="margin-top:12px; font-size:0.7rem; opacity:.7;">Language detected: {html.escape(str(r["language"]))}</div>
</div></div>
""",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-h">WHAT TO DO <span class="lime">NEXT.</span></div>', unsafe_allow_html=True)
    steps_html = "".join(
        f'<div class="step"><div class="n">{i}</div><div class="t">{html.escape(str(s))}</div></div>'
        for i, s in enumerate(r["steps"], 1)
    )
    st.markdown(steps_html, unsafe_allow_html=True)

    st.markdown('<div class="section-h">KEEP THE <span class="lime">PROOF.</span></div>', unsafe_allow_html=True)
    st.download_button(
        "DOWNLOAD EVIDENCE REPORT",
        data=build_report(st.session_state.analyzed_msg, r),
        file_name=f"hifazat_report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain",
        use_container_width=True,
    )

    st.markdown(
        """
<div class="win"><div class="win-bar"><span>HELPLINES.TXT</span><span class="win-btns"><span></span><span class="f"></span></span></div>
<div class="win-body">
<b>FIA Cyber Crime Wing:</b> 1991 &nbsp;|&nbsp; nr3c.gov.pk<br>
<b>Digital Rights Foundation helpline:</b> 0800-39393<br>
<span style="opacity:.7; font-size:0.85rem;">Numbers can change. Verify before relying on them.</span>
</div></div>
""",
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="footer"><span class="tag">PROJECT HIFAZAT</span><span>BUILT FOR SAFER SPACES >>></span></div>',
    unsafe_allow_html=True,
)
