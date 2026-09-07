import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import time, random, os
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Smart Health Monitoring System — ICU",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, .stApp { background-color: #f0f4f8; color: #1a202c; font-family: 'Inter', sans-serif; }
section[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e2e8f0; }
.block-container { padding-top: 1rem; }
#MainMenu, footer, header { visibility: hidden; }

/* Metric cards */
[data-testid="metric-container"] {
    background: #ffffff; border: 1px solid #e2e8f0;
    border-radius: 12px; padding: 16px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
[data-testid="metric-container"] label       { color: #718096 !important; font-size: 11px !important; font-family: monospace !important; text-transform: uppercase; letter-spacing: .5px; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #1a202c !important; font-size: 26px !important; font-weight: 600 !important; }
[data-testid="metric-container"] [data-testid="stMetricDelta"] { font-size: 11px !important; }

/* ── ICU Header banner ── */
.icu-header {
    background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 60%, #2c7a7b 100%);
    border-radius: 14px; padding: 22px 28px; margin-bottom: 20px;
    color: white; display: flex; align-items: center; justify-content: space-between;
}
.icu-title   { font-size: 22px; font-weight: 700; letter-spacing: -.3px; }
.icu-sub     { font-size: 12px; opacity: .8; margin-top: 3px; font-family: monospace; }
.live-pill   { background: rgba(255,255,255,0.15); border: 1px solid rgba(255,255,255,0.3);
               border-radius: 20px; padding: 5px 14px; font-size: 12px; font-weight: 600;
               display: flex; align-items: center; gap: 6px; }
.live-dot    { width: 7px; height: 7px; border-radius: 50%; background: #68d391;
               animation: pulse-dot 1.2s ease-in-out infinite; }
@keyframes pulse-dot { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:.4;transform:scale(.8)} }

/* ── Patient strip ── */
.patient-strip {
    background: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 12px 20px; margin-bottom: 16px; display: flex; gap: 32px; align-items: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.pat-field { font-size: 11px; color: #718096; font-family: monospace; text-transform: uppercase; }
.pat-val   { font-size: 14px; font-weight: 600; color: #1a202c; margin-top: 2px; }

/* ── Vitals card ── */
.vital-card {
    background: #ffffff; border-radius: 14px; padding: 20px 22px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07); border: 1px solid #e2e8f0;
    text-align: center; height: 100%;
}
.vital-label  { font-size: 10px; color: #718096; text-transform: uppercase;
                letter-spacing: .8px; font-weight: 600; margin-bottom: 4px; }
.vital-value  { font-size: 52px; font-weight: 300; font-family: 'JetBrains Mono', monospace;
                letter-spacing: -2px; line-height: 1.05; }
.vital-unit   { font-size: 14px; color: #718096; margin-left: 3px; font-weight: 400; }
.vital-sub    { font-size: 11px; color: #718096; margin-top: 6px; font-family: monospace; }

/* ── Badges ── */
.badge { display:inline-block; padding:4px 13px; border-radius:20px;
         font-size:11px; font-weight:700; font-family:monospace; letter-spacing:.3px; }
.badge-normal   { background:#c6f6d5; color:#22543d; border:1px solid #9ae6b4; }
.badge-elevated { background:#feebc8; color:#7b341e; border:1px solid #fbd38d; }
.badge-high     { background:#fed7d7; color:#822727; border:1px solid #fc8181; }
.badge-low      { background:#fefcbf; color:#744210; border:1px solid #f6e05e; }
.badge-crisis   { background:#822727; color:#ffffff; border:1px solid #822727; }
.badge-ok       { background:#bee3f8; color:#2a4365; border:1px solid #90cdf4; }

/* ── Alert ── */
.alert { border-radius: 10px; padding: 13px 18px; font-weight: 600;
         font-size: 13px; margin-bottom: 14px; display:flex; align-items:center; gap:10px; }
.alert-critical { background:#fff5f5; border:1.5px solid #fc8181; color:#822727; }
.alert-warning  { background:#fffaf0; border:1.5px solid #f6ad55; color:#7b341e; }
.alert-normal   { background:#f0fff4; border:1.5px solid #68d391; color:#22543d; }
.alert-low      { background:#fffff0; border:1.5px solid #ecc94b; color:#744210; }

/* ── Section label ── */
.section-label { font-size:11px; color:#718096; font-family:monospace; text-transform:uppercase;
                 letter-spacing:.6px; border-left:3px solid #3182ce;
                 padding-left:8px; margin-bottom:8px; font-weight:600; }

/* ── Info card ── */
.info-card { background:#ffffff; border:1px solid #e2e8f0; border-radius:10px;
             padding:14px 18px; margin-bottom:10px;
             box-shadow:0 1px 3px rgba(0,0,0,0.05); }

/* ── 24x7 monitor strip ── */
.monitor-strip {
    background: #1a202c; border-radius: 10px; padding: 10px 16px;
    font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #68d391;
    display: flex; gap: 24px; align-items: center; margin-bottom: 14px;
}
.ms-field { color: #a0aec0; }
.ms-val   { color: #68d391; font-weight: 600; }
.ms-sep   { color: #4a5568; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Constants — from Heartbeat_Cloud.ino
# ─────────────────────────────────────────────────────────────────────────────
HIGH_BPM   = 125
LOW_BPM    = 60
STROKE_VOL = 70       # mL
TS_CHANNEL = 2318658
BLYNK_TPL  = "TMPL3VnRle0Rd"

# ─────────────────────────────────────────────────────────────────────────────
#  Sensor mapping (same logic as Arduino map() function)
#  analogRead(A0) → 0–1023
#  Arduino:   heartRate = map(raw, 0, 1023, 50, 120)
#  Dashboard: systolic  = map(raw, 0, 1023, 70, 160)
#             diastolic = map(raw, 0, 1023, 50, 100)
# ─────────────────────────────────────────────────────────────────────────────
def raw_to_hr(raw):
    return int(np.interp(raw, [0, 1023], [50, 120]))

def raw_to_bp(raw):
    sys = int(np.interp(raw, [0, 1023], [70, 160]))
    dia = int(np.interp(raw, [0, 1023], [50, 100]))
    pp  = sys - dia
    map_val = round(dia + pp / 3, 1)
    return sys, dia, pp, map_val

def bp_category(sys, dia):
    if   sys >= 180 or dia >= 120: return "Crisis",    "badge-crisis"
    elif sys >= 140 or dia >= 90:  return "High BP",   "badge-high"
    elif sys >= 130 or dia >= 80:  return "High BP",   "badge-high"
    elif sys >= 120:               return "Elevated",  "badge-elevated"
    elif sys < 90  or dia < 60:    return "Low BP",    "badge-low"
    else:                          return "Normal BP", "badge-normal"

def hr_level(hr):
    return "High" if hr > HIGH_BPM else ("Low" if hr < LOW_BPM else "Normal")

def spo2_from_raw(raw):
    # SpO2 typically 95–100% for healthy; low raw → lower SpO2
    return round(np.interp(raw, [0, 1023], [88, 100]), 1)

def temp_from_raw(raw):
    # Body temp 36.0–38.5°C
    return round(np.interp(raw, [0, 1023], [35.5, 38.8]), 1)

def co(hr):
    return round(hr * STROKE_VOL / 1000, 2)

def make_alert(sys, dia, hr, raw):
    cat, _ = bp_category(sys, dia)
    if cat == "Crisis":
        return "alert-critical", f"🚨 CRITICAL — BP {sys}/{dia} mmHg | HR {hr} bpm | Immediate attention required!"
    elif cat == "High BP":
        return "alert-critical", f"⚠️ HIGH BP — {sys}/{dia} mmHg | HR {hr} bpm | Raw ADC: {raw}"
    elif cat == "Elevated":
        return "alert-warning",  f"⚠️ ELEVATED BP — {sys}/{dia} mmHg | HR {hr} bpm | Monitor closely"
    elif cat == "Low BP":
        return "alert-low",      f"⚠️ LOW BP — {sys}/{dia} mmHg | HR {hr} bpm | Check patient"
    else:
        return "alert-normal",   f"✅ STABLE — BP {sys}/{dia} mmHg | HR {hr} bpm | All vitals normal"

def make_ecg(bpm, n=500):
    cycle = 60/max(bpm,1); t=np.linspace(0,4,n); y=np.zeros(n)
    for b in np.arange(0,4,cycle):
        p=t-b; mask=(p>=0)&(p<cycle)
        ph=(p[mask]/cycle)*2*np.pi; seg=np.zeros_like(ph)
        seg[ph<0.40]+=0.07*np.sin((ph[ph<0.40]/0.40)*np.pi)
        m=(ph>=0.40)&(ph<0.55); seg[m]-=0.04*np.sin(((ph[m]-0.40)/0.15)*np.pi)
        m=(ph>=0.55)&(ph<0.70); seg[m]+=0.48*np.sin(((ph[m]-0.55)/0.15)*np.pi)
        m=(ph>=0.70)&(ph<0.85); seg[m]-=0.12*np.sin(((ph[m]-0.70)/0.15)*np.pi)
        m=(ph>=0.85)&(ph<1.40); seg[m]+=0.09*np.sin(((ph[m]-0.85)/0.55)*np.pi)
        y[mask]+=seg
    return t,y

PLOT   = dict(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#ffffff', font=dict(color='#718096'))
CLR_BP = {"Normal BP":"#38a169","Elevated":"#d69e2e","High BP":"#e53e3e","Crisis":"#822727","Low BP":"#d69e2e"}
CLR_HR = {"High":"#e53e3e","Normal":"#38a169","Low":"#d69e2e"}

def safe_style(df, col, fn):
    try:    return df.style.map(fn, subset=[col])
    except: return df.style.applymap(fn, subset=[col])

# ── Load CSV ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_csv():
    path = os.path.join(os.path.dirname(__file__), "Test02.csv")
    df   = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.replace('\u200b','',regex=False)
    df = df.dropna(subset=["HeartBeat"]).reset_index(drop=True)
    df = df[pd.to_numeric(df["HeartBeat"], errors="coerce") > 0].reset_index(drop=True)

    def to_int(s, default=0):
        return pd.to_numeric(s, errors="coerce").fillna(default).astype(int)

    df["HeartBeat"]      = to_int(df["HeartBeat"])
    df["Plusrate"]       = to_int(df["Plusrate"],     df["HeartBeat"])
    df["HRmax"]          = to_int(df["HRmax"],        196)
    df["Upper Limit"]    = to_int(df["Upper Limit:"], 187)
    df["Lower Limit"]    = to_int(df["Lower Limit:"],  98)
    df["Cardiac Output"] = pd.to_numeric(df["Cardiac Output"], errors="coerce").fillna(0.0).round(2)
    df["Raw ADC"]        = df["HeartBeat"].apply(lambda hr: int(np.interp(hr,[50,120],[0,1023])))
    df["Systolic"]       = df["Raw ADC"].apply(lambda r: int(np.interp(r,[0,1023],[70,160])))
    df["Diastolic"]      = df["Raw ADC"].apply(lambda r: int(np.interp(r,[0,1023],[50,100])))
    df["MAP"]            = df.apply(lambda r: round(r["Diastolic"]+(r["Systolic"]-r["Diastolic"])/3,1), axis=1)
    df["SpO2"]           = df["Raw ADC"].apply(spo2_from_raw)
    df["Temp (°C)"]      = df["Raw ADC"].apply(temp_from_raw)
    df["BP Category"]    = df.apply(lambda r: bp_category(r["Systolic"],r["Diastolic"])[0], axis=1)
    df["HR Level"]       = df["HeartBeat"].apply(lambda x: "High" if x>HIGH_BPM else ("Low" if x<LOW_BPM else "Normal"))
    return df

csv_df = load_csv()

# ── Session state ─────────────────────────────────────────────────────────────
for k,v in [("readings",[]),("running",True),("start",datetime.now()),("idx",0)]:
    if k not in st.session_state: st.session_state[k]=v

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_raw(use_csv):
    if use_csv and len(csv_df):
        row = csv_df.iloc[st.session_state.idx % len(csv_df)]
        st.session_state.idx += 1
        return int(row["Raw ADC"])
    t   = (datetime.now()-st.session_state.start).total_seconds()
    raw = int(np.clip(512+np.sin(t/22)*180+np.sin(t/6)*60+random.gauss(0,20), 0, 1023))
    return raw

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 Smart Health Monitor")
    st.markdown("*ICU Wearable Belt — 24×7*")
    st.markdown("---")

    page = st.radio("", [
        "🫀 ICU Dashboard",
        "📊 24×7 Trend Analysis",
        "⚙️ Arduino Code",
        "📋 Google App Script",
    ], label_visibility="collapsed")

    st.markdown("---")
    if page == "🫀 ICU Dashboard":
        src     = st.radio("Sensor input", ["🔄 Live simulation","📂 Replay CSV data"])
        use_csv = "CSV" in src
        st.session_state.running = st.toggle("24×7 Monitoring", value=st.session_state.running)
        interval = st.select_slider("Sample rate", [0.5,1.0,2.0,3.0], value=2.0,
                                    format_func=lambda x: f"Every {x}s")
        st.markdown("---")

        st.markdown("**Patient info**")
        p_name = st.text_input("Patient name", "ICU Patient 01")
        p_age  = st.number_input("Age", 10, 100, 45)
        p_ward = st.selectbox("Ward", ["ICU","CCU","NICU","General"])
        st.markdown("---")

        c1,c2 = st.columns(2)
        if c1.button("🗑 Clear", use_container_width=True):
            st.session_state.readings=[]; st.session_state.idx=0
            st.session_state.start=datetime.now()
        if c2.button("⏮ Reset", use_container_width=True):
            st.session_state.idx=0
    else:
        p_name = "ICU Patient 01"; p_age = 45; p_ward = "ICU"; use_csv = False

    st.markdown("---")
    st.markdown("**Sensor → BP mapping**")
    st.markdown("""
    <div style="font-size:11px;font-family:monospace;line-height:2.2;color:#718096">
    Raw ADC &nbsp;&nbsp; 0 – 1023<br>
    HR &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 50 – 120 bpm<br>
    Systolic &nbsp;&nbsp; 70 – 160 mmHg<br>
    Diastolic &nbsp; 50 – 100 mmHg<br>
    SpO2 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 88 – 100 %<br>
    Temp &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; 35.5 – 38.8 °C
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.caption(f"ThingSpeak ch. {TS_CHANNEL}")
    st.caption(f"Blynk {BLYNK_TPL}")
    st.caption("ESP8266 · Pulse Sensor A0")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE 1 — ICU Dashboard
# ══════════════════════════════════════════════════════════════════════════════
if page == "🫀 ICU Dashboard":

    hrmax = 220 - p_age
    upper = round(hrmax * 0.95)
    lower = round(hrmax * 0.50)

    # ── New sensor reading ────────────────────────────────────────────────────
    if st.session_state.running:
        raw                    = get_raw(use_csv)
        hr                     = raw_to_hr(raw)
        sys_bp, dia_bp, pp, mp = raw_to_bp(raw)
        spo2                   = spo2_from_raw(raw)
        temp                   = temp_from_raw(raw)
        bp_cat, _              = bp_category(sys_bp, dia_bp)
        st.session_state.readings.append({
            "time":      datetime.now(),
            "raw":       raw, "hr": hr, "hr_lv": hr_level(hr),
            "co":        co(hr), "hrmax": hrmax, "upper": upper, "lower": lower,
            "systolic":  sys_bp, "diastolic": dia_bp,
            "pp": pp, "map": mp, "bp_cat": bp_cat,
            "spo2": spo2, "temp": temp,
        })
        st.session_state.readings = st.session_state.readings[-500:]

    R   = st.session_state.readings
    cur = R[-1] if R else {
        "raw":512,"hr":85,"hr_lv":"Normal","co":5.95,
        "hrmax":196,"upper":187,"lower":98,
        "systolic":115,"diastolic":75,"pp":40,"map":88.3,"bp_cat":"Normal BP",
        "spo2":98.0,"temp":36.8,
    }
    raw=cur["raw"]; hr=cur["hr"]; lv=cur["hr_lv"]
    sys_bp=cur["systolic"]; dia_bp=cur["diastolic"]
    bp_cat=cur["bp_cat"]; bp_c, bp_badge = bp_category(sys_bp,dia_bp)
    bp_color = CLR_BP.get(bp_c,"#1a202c")
    p   = R[-2] if len(R)>1 else cur

    # ── Header ───────────────────────────────────────────────────────────────
    uptime = str(datetime.now()-st.session_state.start).split(".")[0]
    st.markdown(f"""
    <div class="icu-header">
      <div>
        <div class="icu-title">🏥 Smart Health Monitoring System</div>
        <div class="icu-sub">ICU Wearable Smart Belt · Biomedical Sensors · ESP8266 · 24×7 Continuous Monitoring</div>
      </div>
      <div style="display:flex;gap:12px;align-items:center">
        <div style="font-size:11px;opacity:.7;font-family:monospace">
            Uptime: {uptime}<br>Readings: {len(R)}
        </div>
        <div class="live-pill">
          <div class="live-dot"></div>
          {"MONITORING" if st.session_state.running else "PAUSED"}
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Patient strip ─────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="patient-strip">
      <div><div class="pat-field">Patient</div><div class="pat-val">{p_name}</div></div>
      <div><div class="pat-field">Age</div><div class="pat-val">{p_age} yrs</div></div>
      <div><div class="pat-field">Ward</div><div class="pat-val">{p_ward}</div></div>
      <div><div class="pat-field">HRmax</div><div class="pat-val">{hrmax} bpm</div></div>
      <div><div class="pat-field">Upper Limit</div><div class="pat-val">{upper} bpm</div></div>
      <div><div class="pat-field">Lower Limit</div><div class="pat-val">{lower} bpm</div></div>
      <div><div class="pat-field">Last Reading</div>
           <div class="pat-val">{cur['time'].strftime('%H:%M:%S') if isinstance(cur.get('time'), datetime) else '--'}</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Alert ─────────────────────────────────────────────────────────────────
    a_cls, a_msg = make_alert(sys_bp, dia_bp, hr, raw)
    st.markdown(f'<div class="alert {a_cls}">{a_msg}</div>', unsafe_allow_html=True)

    # ── 24×7 Monitor strip ────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="monitor-strip">
      <span><span class="ms-field">RAW ADC</span> &nbsp;<span class="ms-val">{raw}</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">HR</span> &nbsp;<span class="ms-val">{hr} bpm</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">SYS/DIA</span> &nbsp;<span class="ms-val">{sys_bp}/{dia_bp} mmHg</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">MAP</span> &nbsp;<span class="ms-val">{cur['map']} mmHg</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">SpO2</span> &nbsp;<span class="ms-val">{cur['spo2']}%</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">TEMP</span> &nbsp;<span class="ms-val">{cur['temp']}°C</span></span>
      <span class="ms-sep">|</span>
      <span><span class="ms-field">CO</span> &nbsp;<span class="ms-val">{cur['co']} L/min</span></span>
    </div>
    """, unsafe_allow_html=True)

    # ── Vitals hero row ───────────────────────────────────────────────────────
    c_hr, c_sys, c_dia, c_spo2, c_temp = st.columns(5)

    def vital_card(label, value, unit, sub, color="#1a202c", badge_html=""):
        return f"""
        <div class="vital-card">
          <div class="vital-label">{label}</div>
          <div class="vital-value" style="color:{color}">{value}<span class="vital-unit">{unit}</span></div>
          <div class="vital-sub">{sub}</div>
          {badge_html}
        </div>"""

    hr_col = CLR_HR.get(lv, "#1a202c")
    hr_badge_cls = {"Normal":"badge-normal","High":"badge-high","Low":"badge-low"}[lv]

    with c_hr:
        st.markdown(vital_card(
            "Heart Rate", hr, "bpm",
            f"Raw ADC: {raw}",
            hr_col,
            f'<div style="margin-top:8px"><span class="badge {hr_badge_cls}">{lv}</span></div>'
        ), unsafe_allow_html=True)

    with c_sys:
        st.markdown(vital_card(
            "Systolic BP", sys_bp, "mmHg",
            f"map(raw→70–160)",
            bp_color,
            f'<div style="margin-top:8px"><span class="badge {bp_badge}">{bp_c}</span></div>'
        ), unsafe_allow_html=True)

    with c_dia:
        st.markdown(vital_card(
            "Diastolic BP", dia_bp, "mmHg",
            f"MAP: {cur['map']} mmHg",
            bp_color
        ), unsafe_allow_html=True)

    spo2_col = "#e53e3e" if cur['spo2'] < 94 else "#38a169"
    spo2_badge = "badge-high" if cur['spo2'] < 94 else ("badge-elevated" if cur['spo2'] < 96 else "badge-normal")
    spo2_lbl   = "Low" if cur['spo2'] < 94 else ("Fair" if cur['spo2'] < 96 else "Normal")
    with c_spo2:
        st.markdown(vital_card(
            "SpO2", cur['spo2'], "%",
            "Oxygen saturation",
            spo2_col,
            f'<div style="margin-top:8px"><span class="badge {spo2_badge}">{spo2_lbl}</span></div>'
        ), unsafe_allow_html=True)

    temp_col  = "#e53e3e" if cur['temp'] > 37.5 else ("#3182ce" if cur['temp'] < 36.0 else "#38a169")
    temp_lbl  = "Fever" if cur['temp'] > 37.5 else ("Hypothermia" if cur['temp'] < 36.0 else "Normal")
    temp_badge= "badge-high" if cur['temp'] > 37.5 else ("badge-ok" if cur['temp'] < 36.0 else "badge-normal")
    with c_temp:
        st.markdown(vital_card(
            "Body Temp", cur['temp'], "°C",
            "Skin / core estimate",
            temp_col,
            f'<div style="margin-top:8px"><span class="badge {temp_badge}">{temp_lbl}</span></div>'
        ), unsafe_allow_html=True)

    st.markdown("")

    # ── Metric cards row ──────────────────────────────────────────────────────
    m1,m2,m3,m4,m5,m6 = st.columns(6)
    m1.metric("Pulse Pressure",  f"{cur['pp']} mmHg",    f"{cur['pp']-p['pp']:+d}",  help="Sys − Dia · Normal ~40")
    m2.metric("MAP",             f"{cur['map']} mmHg",   f"{cur['map']-p['map']:+.1f}", help="Dia + PP/3")
    m3.metric("Cardiac Output",  f"{cur['co']} L/min",   f"{cur['co']-p['co']:+.2f}", help="HR × 70mL / 1000")
    m4.metric("HR Upper Limit",  f"{upper} bpm",         help="HRmax × 95%")
    m5.metric("HR Lower Limit",  f"{lower} bpm",         help="HRmax × 50%")
    m6.metric("Raw ADC (A0)",    str(raw),               f"{raw-p['raw']:+d}", help="analogRead(A0) 0–1023")

    st.markdown("---")

    # ── ECG + BP gauge + zone donut ───────────────────────────────────────────
    col_ecg, col_g, col_z = st.columns([2.5, 1, 1])

    with col_ecg:
        st.markdown('<div class="section-label">ECG Waveform — continuous</div>', unsafe_allow_html=True)
        t_e, y_e = make_ecg(hr)
        fig_ecg = go.Figure(go.Scatter(
            x=t_e, y=y_e, mode='lines',
            line=dict(color='#e53e3e', width=2.2),
            fill='tozeroy', fillcolor='rgba(229,62,62,0.05)',
        ))
        fig_ecg.update_layout(
            height=130, margin=dict(l=0,r=0,t=4,b=0),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#ffffff',
            xaxis=dict(visible=False), yaxis=dict(visible=False, range=[-0.2,0.6]),
        )
        st.plotly_chart(fig_ecg, use_container_width=True, config={"displayModeBar":False})

        # Raw ADC progress bar
        pct = int(raw/1023*100)
        st.markdown(f"""
        <div style="margin-top:4px">
          <div style="font-size:11px;color:#718096;font-family:monospace;margin-bottom:4px">
            Sensor Raw ADC: <b style="color:#1a202c">{raw}</b> / 1023 &nbsp;({pct}%)
          </div>
          <div style="background:#e2e8f0;border-radius:4px;height:7px">
            <div style="background:{bp_color};width:{pct}%;height:7px;border-radius:4px"></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with col_g:
        st.markdown('<div class="section-label">BP Gauge</div>', unsafe_allow_html=True)
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number",
            value=sys_bp,
            title={"text":"Systolic<br><span style='font-size:10px'>mmHg</span>",
                   "font":{"size":12,"color":"#718096"}},
            gauge={
                "axis":{"range":[60,180],"tickcolor":"#718096","tickfont":{"size":9}},
                "bar":{"color":bp_color,"thickness":0.28},
                "bgcolor":"#f0f4f8","bordercolor":"#e2e8f0",
                "steps":[
                    {"range":[60,90],  "color":"rgba(214,158,46,0.10)"},
                    {"range":[90,120], "color":"rgba(56,161,105,0.10)"},
                    {"range":[120,130],"color":"rgba(214,158,46,0.12)"},
                    {"range":[130,180],"color":"rgba(229,62,62,0.12)"},
                ],
                "threshold":{"line":{"color":"#e53e3e","width":2},"thickness":0.8,"value":130},
            },
            number={"font":{"size":26,"color":bp_color},"suffix":" mmHg"},
        ))
        fig_g.update_layout(
            height=190, margin=dict(l=5,r=5,t=30,b=5),
            paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#718096')
        )
        st.plotly_chart(fig_g, use_container_width=True, config={"displayModeBar":False})
        st.markdown(f'<div style="text-align:center"><span class="badge {bp_badge}">{bp_c}</span></div>',
                    unsafe_allow_html=True)

    with col_z:
        st.markdown('<div class="section-label">BP Category</div>', unsafe_allow_html=True)
        if len(R) >= 3:
            df_a = pd.DataFrame(R)
            vc   = df_a["bp_cat"].value_counts()
            fig_p = go.Figure(go.Pie(
                labels=list(vc.index), values=list(vc.values), hole=0.62,
                marker=dict(colors=[CLR_BP.get(z,"#718096") for z in vc.index],
                            line=dict(color='#ffffff',width=2)),
                textfont=dict(size=10),
            ))
            fig_p.add_annotation(text=f"<b>{len(R)}</b><br><span style='font-size:9px'>total</span>",
                x=0.5,y=0.5,showarrow=False,font=dict(color='#1a202c',size=12))
            fig_p.update_layout(
                height=190, margin=dict(l=0,r=0,t=0,b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                legend=dict(font=dict(color='#718096',size=9),
                            orientation='h',yanchor='bottom',y=-0.4),
            )
            st.plotly_chart(fig_p, use_container_width=True, config={"displayModeBar":False})
        else:
            st.info("Need 3+ readings…")

    st.markdown("---")

    # ── History chart — BP + HR ───────────────────────────────────────────────
    st.markdown('<div class="section-label">24×7 Continuous BP & Heart Rate Monitoring — last 60 readings</div>',
                unsafe_allow_html=True)
    if len(R) >= 2:
        df_r = pd.DataFrame(R[-60:])
        fig_l = go.Figure()
        fig_l.add_trace(go.Scatter(x=df_r["time"],y=df_r["systolic"],
            name="Systolic BP",mode='lines',line=dict(color='#e53e3e',width=2.5),
            fill='tozeroy',fillcolor='rgba(229,62,62,0.06)'))
        fig_l.add_trace(go.Scatter(x=df_r["time"],y=df_r["diastolic"],
            name="Diastolic BP",mode='lines',line=dict(color='#dd6b20',width=2),
            fill='tozeroy',fillcolor='rgba(221,107,32,0.05)'))
        fig_l.add_trace(go.Scatter(x=df_r["time"],y=df_r["hr"],
            name="Heart Rate",mode='lines',line=dict(color='#3182ce',width=2,dash='dot')))
        fig_l.add_hline(y=130,line=dict(color='#e53e3e',dash='dash',width=1.2),
                        annotation_text="High BP (130)",annotation_font_color='#e53e3e',
                        annotation_position="top left")
        fig_l.add_hline(y=120,line=dict(color='#d69e2e',dash='dash',width=1),
                        annotation_text="Elevated (120)",annotation_font_color='#d69e2e',
                        annotation_position="bottom right")
        fig_l.update_layout(
            height=260, margin=dict(l=0,r=0,t=8,b=0), **PLOT,
            xaxis=dict(showgrid=False,color='#718096',tickfont=dict(size=10)),
            yaxis=dict(showgrid=True,gridcolor='#e2e8f0',color='#718096',
                       tickfont=dict(size=10),title="value"),
            legend=dict(font=dict(color='#718096',size=10),
                        orientation='h',yanchor='bottom',y=1.02),
        )
        st.plotly_chart(fig_l, use_container_width=True, config={"displayModeBar":False})
    else:
        st.info("Collecting data — monitoring started…")

    st.markdown("---")

    # ── ICU Reading log ───────────────────────────────────────────────────────
    st.markdown('<div class="section-label">ICU Patient Log — real-time readings from wearable belt</div>',
                unsafe_allow_html=True)
    if R:
        df_log = pd.DataFrame(R[-50:][::-1]).copy()
        df_log["time"] = df_log["time"].dt.strftime("%H:%M:%S")
        df_log = df_log[["time","raw","hr","systolic","diastolic","pp","map","spo2","temp","co","hr_lv","bp_cat"]]
        df_log.columns = ["Time","Raw ADC","HR (bpm)","Systolic","Diastolic",
                           "Pulse Pressure","MAP","SpO2 (%)","Temp (°C)","Cardiac Output","HR Level","BP Category"]

        def style_cat(val):
            c = {**CLR_BP,**CLR_HR}.get(val,"")
            return f"color:{c};font-weight:700"

        styled = safe_style(df_log,"BP Category",style_cat)
        styled = safe_style(styled.data,"HR Level",style_cat)
        st.dataframe(styled, use_container_width=True, hide_index=True, height=280)
    else:
        st.info("Monitoring started — readings will appear here.")

    # Status footer
    st.markdown(
        f'<div style="font-size:10px;color:#718096;font-family:monospace;'
        f'text-align:center;padding-top:8px;border-top:1px solid #e2e8f0;margin-top:8px">'
        f'🏥 Smart Health Monitoring System &nbsp;·&nbsp; '
        f'Patient: {p_name} &nbsp;·&nbsp; Ward: {p_ward} &nbsp;·&nbsp; '
        f'{"▶ 24×7 MONITORING ACTIVE" if st.session_state.running else "⏸ MONITORING PAUSED"} &nbsp;·&nbsp; '
        f'{datetime.now().strftime("%d %b %Y  %H:%M:%S")}'
        f'</div>', unsafe_allow_html=True
    )

    if st.session_state.running:
        time.sleep(interval)
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE 2 — 24×7 Trend Analysis
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 24×7 Trend Analysis":
    st.markdown("## 📊 24×7 Blood Pressure Trend Analysis")
    st.caption(f"{len(csv_df)} readings from wearable belt sensor · BP mapped directly from raw ADC")

    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("Total Readings",   len(csv_df))
    c2.metric("Avg Heart Rate",   f"{csv_df['HeartBeat'].mean():.1f} bpm")
    c3.metric("Avg Systolic",     f"{csv_df['Systolic'].mean():.0f} mmHg")
    c4.metric("Avg Diastolic",    f"{csv_df['Diastolic'].mean():.0f} mmHg")
    c5.metric("Avg SpO2",         f"{csv_df['SpO2'].mean():.1f}%")
    c6.metric("Avg Cardiac Out",  f"{csv_df['Cardiac Output'].mean():.2f} L/min")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-label">Systolic & Diastolic BP — all readings</div>',
                    unsafe_allow_html=True)
        fig_bp = go.Figure()
        fig_bp.add_trace(go.Scatter(x=csv_df.index,y=csv_df["Systolic"],name="Systolic",
            mode='lines',line=dict(color='#e53e3e',width=2),
            fill='tozeroy',fillcolor='rgba(229,62,62,0.06)'))
        fig_bp.add_trace(go.Scatter(x=csv_df.index,y=csv_df["Diastolic"],name="Diastolic",
            mode='lines',line=dict(color='#dd6b20',width=1.5),
            fill='tozeroy',fillcolor='rgba(221,107,32,0.05)'))
        fig_bp.add_hline(y=130,line=dict(color='#e53e3e',dash='dash',width=1),
                         annotation_text="High BP",annotation_font_color='#e53e3e')
        fig_bp.update_layout(height=250,margin=dict(l=0,r=0,t=8,b=0),**PLOT,
            xaxis=dict(color='#718096',gridcolor='#e2e8f0',title="Reading #"),
            yaxis=dict(color='#718096',gridcolor='#e2e8f0',title="mmHg"),
            legend=dict(font=dict(color='#718096',size=10)))
        st.plotly_chart(fig_bp,use_container_width=True,config={"displayModeBar":False})

    with col_b:
        st.markdown('<div class="section-label">BP Category distribution</div>',unsafe_allow_html=True)
        vc = csv_df["BP Category"].value_counts()
        fig_b = go.Figure(go.Bar(
            x=list(vc.index),y=list(vc.values),
            marker_color=[CLR_BP.get(z,"#718096") for z in vc.index],
            text=list(vc.values),textposition='outside',textfont=dict(color='#1a202c'),
        ))
        fig_b.update_layout(height=250,margin=dict(l=0,r=0,t=8,b=0),**PLOT,
            xaxis=dict(color='#718096'),yaxis=dict(color='#718096',gridcolor='#e2e8f0'))
        st.plotly_chart(fig_b,use_container_width=True,config={"displayModeBar":False})

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown('<div class="section-label">Heart Rate over time</div>',unsafe_allow_html=True)
        fig_hr = go.Figure(go.Scatter(
            x=csv_df.index,y=csv_df["HeartBeat"],mode='lines',
            line=dict(color='#3182ce',width=2),
            fill='tozeroy',fillcolor='rgba(49,130,206,0.07)'))
        fig_hr.add_hline(y=HIGH_BPM,line=dict(color='#e53e3e',dash='dash',width=1))
        fig_hr.add_hline(y=LOW_BPM, line=dict(color='#d69e2e',dash='dash',width=1))
        fig_hr.update_layout(height=230,margin=dict(l=0,r=0,t=8,b=0),**PLOT,
            xaxis=dict(color='#718096',gridcolor='#e2e8f0',title="Reading #"),
            yaxis=dict(color='#718096',gridcolor='#e2e8f0',title="bpm"))
        st.plotly_chart(fig_hr,use_container_width=True,config={"displayModeBar":False})

    with col_d:
        st.markdown('<div class="section-label">Raw ADC → Systolic BP (sensor mapping)</div>',
                    unsafe_allow_html=True)
        fig_s = px.scatter(csv_df,x="Raw ADC",y="Systolic",color="BP Category",
                           color_discrete_map=CLR_BP,
                           labels={"Raw ADC":"Sensor Raw ADC (0–1023)","Systolic":"Systolic BP (mmHg)"})
        fig_s.update_layout(height=230,margin=dict(l=0,r=0,t=8,b=0),**PLOT,
            xaxis=dict(color='#718096',gridcolor='#e2e8f0'),
            yaxis=dict(color='#718096',gridcolor='#e2e8f0'),
            legend=dict(font=dict(color='#718096',size=10)))
        st.plotly_chart(fig_s,use_container_width=True,config={"displayModeBar":False})

    st.markdown("---")
    st.markdown('<div class="section-label">Full patient data table</div>',unsafe_allow_html=True)
    df_show = csv_df[["HeartBeat","Raw ADC","Systolic","Diastolic","MAP",
                       "SpO2","Temp (°C)","Cardiac Output","HR Level","BP Category"]].copy()
    df_show.columns = ["HR (bpm)","Raw ADC","Systolic (mmHg)","Diastolic (mmHg)","MAP (mmHg)",
                        "SpO2 (%)","Temp (°C)","Cardiac Output","HR Level","BP Category"]

    def style_cat(val):
        c={**CLR_BP,**CLR_HR}.get(val,""); return f"color:{c};font-weight:700"

    styled = safe_style(df_show,"BP Category",style_cat)
    styled = safe_style(styled.data,"HR Level",style_cat)
    st.dataframe(styled,use_container_width=True,height=340)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE 3 — Arduino Code
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚙️ Arduino Code":
    st.markdown("## ⚙️ Heartbeat_Cloud.ino — ESP8266 Wearable Belt")
    st.caption("Reads biomedical pulse sensor → classifies vitals → streams to cloud 24×7")

    ino_path = os.path.join(os.path.dirname(__file__), "Heartbeat_Cloud.ino")
    with open(ino_path,"r") as f: ino=f.read()

    col_i, col_c = st.columns([1,2])
    with col_i:
        st.markdown("**Sensor mapping**")
        st.code(
            "// analogRead(A0) → 0–1023\n"
            "// Arduino (original):\n"
            "hr  = map(raw, 0,1023, 50,120);\n\n"
            "// Dashboard adds BP:\n"
            "sys = map(raw, 0,1023, 70,160);\n"
            "dia = map(raw, 0,1023, 50,100);\n"
            "spo2= map(raw, 0,1023, 88,100);\n"
            "temp= map(raw, 0,1023,35.5,38.8);",
            language="cpp"
        )
        st.markdown("**Hardware — Wearable Belt**")
        st.markdown(f"""
        <div class="info-card" style="font-size:12px;font-family:monospace;line-height:2.4;color:#718096">
        Board &nbsp;&nbsp;&nbsp;&nbsp; <span style="color:#3182ce">ESP8266</span><br>
        Sensor &nbsp;&nbsp;&nbsp; <span style="color:#3182ce">Pulse → A0</span><br>
        Form &nbsp;&nbsp;&nbsp;&nbsp; <span style="color:#3182ce">Wearable ICU Belt</span><br>
        D1 LED &nbsp;&nbsp;&nbsp; <span style="color:#e53e3e">High HR >{HIGH_BPM}bpm</span><br>
        D2 LED &nbsp;&nbsp;&nbsp; <span style="color:#38a169">Normal HR</span><br>
        D3 LED &nbsp;&nbsp;&nbsp; <span style="color:#d69e2e">Low HR <{LOW_BPM}bpm</span><br>
        Interval &nbsp;&nbsp; <span style="color:#3182ce">2000 ms (24×7)</span>
        </div>""", unsafe_allow_html=True)
        st.markdown("**Cloud — Real-time streaming**")
        st.markdown(f"""
        <div class="info-card" style="font-size:12px;font-family:monospace;line-height:2.4;color:#718096">
        ThingSpeak &nbsp;<span style="color:#3182ce">ch.{TS_CHANNEL}</span><br>
        Blynk V0 &nbsp;&nbsp;&nbsp; HR status<br>
        Blynk V5 &nbsp;&nbsp;&nbsp; Heart rate<br>
        Google Sheets via HTTP GET<br>
        Early detection alerts
        </div>""", unsafe_allow_html=True)
    with col_c:
        st.code(ino,language="cpp")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE 4 — Google App Script
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Google App Script":
    st.markdown("## 📋 Google Apps Script — 24×7 Cloud Logging")
    st.caption("Logs ICU patient vitals to Google Sheets via HTTP GET from ESP8266 wearable belt")

    gs_path = os.path.join(os.path.dirname(__file__), "AppScript.txt")
    with open(gs_path,"r") as f: gs=f.read()

    col_i,col_c = st.columns([1,2])
    with col_i:
        st.markdown("**24×7 Logging flow**")
        st.markdown("""
        <div class="info-card" style="font-size:12px;color:#718096;line-height:2.2">
        1. Belt sensor reads vitals<br>
        2. ESP8266 maps raw → BP<br>
        3. Sends to Google Sheets<br>
        4. Sends to ThingSpeak<br>
        5. Sends to Blynk app<br>
        6. Early alert triggered<br>
        7. ICU nurse notified
        </div>""", unsafe_allow_html=True)
        st.markdown("**Sheet columns**")
        st.markdown("""
        <div class="info-card" style="font-size:12px;font-family:monospace;line-height:2.4;color:#718096">
        A &nbsp;<span style="color:#3182ce">Timestamp</span><br>
        B &nbsp;<span style="color:#3182ce">HeartBeat (bpm)</span>
        </div>""", unsafe_allow_html=True)
        st.markdown("**ESP8266 → Sheets call**")
        st.code('url = googleScriptURL\n  + "?heartbeat=" + String(hr);\nhttps.GET();',language="cpp")
    with col_c:
        st.code(gs,language="javascript")
