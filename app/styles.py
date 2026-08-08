from __future__ import annotations


def global_css() -> str:
    return r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --bg: #07120f;
  --panel: rgba(16, 34, 29, .82);
  --panel-2: rgba(21, 44, 37, .72);
  --line: rgba(168, 255, 207, .13);
  --text: #f2fff8;
  --muted: #9db8ab;
  --lime: #b6f36b;
  --mint: #54e6b0;
  --cyan: #57d7e8;
  --amber: #ffc96b;
  --rose: #ff7d8e;
}

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp {
  background:
    radial-gradient(circle at 12% 10%, rgba(61, 167, 114, .19), transparent 34%),
    radial-gradient(circle at 86% 7%, rgba(66, 190, 205, .12), transparent 30%),
    linear-gradient(180deg, #07120f 0%, #081611 44%, #06100d 100%);
  color: var(--text);
}
[data-testid="stHeader"] { background: rgba(7,18,15,.72); backdrop-filter: blur(16px); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #081713, #06100d); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] * { color: #dff7ea; }
.block-container { max-width: 1500px; padding-top: 1.1rem; padding-bottom: 3rem; }

#MainMenu, footer { visibility: hidden; }

.bf-topbar { display:flex; align-items:center; justify-content:space-between; margin-bottom:1rem; }
.bf-brand { display:flex; align-items:center; gap:.8rem; }
.bf-mark { width:42px; height:42px; border-radius:14px; display:grid; place-items:center;
  background:linear-gradient(145deg, rgba(182,243,107,.18), rgba(84,230,176,.08)); border:1px solid rgba(182,243,107,.28);
  box-shadow: inset 0 0 24px rgba(182,243,107,.06), 0 8px 30px rgba(0,0,0,.22); }
.bf-mark svg { width:27px; height:27px; }
.bf-title { font-family:'Manrope'; font-weight:800; font-size:1.05rem; letter-spacing:-.02em; }
.bf-subtitle { font-size:.72rem; color:var(--muted); margin-top:-1px; }
.bf-live { display:inline-flex; gap:.45rem; align-items:center; color:#bfe6d1; background:rgba(84,230,176,.08); border:1px solid rgba(84,230,176,.18); padding:.42rem .72rem; border-radius:999px; font-size:.74rem; }
.bf-dot { width:7px; height:7px; background:var(--mint); border-radius:999px; box-shadow:0 0 12px rgba(84,230,176,.9); }

.bf-hero { position:relative; overflow:hidden; border:1px solid var(--line); border-radius:28px; padding:2.2rem 2.4rem; margin:.4rem 0 1.35rem;
  background:linear-gradient(122deg, rgba(14,39,31,.92), rgba(9,26,23,.74) 55%, rgba(9,32,35,.78));
  box-shadow:0 24px 75px rgba(0,0,0,.30); }
.bf-hero:after { content:''; position:absolute; right:-60px; top:-90px; width:340px; height:340px; border-radius:50%; border:1px solid rgba(182,243,107,.12); box-shadow:0 0 0 45px rgba(182,243,107,.03), 0 0 0 95px rgba(87,215,232,.025); }
.bf-eyebrow { color:var(--lime); text-transform:uppercase; letter-spacing:.16em; font-size:.70rem; font-weight:700; margin-bottom:.7rem; }
.bf-hero h1 { font-family:'Manrope'; font-size:clamp(2.15rem, 4vw, 4.1rem); line-height:.98; margin:0; color:#f6fff9; max-width:920px; letter-spacing:-.055em; }
.bf-hero p { max-width:760px; color:#b9d4c6; font-size:1rem; line-height:1.65; margin:1rem 0 0; }
.bf-kicker { display:inline-flex; margin-top:1.15rem; gap:.55rem; align-items:center; font-size:.76rem; color:#d8f4e4; padding:.45rem .78rem; border-radius:999px; border:1px solid rgba(182,243,107,.18); background:rgba(182,243,107,.05); }

.bf-card { border:1px solid var(--line); background:linear-gradient(180deg, rgba(18,40,33,.82), rgba(9,24,20,.88)); border-radius:20px; padding:1.05rem 1.1rem; box-shadow:0 14px 35px rgba(0,0,0,.16); }
.bf-metric { min-height:132px; }
.bf-metric-label { color:#91ad9f; font-size:.72rem; text-transform:uppercase; letter-spacing:.10em; font-weight:700; }
.bf-metric-value { font-family:'Manrope'; color:#f5fff8; font-size:2.05rem; font-weight:800; margin:.34rem 0 .18rem; letter-spacing:-.04em; }
.bf-metric-foot { color:#9db8ab; font-size:.76rem; }
.bf-accent { color:var(--lime); }

.bf-section-title { font-family:'Manrope'; color:#f2fff8; font-size:1.22rem; font-weight:800; letter-spacing:-.02em; margin:.3rem 0 .18rem; }
.bf-section-sub { color:#8ea99b; font-size:.82rem; margin-bottom:.8rem; }

.bf-signal { border:1px solid var(--line); border-radius:18px; padding:.92rem 1rem; margin:.48rem 0; background:rgba(13,31,26,.72); }
.bf-signal-row { display:flex; justify-content:space-between; gap:1rem; align-items:center; }
.bf-species { font-family:'Manrope'; font-weight:700; color:#f0fff6; font-size:.94rem; }
.bf-latin { color:#83a596; font-size:.74rem; font-style:italic; }
.bf-score { font-family:'Manrope'; font-size:1.2rem; font-weight:800; color:var(--lime); }
.bf-chip { display:inline-flex; padding:.22rem .5rem; border-radius:999px; font-size:.66rem; font-weight:700; letter-spacing:.04em; text-transform:uppercase; margin-left:.4rem; }
.chip-exceptional { background:rgba(255,125,142,.12); color:#ff9aaa; border:1px solid rgba(255,125,142,.22); }
.chip-high { background:rgba(255,201,107,.10); color:#ffd58b; border:1px solid rgba(255,201,107,.20); }
.chip-emerging { background:rgba(87,215,232,.10); color:#7fe7f4; border:1px solid rgba(87,215,232,.20); }
.chip-watch { background:rgba(182,243,107,.09); color:#c9f98f; border:1px solid rgba(182,243,107,.18); }

.bf-callout { border:1px solid rgba(87,215,232,.16); background:rgba(87,215,232,.055); border-radius:17px; padding:.85rem 1rem; color:#b9d8dc; font-size:.82rem; line-height:1.55; }
.bf-callout strong { color:#dcfaff; }
.bf-warning { border-color:rgba(255,201,107,.18); background:rgba(255,201,107,.055); color:#e9d6ae; }

.bf-agent { border:1px solid rgba(182,243,107,.16); background:linear-gradient(145deg,rgba(20,52,39,.75),rgba(10,27,24,.86)); border-radius:22px; padding:1.2rem; }
.bf-agent-label { color:var(--lime); font-weight:700; font-size:.72rem; letter-spacing:.1em; text-transform:uppercase; }
.bf-prompt { margin-top:.7rem; border-radius:14px; padding:.75rem .85rem; background:#07130f; border:1px solid rgba(255,255,255,.07); color:#cfe6da; font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:.78rem; }

.stButton > button { border-radius:12px !important; border:1px solid rgba(182,243,107,.25) !important; background:linear-gradient(135deg,#b6f36b,#62e9a7) !important; color:#08130f !important; font-weight:800 !important; box-shadow:0 8px 22px rgba(109,224,137,.12); }
.stButton > button:hover { filter:brightness(1.06); transform:translateY(-1px); }
.stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
  background:rgba(10,27,22,.9) !important; border-color:rgba(168,255,207,.15) !important; color:#eefdf4 !important; border-radius:12px !important;
}
[data-testid="stMetric"] { background:rgba(13,31,26,.62); border:1px solid var(--line); padding:.8rem .95rem; border-radius:16px; }
[data-testid="stMetricValue"] { color:#f5fff8; font-family:'Manrope'; }
[data-testid="stMetricLabel"] { color:#8ea99b; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:15px; overflow:hidden; }
hr { border-color:var(--line) !important; }

.bf-footer { margin-top:2rem; padding-top:1.1rem; border-top:1px solid var(--line); display:flex; justify-content:space-between; gap:1rem; flex-wrap:wrap; color:#708c7d; font-size:.72rem; }
</style>
"""


def logo_svg() -> str:
    return """
<svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="BiotaFlux">
  <path d="M15 42C26 41 35 35 40 21C47 29 49 41 43 49C36 58 22 54 15 42Z" stroke="#B6F36B" stroke-width="3" stroke-linejoin="round"/>
  <path d="M20 44C28 40 34 34 39 23" stroke="#54E6B0" stroke-width="3" stroke-linecap="round"/>
  <path d="M42 17C46 14 51 14 54 16" stroke="#57D7E8" stroke-width="3" stroke-linecap="round"/>
  <circle cx="54" cy="16" r="3" fill="#57D7E8"/>
</svg>
"""
