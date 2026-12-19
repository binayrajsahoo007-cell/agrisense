"""theme.py - shared look for every AgriSense page.  Put this file in: src/theme.py
Fonts: Plus Jakarta Sans (headings) + DM Sans (body)."""
import streamlit as st

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;700;800&family=DM+Sans:wght@400;500;700&display=swap');
:root{--ink:#0B2E22;--canopy:#0B3D2E;--leaf:#19C37D;--lime:#C8F135;--sun:#FFD23F;--sky:#1FB5E8;--coral:#FF6B4A;--mint:#F2FBF5;}
html, body, [class*="css"], .stMarkdown, p, label, li {font-family:'DM Sans',sans-serif;color:var(--ink);}
h1,h2,h3,h4,[data-testid="stMetricValue"]{font-family:'Plus Jakarta Sans',sans-serif !important;color:var(--ink);letter-spacing:-.5px;}
h1{font-weight:800 !important;font-size:2.4rem !important;}
h2,h3{font-weight:700 !important;}
#MainMenu, footer{visibility:hidden;}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem;max-width:1200px;}

/* buttons and links */
.stButton>button, .stLinkButton a, [data-testid="stPageLink"] a{
  background:linear-gradient(135deg,#0B3D2E,#0F7A55);color:#fff !important;border:none;border-radius:14px;
  font-weight:700;padding:.6rem 1.2rem;box-shadow:0 6px 16px rgba(11,61,46,.25);}
.stButton>button:hover, .stLinkButton a:hover, [data-testid="stPageLink"] a:hover{
  background:linear-gradient(135deg,#19C37D,#C8F135);color:var(--ink) !important;}
.stButton>button p, .stLinkButton a p, [data-testid="stPageLink"] a p{color:inherit !important;font-weight:700;}
[data-testid="stPageLink"] a{justify-content:center;margin-top:12px;}

/* inputs */
.stTextInput input, .stNumberInput input, [data-baseweb="select"]>div{
  border:1.5px solid #BFE3CD !important;border-radius:12px !important;background:#fff;}

/* numbers, tables, notices */
[data-testid="stMetric"]{background:#fff;border-radius:18px;padding:14px 18px;box-shadow:0 4px 16px rgba(11,61,46,.09);}
[data-testid="stMetricValue"]{font-weight:800;}
[data-testid="stAlert"]{border-radius:16px;}
[data-testid="stDataFrame"]{border-radius:14px;overflow:hidden;box-shadow:0 4px 16px rgba(11,61,46,.08);}
[data-testid="stExpander"]{border:1px solid #CFE8D8;border-radius:16px;background:#fff;}
.stTabs [data-baseweb="tab"]{font-weight:700;font-size:1.05rem;}
.stTabs [data-baseweb="tab-highlight"]{background:var(--leaf);height:4px;}
.stProgress>div>div>div{background:linear-gradient(90deg,#19C37D,#C8F135);}

/* sidebar menu */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B3D2E,#0F7A55);}
[data-testid="stSidebar"] *{color:#E6FFF1 !important;}
[data-testid="stSidebarNav"] a{border-radius:12px;font-weight:700;}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:var(--lime);}
[data-testid="stSidebarNav"] a[aria-current="page"] *{color:var(--ink) !important;}
</style>
"""

HOME_CSS = """
<style>
.hero{position:relative;overflow:hidden;background:linear-gradient(125deg,#053D2E 0%,#0B8F5E 55%,#2DDC8E 100%);
  border-radius:32px;padding:42px 46px;color:#fff;display:grid;grid-template-columns:1.5fr auto;gap:24px;align-items:center;
  box-shadow:0 18px 40px rgba(11,143,94,.3);}
.hero::before{content:"";position:absolute;width:340px;height:340px;right:-80px;top:-130px;border-radius:50%;background:rgba(255,255,255,.10);}
.hero::after{content:"";position:absolute;width:230px;height:230px;left:-70px;bottom:-120px;border-radius:50%;background:rgba(200,241,53,.15);}
.hero > *{position:relative;z-index:1;}
.brand{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:4.4rem;line-height:1;letter-spacing:-2px;color:#fff;}
.brand span{color:var(--lime);}
.hero p{font-size:1.18rem;margin:12px 0 22px 0;color:#DFFBEA;max-width:450px;line-height:1.45;}
.chips{display:flex;flex-wrap:wrap;gap:10px;}
.chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.38);backdrop-filter:blur(6px);
  padding:9px 16px;border-radius:999px;font-weight:500;font-size:1rem;}
.chip b{color:#FFE066;}
.hero-art{flex:0 0 190px;}
.alert{margin:22px 0 4px 0;padding:14px 20px;border-radius:18px;font-weight:500;}
.alert.warn{background:#FFE9E6;color:#8A1F14;border:2px solid #FF5A4D;}
.alert.ok{background:#E3F8D0;color:#2C5A0E;border:2px solid #B6E83C;}
.sec{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:1.65rem;letter-spacing:-.5px;margin:36px 0 2px 0;color:var(--canopy);}
.secsub{margin:0 0 16px 0;font-size:1.02rem;color:#4B6B5C;}
.tile{position:relative;overflow:hidden;border-radius:26px;padding:22px 20px 20px 20px;min-height:190px;color:#fff;box-shadow:0 14px 28px var(--glow);}
.tile::after{content:"";position:absolute;right:-38px;top:-38px;width:135px;height:135px;border-radius:50%;background:rgba(255,255,255,.16);}
.tile .ic{position:relative;z-index:1;width:56px;height:56px;border-radius:18px;background:rgba(255,255,255,.26);
  display:flex;align-items:center;justify-content:center;font-size:1.9rem;margin-bottom:14px;}
.tile h3{position:relative;z-index:1;font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:1.3rem;margin:0 0 4px 0;color:inherit !important;}
.tile p{position:relative;z-index:1;margin:0;font-size:1rem;color:inherit;opacity:.95;}
.g-green{background:linear-gradient(135deg,#0B8F5E,#19C37D);--glow:rgba(25,195,125,.35);}
.g-blue{background:linear-gradient(135deg,#0B7FC4,#1FB5E8);--glow:rgba(31,181,232,.35);}
.g-sun{background:linear-gradient(135deg,#F59E0B,#FFD23F);color:#4A3200;--glow:rgba(245,158,11,.35);}
.g-coral{background:linear-gradient(135deg,#E5383B,#FF7A59);--glow:rgba(255,90,77,.35);}
.g-violet{background:linear-gradient(135deg,#6D28D9,#A78BFA);--glow:rgba(124,58,237,.33);}
.g-lime{background:linear-gradient(135deg,#65A30D,#C8F135);color:#27350A;--glow:rgba(132,204,22,.35);}
.stat{border-radius:22px;padding:18px 20px;}
.stat .n{font-family:'Plus Jakarta Sans',sans-serif;font-weight:800;font-size:2.1rem;line-height:1.1;}
.stat .l{font-size:.98rem;font-weight:500;opacity:.85;}
.s1{background:#D5F7E3;color:#0B5A3C;}.s2{background:#FFF0BF;color:#6B4C00;}
.s3{background:#FFDCD7;color:#8A1F14;}.s4{background:#D3F0FB;color:#0B5C7C;}
.scan{display:flex;align-items:center;gap:14px;background:#fff;border-radius:18px;padding:12px 16px;margin-bottom:10px;box-shadow:0 4px 14px rgba(11,61,46,.09);}
.scan .em{font-size:1.6rem;width:48px;height:48px;border-radius:14px;background:#DDF5E6;display:flex;align-items:center;justify-content:center;}
.scan .m{flex:1;} .scan .m b{display:block;font-size:1.05rem;} .scan .m span{font-size:.9rem;opacity:.7;}
.pill{padding:6px 14px;border-radius:999px;font-weight:700;font-size:.88rem;}
.p-low{background:#D5F7E3;color:#0B5A3C;}.p-mid{background:#FFF0BF;color:#6B4C00;}.p-high{background:#FFDCD7;color:#8A1F14;}
.badge{display:inline-block;background:#FFF0BF;color:#6B4C00;border-radius:999px;padding:3px 12px;font-size:.8rem;font-weight:700;margin-left:10px;vertical-align:middle;}
.tip{background:linear-gradient(120deg,#FFD23F,#C8F135);border-radius:26px;padding:22px 28px;color:#2B3A00;font-size:1.1rem;font-weight:500;box-shadow:0 12px 26px rgba(200,241,53,.35);}
@media (max-width:760px){.hero{grid-template-columns:1fr;padding:28px 22px;}.brand{font-size:3rem;}.hero-art{display:none;}}
</style>
"""


def apply_theme(home=False):
    """Call once, right after st.set_page_config(...), on every page."""
    st.markdown(BASE_CSS, unsafe_allow_html=True)
    if home:
        st.markdown(HOME_CSS, unsafe_allow_html=True)
