C = {
    'bg':'#0a0e1a','bg2':'#0d1225','glass':'rgba(255,255,255,0.04)','glass2':'rgba(255,255,255,0.07)',
    'border':'rgba(255,255,255,0.08)','border2':'rgba(255,255,255,0.12)',
    'text':'#e8eaf0','subtext':'#8b90a8','muted':'#5a5f78',
    'accent':'#00d4aa','accent2':'#7c5cff','accent_lt':'rgba(0,212,170,0.1)',
    'stay':'#00d4aa','leave':'#ff4757','stay_lt':'rgba(0,212,170,0.08)','leave_lt':'rgba(255,71,87,0.08)',
    'glow_a':'rgba(0,212,170,0.15)','glow_p':'rgba(124,92,255,0.15)',
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
*,*::before,*::after{{box-sizing:border-box}}
html,body,[class*="css"]{{font-family:'Inter',sans-serif;color:{C['text']}}}
.stApp{{background:linear-gradient(135deg,{C['bg']} 0%,#0f1630 50%,{C['bg']} 100%)}}
.stApp::before{{content:'';position:fixed;inset:0;background:radial-gradient(ellipse 60% 50% at 20% 10%,{C['glow_a']} 0%,transparent 70%),radial-gradient(ellipse 40% 50% at 80% 80%,{C['glow_p']} 0%,transparent 70%);pointer-events:none;z-index:0}}
#MainMenu,footer,header{{visibility:hidden}}
.block-container{{padding:2rem 2.5rem 4rem;max-width:1400px}}
section[data-testid="stSidebar"]{{display:none !important}}
.glass-card{{background:{C['glass']};backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);border:1px solid {C['border']};border-radius:16px;padding:1.5rem;margin-bottom:1.25rem;box-shadow:0 8px 32px rgba(0,0,0,0.3)}}
.brand{{font-size:.65rem;font-weight:600;letter-spacing:.25em;text-transform:uppercase;color:{C['accent']};margin:0 0 .25rem 0}}
.page-title{{font-size:1.75rem;font-weight:700;letter-spacing:-.03em;background:linear-gradient(135deg,{C['text']},{C['accent']});-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0 0 .35rem 0;line-height:1.2}}
.page-sub{{font-size:.875rem;color:{C['subtext']};margin:0 0 2rem 0}}
.section-label{{font-size:.65rem;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:{C['muted']};margin:0 0 1rem 0;padding-bottom:.6rem;border-bottom:1px solid {C['border']}}}
.sidebar-section-label{{font-size:.6rem;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:{C['muted']};margin:1.25rem 0 .6rem 0;padding-bottom:.4rem;border-bottom:1px solid {C['border']}}}
.kpi-grid{{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;margin-bottom:1rem}}
.kpi-chip{{background:{C['glass']};border:1px solid {C['border']};border-radius:10px;padding:.65rem .75rem;backdrop-filter:blur(12px)}}
.kpi-chip-label{{font-size:.6rem;font-weight:600;letter-spacing:.15em;text-transform:uppercase;color:{C['muted']};margin:0 0 .2rem 0}}
.kpi-chip-value{{font-size:1.35rem;font-weight:600;letter-spacing:-.02em;color:{C['text']};margin:0;font-family:'JetBrains Mono',monospace}}
.model-tag{{display:inline-flex;align-items:center;gap:.35rem;background:{C['accent_lt']};color:{C['accent']};border:1px solid rgba(0,212,170,0.2);border-radius:8px;padding:.2rem .55rem;font-size:.65rem;font-weight:600;letter-spacing:.12em;text-transform:uppercase;margin-bottom:.75rem}}
.model-dot{{width:6px;height:6px;background:{C['accent']};border-radius:50%;display:inline-block;animation:blink 2s infinite}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.result-box{{border-radius:16px;padding:2rem 1.5rem;text-align:center;border:1px solid;backdrop-filter:blur(16px)}}
.result-level{{font-size:.65rem;font-weight:600;letter-spacing:.25em;text-transform:uppercase;margin:0 0 .5rem 0}}
.result-label{{font-size:2.75rem;font-weight:700;letter-spacing:-.04em;margin:0 0 .75rem 0;line-height:1}}
.result-badge{{display:inline-block;border-radius:8px;padding:.3rem .75rem;font-size:.7rem;font-weight:600;letter-spacing:.1em;font-family:'JetBrains Mono',monospace;backdrop-filter:blur(8px)}}
.waiting-box{{border:1px dashed {C['border2']};border-radius:16px;padding:2.5rem 1.5rem;text-align:center;color:{C['muted']};backdrop-filter:blur(12px);background:{C['glass']}}}
.prob-row{{display:flex;align-items:center;gap:.6rem;margin-bottom:.5rem;font-size:.78rem}}
.prob-label{{width:72px;color:{C['subtext']};font-size:.72rem;font-weight:500;flex-shrink:0}}
.prob-bar-track{{flex:1;height:6px;background:rgba(255,255,255,0.06);border-radius:99px;overflow:hidden}}
.prob-bar-fill{{height:100%;border-radius:99px;transition:width .5s ease}}
.prob-pct{{width:38px;text-align:right;color:{C['text']};font-family:'JetBrains Mono',monospace;font-size:.72rem;font-weight:500;flex-shrink:0}}
.stat-inline{{display:flex;justify-content:space-between;align-items:baseline;padding:.4rem 0;border-bottom:1px solid {C['border']};font-size:.78rem}}
.stat-inline:last-child{{border-bottom:none}}
.stat-inline-label{{color:{C['subtext']}}}
.stat-inline-value{{font-family:'JetBrains Mono',monospace;font-weight:500;color:{C['text']}}}
.sidebar-logo{{display:flex;align-items:center;gap:.65rem;margin-bottom:1.5rem;padding-bottom:1.25rem;border-bottom:1px solid {C['border']}}}
.sidebar-logo-mark{{width:36px;height:36px;background:linear-gradient(135deg,{C['accent']},{C['accent2']});border-radius:10px;display:flex;align-items:center;justify-content:center;color:white;font-size:1.1rem;flex-shrink:0;box-shadow:0 4px 16px {C['glow_a']}}}
.sidebar-logo-text{{font-size:.78rem;font-weight:600;color:{C['text']};letter-spacing:-.01em;line-height:1.3}}
.sidebar-logo-sub{{font-size:.65rem;color:{C['muted']};font-weight:400}}
.matrix-header{{font-size:.65rem;font-weight:600;letter-spacing:.18em;text-transform:uppercase;color:{C['muted']};margin:1.25rem 0 .75rem 0;display:flex;align-items:center;gap:.5rem}}
.matrix-header::after{{content:'';flex:1;height:1px;background:{C['border']}}}
p,span,div,label,h1,h2,h3,h4,h5,h6{{color:{C['text']}}}
[data-testid="stMetric"]{{background:{C['glass']};border:1px solid {C['border']};border-radius:10px;padding:.6rem .75rem;backdrop-filter:blur(12px)}}
[data-testid="stMetricLabel"]>div,[data-testid="stMetricLabel"] p{{color:{C['muted']} !important;font-size:.65rem !important;font-weight:600 !important;text-transform:uppercase !important;letter-spacing:.12em !important}}
[data-testid="stMetricValue"]>div,[data-testid="stMetricValue"] p{{color:{C['text']} !important;font-family:'JetBrains Mono',monospace !important;font-size:1.3rem !important}}
[data-testid="stMetricDelta"]{{display:none}}
.stNumberInput input,.stTextInput input{{background:rgba(255,255,255,0.08) !important;color:#ffffff !important;border-color:{C['border']} !important;border-radius:10px !important;font-family:'JetBrains Mono',monospace !important; font-weight: 500 !important;}}
.stNumberInput label p,.stTextInput label p{{color:#ffffff !important}}
.stRadio label,.stRadio [data-testid="stMarkdownContainer"] p{{color:{C['text']} !important;font-size:.8rem !important}}
[data-testid="stFileUploader"] span,[data-testid="stFileUploader"] p,[data-testid="stFileUploader"] small{{color:{C['subtext']} !important}}
[data-testid="stCaptionContainer"] p{{color:{C['muted']} !important;font-size:.72rem !important}}
section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] span,section[data-testid="stSidebar"] label{{color:{C['text']} !important}}
.stDataFrame{{border:1px solid {C['border']} !important;border-radius:10px !important}}
.stDataFrame th{{background:{C['glass2']} !important;color:{C['text']} !important;font-size:.72rem !important}}
.stDataFrame td{{color:{C['text']} !important;font-size:.78rem !important}}
.stTabs [data-baseweb="tab-list"]{{background:transparent;border-bottom:1px solid {C['border']};gap:0;padding:0}}
.stTabs [data-baseweb="tab"]{{background:transparent;color:{C['subtext']};font-size:.8rem;font-weight:500;padding:.6rem 1.25rem;border:none;border-bottom:2px solid transparent;margin-bottom:-1px}}
.stTabs [aria-selected="true"]{{color:{C['text']} !important;border-bottom:2px solid {C['accent']} !important;background:transparent !important}}
button[data-baseweb="tab"] p,button[data-baseweb="tab"] span{{color:inherit !important}}
.stButton>button{{background:linear-gradient(135deg,{C['accent']},{C['accent2']}) !important;border:none !important;border-radius:10px !important;font-size:.8rem !important;font-weight:600 !important;color:white !important;box-shadow:0 4px 16px {C['glow_a']} !important}}
.stButton>button:hover{{opacity:.88;transform:translateY(-1px);transition:all .15s ease}}
.stButton>button[kind="secondary"]{{background:{C['glass2']} !important;border:1px solid {C['border2']} !important;box-shadow:none !important}}
hr{{border-color:{C['border']};margin:1rem 0}}
.stAlert{{border-radius:10px !important;font-size:.82rem !important}}
[data-testid="stAppViewBlockContainer"],[data-testid="stAppViewContainer"]{{opacity:1 !important;filter:none !important}}
</style>
"""
