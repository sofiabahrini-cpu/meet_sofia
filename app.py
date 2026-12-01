"""
Du tatami à la piste — Soufia Bahrini
Un circuit interactif de 8 stations (Streamlit). Mobile d'abord : on scanne, on roule.
"""

import base64
import datetime as dt
from collections import deque

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Du tatami à la piste · Soufia Bahrini",
    page_icon="🏁",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ═════════════════════════════════════════════════════════════
# Données
# ═════════════════════════════════════════════════════════════
EMAIL = "sofiabahrini@gmail.com"
PHONE = "+216 97 864 648"

STATIONS = [
    ("tatami", "🥋", "Le tatami", "Ce que le combat m’a appris"),
    ("stands", "🛠️", "Les stands", "Trois expériences, un projet : AquaTrack"),
    ("garage", "⚙️", "Le garage", "Mon équipement technique"),
    ("paddock", "🧠", "Le paddock", "Qui je suis, télémétrie à l’appui"),
    ("ecu", "🎛️", "Banc d’essai", "Règle un PID, comme dans mon Mini-ECU"),
    ("cap", "🗺️", "Le cap 2031", "Trajectoire, écart à combler, priorités"),
    ("plan", "📅", "Plan de course", "Décembre 2026 → juillet 2027"),
    ("arrivee", "🏁", "L’arrivée", "Le mot de la fin et comment me joindre"),
]
IDS = ["home"] + [s[0] for s in STATIONS]
META = {s[0]: s for s in STATIONS}


# ═════════════════════════════════════════════════════════════
# Style
# ═════════════════════════════════════════════════════════════
def start_light_keyframes():
    out = []
    for i in range(5):
        on = (0.5 + 0.5 * i) / 4.2 * 100
        off = 3.4 / 4.2 * 100
        out.append(
            f"@keyframes lamp{i}{{0%,{on - 0.1:.1f}%{{background:#2b1014;box-shadow:none}}"
            f"{on:.1f}%,{off:.1f}%{{background:#ff2a2a;box-shadow:0 0 14px 3px rgba(255,42,42,.65)}}"
            f"{off + 0.1:.1f}%,100%{{background:#2b1014;box-shadow:none}}}}"
        )
    return "".join(out)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=DM+Sans:wght@400;500;700&display=swap');
:root{--ink:#0a1428;--panel:#101e3a;--line:#223457;--blue:#4c8dff;--sky:#8fc0ff;--amber:#ffb020;--red:#ff2a2a;--txt:#e8eefb;--mute:#9db0cf}
html,body,[data-testid="stAppViewContainer"],.stApp{font-family:'DM Sans',sans-serif;color:var(--txt)}
.stApp{background:radial-gradient(1200px 500px at 50% -10%,#16315f 0%,var(--ink) 55%,#070d1c 100%)}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],.stDeployButton{display:none!important}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:560px;padding:1.2rem 1.1rem 4rem}
h1,h2,h3,h4{font-family:'Chakra Petch',sans-serif!important;letter-spacing:.2px;color:var(--txt)!important}
p,li{line-height:1.6}
.mute{color:var(--mute)}
.kerb{height:10px;border-radius:2px;margin:1.1rem 0;background:repeating-linear-gradient(90deg,var(--red) 0 18px,#f4f6fb 18px 36px)}
.kerb.thin{height:5px;margin:.8rem 0}
/* Hero */
.lights{display:flex;gap:10px;justify-content:center;margin:.4rem 0 .2rem}
.lights span{width:30px;height:30px;border-radius:50%;background:#2b1014;border:2px solid #3a1a20}
.go{text-align:center;font-family:'Chakra Petch';font-weight:700;font-size:.95rem;color:#2bd46b;opacity:0;animation:goin .4s 3.5s forwards}
@keyframes goin{to{opacity:1}}
.hero h1{font-size:2.6rem;line-height:1.05;margin:.6rem 0 .3rem;text-align:center}
.hero p{text-align:center;color:var(--mute);margin:0 auto;max-width:34ch}
.track{width:100%;display:block;margin:.4rem 0}
/* Station header */
.sthead{display:flex;gap:.8rem;align-items:center;margin:.2rem 0 .2rem}
.sthead .ic{font-size:2.2rem}
.sthead h2{margin:0;font-size:1.7rem}
.sthead .sub{color:var(--mute);font-size:.92rem}
.segs{display:flex;gap:4px;margin:.5rem 0 .2rem}
.segs i{flex:1;height:4px;border-radius:2px;background:var(--line)}
.segs i.v{background:var(--amber)}
.segs i.c{background:var(--blue)}
/* Blocks */
.blk{border-left:4px solid var(--blue);padding:.2rem 0 .2rem .9rem;margin:.9rem 0}
.blk.amber{border-left-color:var(--amber)}
.blk h4{margin:0 0 .2rem;font-size:1.02rem}
.blk p{margin:0;color:#cfdaf1}
.pair{display:flex;flex-wrap:wrap;gap:.7rem;margin:.6rem 0}
.pair>div{flex:1 1 220px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:.8rem .95rem}
.pair .t{font-family:'Chakra Petch';font-weight:600;font-size:.92rem;color:var(--sky);margin-bottom:.25rem}
.pair .p .t{color:var(--amber)}
.chips{display:flex;flex-wrap:wrap;gap:.4rem;margin:.5rem 0}
.chip{border:1px solid var(--line);background:var(--panel);border-radius:99px;padding:.22rem .7rem;font-size:.84rem;color:#d7e3fb}
.chip.have{border-color:#2bd46b;color:#9cf2bd}
.chip.miss{border-color:var(--amber);color:#ffd88a;border-style:dashed}
.chip.on{background:var(--blue);border-color:var(--blue);color:#fff;font-weight:700}
.chain{display:flex;align-items:center;gap:.35rem;margin:.7rem 0;flex-wrap:wrap}
.node{padding:.45rem .7rem;border-radius:8px;border:1px solid var(--line);background:var(--panel);font-size:.84rem;font-weight:500;color:var(--mute)}
.node.on{border-color:var(--amber);color:#fff;background:#2a2410}
.arrow{color:var(--line)}
.belts{display:flex;gap:6px;align-items:center;margin:.6rem 0}
.belts i{display:block;width:34px;height:10px;border-radius:2px}
.cols3{display:flex;flex-wrap:wrap;gap:.7rem}
.cols3>div{flex:1 1 150px}
.cols3 h4{font-size:.95rem;margin:0 0 .3rem}
.quote{font-family:'Chakra Petch';font-size:1.35rem;line-height:1.35;margin:1rem 0}
.quote em{color:var(--amber);font-style:normal}
/* Widgets */
.stButton>button,.stLinkButton>a{width:100%;border-radius:10px;font-weight:600;border:1px solid var(--line);background:var(--panel);color:var(--txt);min-height:2.7rem;text-align:left;padding:.45rem .8rem}
.stButton>button:hover,.stLinkButton>a:hover{border-color:var(--blue);color:#fff}
.stButton>button[kind="primary"]{background:linear-gradient(135deg,#2f6fe0,#1d4fb3);border-color:#4c8dff;text-align:center}
.stLinkButton>a{justify-content:center;text-align:center}
[data-testid="stMetricValue"]{font-family:'Chakra Petch';color:var(--amber)}
[data-testid="stPills"] button{border-radius:99px}
details{border:1px solid var(--line)!important;border-radius:10px!important;background:var(--panel)}
@media (prefers-reduced-motion:reduce){.lights span,.go{animation:none!important}.go{opacity:1}}
""" + start_light_keyframes() + "".join(
    f".lights span:nth-child({i + 1}){{animation:lamp{i} 4.2s linear forwards}}" for i in range(5)
) + "</style>"
st.markdown(CSS, unsafe_allow_html=True)


# ═════════════════════════════════════════════════════════════
# État & navigation
# ═════════════════════════════════════════════════════════════
if "s" not in st.session_state:
    q = st.query_params.get("s", "home")
    st.session_state.s = q if q in IDS else "home"
    st.session_state.visited = set()
    st.session_state.scroll = False


def go(target: str):
    st.session_state.s = target
    st.session_state.scroll = True
    st.query_params["s"] = target


cur = st.session_state.s
if cur != "home":
    st.session_state.visited.add(cur)
visited = st.session_state.visited


def next_station(after: str = "home"):
    order = [s[0] for s in STATIONS]
    if after in order:
        i = order.index(after)
        return order[(i + 1) % len(order)]
    todo = [s for s in order if s not in visited]
    return todo[0] if todo else order[0]


def html(s: str):
    st.markdown(s.replace("\n", ""), unsafe_allow_html=True)


def chips(items, kind=""):
    return '<div class="chips">' + "".join(f'<span class="chip {kind}">{i}</span>' for i in items) + "</div>"


def block(title, text, amber=False):
    html(f'<div class="blk {"amber" if amber else ""}"><h4>{title}</h4><p>{text}</p></div>')


def header(sid):
    _, ic, title, sub = META[sid]
    idx = [s[0] for s in STATIONS].index(sid)
    st.button("← Retour au circuit", key="top_home", on_click=go, args=("home",))
    segs = "".join(
        f'<i class="{"c" if s[0] == sid else ("v" if s[0] in visited else "")}"></i>' for s in STATIONS
    )
    html(
        f'<div class="sthead"><div class="ic">{ic}</div><div><h2>{title}</h2>'
        f'<div class="sub">Station {idx + 1} sur {len(STATIONS)} · {sub}</div></div></div>'
        f'<div class="segs">{segs}</div>'
    )


def footer_nav(sid):
    html('<div class="kerb thin"></div>')
    n = next_station(sid)
    if sid == "arrivee":
        return
    st.button(
        f"Station suivante : {META[n][1]} {META[n][2]}",
        key="next_btn", type="primary", on_click=go, args=(n,),
    )


# ═════════════════════════════════════════════════════════════
# Circuit (SVG) pour l'accueil
# ═════════════════════════════════════════════════════════════
def track_svg(current_visited, active):
    P = [(55, 150), (75, 75), (145, 40), (215, 80), (285, 45), (335, 115), (270, 185), (150, 195)]
    n = len(P)
    d = f"M{P[0][0]},{P[0][1]} "
    for i in range(n):
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]},{p2[1]} "
    d += "Z"
    dots = ""
    for i, ((x, y), st_) in enumerate(zip(P, STATIONS)):
        sid = st_[0]
        if sid in current_visited:
            fill, stroke, tc = "#ffb020", "#ffd88a", "#0a1428"
        else:
            fill, stroke, tc = "#101e3a", "#4c8dff", "#8fc0ff"
        ring = ""
        if sid == active:
            ring = (f'<circle cx="{x}" cy="{y}" r="15" fill="none" stroke="#ff2a2a" stroke-width="2">'
                    f'<animate attributeName="r" values="15;24;15" dur="1.6s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="1;0;1" dur="1.6s" repeatCount="indefinite"/></circle>')
        dots += (f'{ring}<circle cx="{x}" cy="{y}" r="14" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
                 f'<text x="{x}" y="{y + 5}" text-anchor="middle" font-family="sans-serif" font-weight="700" '
                 f'font-size="14" fill="{tc}">{i + 1}</text>')
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 390 235" width="390" height="235">'
        f'<path d="{d}" fill="none" stroke="#18284a" stroke-width="26" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="#f4f6fb" stroke-opacity=".9" stroke-width="30" stroke-dasharray="1 0" opacity="0"/>'
        f'<path d="{d}" fill="none" stroke="#ff2a2a" stroke-width="30" stroke-dasharray="14 14" opacity=".35"/>'
        f'<path d="{d}" fill="none" stroke="#18284a" stroke-width="24" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="#4c8dff" stroke-opacity=".55" stroke-width="2" stroke-dasharray="6 8"/>'
        '<text x="195" y="118" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="15" fill="#e8eefb">Du tatami</text>'
        '<text x="195" y="138" text-anchor="middle" font-family="sans-serif" font-weight="700" font-size="15" fill="#ffb020">à la piste</text>'
        f"{dots}</svg>"
    )
    return base64.b64encode(svg.encode()).decode()


# ═════════════════════════════════════════════════════════════
# Pages
# ═════════════════════════════════════════════════════════════
def page_home():
    html(
        '<div class="hero"><div class="lights"><span></span><span></span><span></span><span></span><span></span></div>'
        '<div class="go">GO</div>'
        '<h1>Du tatami<br>à la piste</h1>'
        '<p>Soufia Bahrini, élève ingénieure en technologies avancées à l’ENSTAB. '
        'Huit stations, environ cinq minutes. Navigue dans l’ordre que tu veux.</p></div>'
    )
    html('<div class="kerb"></div>')
    n = len(visited)
    html(f'<img class="track" src="data:image/svg+xml;base64,{track_svg(visited, None)}">')
    if n == 0:
        label = "Prendre le départ"
    elif n < len(STATIONS):
        label = f"Reprendre le tour ({n}/{len(STATIONS)} stations vues)"
    else:
        label = "Refaire un tour"
    tgt = next_station("home")
    if n < len(STATIONS):
        tgt = [s[0] for s in STATIONS if s[0] not in visited][0]
    st.button(label, type="primary", key="start", on_click=go, args=(tgt,))
    st.write("")
    cols = st.columns(2)
    for i, (sid, ic, title, sub) in enumerate(STATIONS):
        with cols[i % 2]:
            mark = "✓ " if sid in visited else ""
            st.button(f"{i + 1}. {ic} {title} {mark}", key=f"hub_{sid}", help=sub, on_click=go, args=(sid,))
    with st.expander("Pressé ? L’essentiel en 30 secondes"):
        st.markdown(
            "- **Qui :** ceinture noire et championne nationale de taekwondo, en dernière année d’électronique avancée et nanotechnologies.\n"
            "- **Où elle va :** ingénieure Controls / Electronics en sport automobile, la Formule 1 en ligne de mire d’ici 2031.\n"
            "- **Ce qu’elle sait déjà faire :** embarqué (STM32, ESP32), boucle fermée, MATLAB, Python, FPGA.\n"
            "- **Ce qu’elle comble en ce moment :** Simulink, bus CAN, tests SIL, via un projet « Mini-ECU » jusqu’en juin 2027.\n"
            "- **Ce qu’elle assume :** déléguer et travailler en équipe technique, c’est son prochain entraînement."
        )
    html('<div class="mute" style="text-align:center;font-size:.8rem;margin-top:1.4rem">ENSTAB · Bilan personnel et projet professionnel · 1er décembre 2026</div>')


def page_tatami():
    header("tatami")
    html(
        '<p>À l’adolescence, j’ai remporté des championnats nationaux de taekwondo. Je suis ceinture noire. '
        'Choisis une qualité du combat et regarde où elle me sert aujourd’hui.</p>'
    )
    Q = {
        "🧊 Pression": ("Mes compétitions de taekwondo", "Garder la tête froide un jour de course",
                        "Quand tout se joue en quelques secondes, le calme est une compétence qu’on entraîne."),
        "🔥 Discipline": ("Mon parcours vers la ceinture noire", "Tenir des délais serrés avec rigueur",
                          "Un titre se prépare un entraînement après l’autre. Un diplôme aussi."),
        "⚡ Décision": ("Le combat : lire, choisir, agir", "Réagir à une anomalie pendant les essais",
                        "Même boucle : observer, trancher, exécuter, puis recommencer."),
    }
    pick = st.pills("Qualité", list(Q), default=list(Q)[0], label_visibility="collapsed", key="q_pills") or list(Q)[0]
    a, b, c = Q[pick]
    html(
        f'<div class="pair"><div><div class="t">Sur le tatami</div>{a}</div>'
        f'<div class="p"><div class="t">Sur la piste</div>{b}</div></div>'
        f'<p class="mute">{c}</p>'
    )
    if pick.endswith("Décision"):
        html('<div class="chain"><span class="node on">Lire</span><span class="arrow">▸</span>'
             '<span class="node on">Choisir</span><span class="arrow">▸</span><span class="node on">Agir</span></div>')
    html('<div class="kerb thin"></div>')
    html(
        '<div class="belts"><i style="background:#f4f6fb"></i><i style="background:#f2c94c"></i>'
        '<i style="background:#2bd46b"></i><i style="background:#4c8dff"></i><i style="background:#e24b4b"></i>'
        '<i style="background:#05070d;border:1px solid #6b7a99"></i><i style="background:linear-gradient(90deg,#ffb020,#ffd88a)"></i></div>'
    )
    html('<p><strong>Ceinture noire, obtenue.</strong> La suivante se gagne en équipe : c’est ce que je veux apprendre sur la piste.</p>')
    footer_nav("tatami")


def page_stands():
    header("stands")
    EXP = {
        "Safran Seats": ("Été 2025 · Safran Seats Tunisie", "Outils web dans une démarche Lean",
                         "Estimer et planifier les temps d’assemblage, ordonnancer les impressions 3D, "
                         "générer automatiquement un catalogue numérique.",
                         "J’en ai retenu la rigueur industrielle et le réflexe d’améliorer ce qui existe.",
                         ["Lean", "Planification", "Impression 3D", "Catalogue automatique"]),
        "ELECTRONIX": ("2025 – 2026 · Club ELECTRONIX-ENSTAB", "Responsable commerciale",
                       "Relations extérieures, partenariats et soutien aux projets de robotique.",
                       "C’est là que je travaille ma communication et mon esprit d’équipe.",
                       ["Partenariats", "Communication", "Robotique"]),
        "CERTE – LaDVEN": ("Été 2026 · CERTE – LaDVEN", "AquaTrack, du capteur à l’écran",
                           "J’y ai conçu AquaTrack et traversé toute la chaîne : mesure, fusion, régulation, supervision.",
                           "Zoom juste en dessous.",
                           ["ESP32", "6 capteurs", "OpenCV", "FastAPI", "React", "MySQL"]),
    }
    pick = st.pills("Expérience", list(EXP), default="CERTE – LaDVEN", label_visibility="collapsed", key="exp") or "CERTE – LaDVEN"
    when, title, what, learn, tags = EXP[pick]
    html(f'<div class="mute" style="font-size:.88rem">{when}</div>')
    block(title, what)
    html(f'<p class="mute">{learn}</p>' + chips(tags))

    html('<div class="kerb thin"></div>')
    st.markdown("#### Zoom sur AquaTrack")
    st.caption("Fais glisser pour suivre le signal.")
    steps = {
        "Mesure": ("6 capteurs", "Les mesures du système, point de départ de la chaîne."),
        "Fusion": ("ESP32 distribués", "Les cartes collectent les capteurs et fusionnent les données."),
        "Régulation": ("Dosage automatique", "Une boucle fermée pilotée par vision (OpenCV) corrige le dosage."),
        "Supervision": ("FastAPI · React · MySQL", "L’écran : on voit, on stocke, on pilote."),
    }
    k = st.select_slider("Étape", options=list(steps), value="Mesure", label_visibility="collapsed", key="aq")
    nodes = []
    for name, (lab, _) in steps.items():
        nodes.append(f'<span class="node {"on" if name == k else ""}">{lab}</span>')
    html('<div class="chain">' + '<span class="arrow">▸</span>'.join(nodes) + "</div>")
    block(steps[k][0], steps[k][1], amber=True)
    footer_nav("stands")


def page_garage():
    header("garage")
    D = {
        "Embarqué": (["STM32", "ESP32", "Raspberry Pi", "Linux embarqué", "C/C++", "RFID"],
                     "AquaTrack ; IoT pour l’audit énergétique"),
        "Capteurs & contrôle": (["Fusion de données", "Traitement du signal", "Boucle fermée"],
                                "AquaTrack : 6 capteurs et dosage automatique"),
        "FPGA": (["Verilog", "VHDL", "Bus AXI", "ZedBoard (Zynq-7000)", "DDR3"],
                 "Pont mémoire AXI entre DUT et RAM/DDR3"),
        "IA embarquée": (["Séries temporelles", "LSTM", "TensorFlow Lite"],
                         "RUL sur NASA C-MAPSS, avec Streamlit"),
        "Logiciel": (["Python", "Java", "Git", "FastAPI", "React", "OpenCV", "Streamlit"],
                     "Outils Safran ; traducteur IA"),
        "Conception": (["MATLAB", "LabVIEW", "Proteus", "Microwind", "COMSOL", "CATIA"],
                       "MATLAB Onramp (avril 2025)"),
    }
    st.write("Choisis un domaine :")
    pick = st.pills("Domaine", list(D), default="Embarqué", label_visibility="collapsed", key="dom") or "Embarqué"
    tools, where = D[pick]
    html(chips(tools, "have"))
    block("Où je l’ai mis en pratique", where)
    html('<div class="kerb thin"></div>')
    html(
        '<div class="cols3"><div><h4>Langues</h4><p class="mute">Arabe (maternelle)<br>Français et anglais (courants)<br>Espagnol (A1)</p></div>'
        '<div><h4>Certification</h4><p class="mute">Hashgraph Developer Course (avril 2025)</p></div></div>'
    )
    block("Ce qui me manque encore", "Simulink, bus CAN, tests SIL/HIL. C’est exactement ce que le banc d’essai et le Mini-ECU vont combler.", amber=True)
    st.button("Essayer le banc d’essai", key="to_ecu", on_click=go, args=("ecu",))
    footer_nav("garage")


def page_paddock():
    header("paddock")
    html('<p>Analytique et réfléchie. Le test de Gardner le montre assez nettement : logique, connaissance de moi-même, vision dans l’espace et corps forment mon socle. La relation aux autres vient plus loin, et c’est là que je peux le plus progresser.</p>')
    g = pd.DataFrame(
        {
            "Intelligence": ["Logique-math.", "Intrapersonnelle", "Visuo-spatiale", "Kinesthésique", "Verbale",
                             "Interpersonnelle", "Naturaliste", "Musicale"],
            "Score": [4.8, 4.5, 4.2, 4.0, 3.7, 3.2, 3.0, 2.3],
        }
    )
    g["Rôle"] = ["Socle"] * 4 + ["Autre"] * 2 + ["Autre"] * 2
    g.loc[g.Intelligence == "Interpersonnelle", "Rôle"] = "Axe de progrès"
    bars = alt.Chart(g).mark_bar(cornerRadiusEnd=4, height=16).encode(
        y=alt.Y("Intelligence:N", sort=list(g.Intelligence), title=None, axis=alt.Axis(labelLimit=140)),
        x=alt.X("Score:Q", scale=alt.Scale(domain=[0, 5]), title="Test de Gardner (sur 5)"),
        color=alt.Color("Rôle:N", scale=alt.Scale(domain=["Socle", "Axe de progrès", "Autre"],
                                                   range=["#4c8dff", "#ffb020", "#3a4d73"]),
                        legend=alt.Legend(orient="bottom", title=None)),
    )
    txt = bars.mark_text(align="left", dx=5, color="#e8eefb").encode(text=alt.Text("Score:Q", format=".1f"))
    st.altair_chart((bars + txt).properties(height=250).configure_view(strokeWidth=0))
    html('<div class="chips"><span class="chip on">MBTI : INTJ</span><span class="chip on">Couleur dominante : bleu</span></div>')
    block("Ce que ça donne", "J’aime anticiper, structurer, optimiser. Méthodique, fiable, attachée à la précision, à l’aise avec les problèmes complexes.")
    block("Le revers", "Je travaille trop seule, je délègue difficilement, et ma communication peut sembler trop directe ou trop réservée.", amber=True)
    block("Ce que je veux construire", "Un leadership collaboratif, à côté de ma rigueur. Ce qui me motive : des responsabilités claires, de la liberté dans ma méthode, et mener mes projets jusqu’au bout.")
    html('<div class="kerb thin"></div>')
    st.markdown("#### Mon portrait chinois")
    P = {
        "🔵 Couleur": ("Le bleu", "fiable, organisée, précise"),
        "🦉 Animal": ("Une chouette", "j’observe et je prends du recul"),
        "🧭 Objet": ("Une boussole", "je veux savoir où avancer"),
        "🔌 Composant": ("Un transistor", "discret, à la base de systèmes complexes"),
        "♟️ Jeu": ("Les échecs", "anticiper, construire une stratégie"),
        "✏️ Verbe": ("Concevoir", "faire d’une idée une solution structurée"),
    }
    pick = st.pills("Portrait", list(P), default="🧭 Objet", label_visibility="collapsed", key="pc") or "🧭 Objet"
    block(P[pick][0], P[pick][1])
    footer_nav("paddock")


def simulate(kp, ki, kd, delay, disturb):
    dt_, T, tau = 0.005, 4.0, 0.4
    n = int(T / dt_)
    buf = deque([0.0] * max(1, int(delay / dt_)), maxlen=max(1, int(delay / dt_)))
    y = integ = prev = 0.0
    t_arr, y_arr, u_arr = [], [], []
    for k in range(n):
        t = k * dt_
        r = 1.0 if t >= 0.2 else 0.0
        e = r - y
        d = -(y - prev) / dt_ if k else 0.0
        u_raw = kp * e + ki * integ + kd * d
        u = min(max(u_raw, 0.0), 3.0)
        if u == u_raw:
            integ += e * dt_
        prev = y
        buf.append(u)
        u_del = buf[0]
        load = -0.3 if (disturb and t >= 2.0) else 0.0
        y += dt_ * (-y + u_del + load) / tau
        t_arr.append(t); y_arr.append(y); u_arr.append(u)
    t_arr, y_arr, u_arr = map(np.array, (t_arr, y_arr, u_arr))
    sse = abs(1.0 - y_arr[t_arr >= 3.5].mean()) * 100
    over = max(0.0, (y_arr.max() - 1.0) * 100)
    try:
        t10 = t_arr[np.argmax(y_arr >= 0.1)] ; t90 = t_arr[np.argmax(y_arr >= 0.9)]
        rise = t90 - t10 if (y_arr >= 0.9).any() else None
    except Exception:
        rise = None
    unstable = bool(np.abs(y_arr).max() > 5 or np.isnan(y_arr).any())
    return t_arr, y_arr, u_arr, sse, over, rise, unstable


def set_preset(kp, ki, kd):
    st.session_state.kp, st.session_state.ki, st.session_state.kd = kp, ki, kd


def page_ecu():
    header("ecu")
    html(
        '<p>Mon projet « Mini-ECU » vise un moteur piloté sur STM32, modélisé sous Simulink, testé en SIL et régulé en PID. '
        'Voici le principe en version jouable : le moteur doit atteindre la consigne et la tenir, même quand une charge arrive.</p>'
        '<p class="mute" style="font-size:.88rem">Modèle simplifié pour la démonstration, pas le code du projet.</p>'
    )
    for k, v in (("kp", 2.0), ("ki", 0.0), ("kd", 0.0)):
        st.session_state.setdefault(k, v)
    c1, c2, c3 = st.columns(3)
    c1.button("P seul", key="p1", on_click=set_preset, args=(2.0, 0.0, 0.0))
    c2.button("PI", key="p2", on_click=set_preset, args=(2.5, 4.0, 0.0))
    c3.button("PID", key="p3", on_click=set_preset, args=(3.0, 5.0, 0.08))
    kp = st.slider("Kp : réagit à l’écart", 0.0, 10.0, step=0.1, key="kp")
    ki = st.slider("Ki : élimine l’écart résiduel", 0.0, 15.0, step=0.1, key="ki")
    kd = st.slider("Kd : amortit les dépassements", 0.0, 0.5, step=0.01, key="kd")
    c1, c2 = st.columns(2)
    disturb = c1.toggle("Charge à t = 2 s", value=True)
    delay = c2.select_slider("Retard capteur", options=[0.0, 0.02, 0.05, 0.1], value=0.05, format_func=lambda x: f"{int(x * 1000)} ms")

    t, y, u, sse, over, rise, unstable = simulate(kp, ki, kd, delay, disturb)
    df = pd.concat([
        pd.DataFrame({"t": t, "v": np.where(t >= 0.2, 1.0, 0.0), "Signal": "Consigne"}),
        pd.DataFrame({"t": t, "v": y, "Signal": "Vitesse moteur"}),
    ])
    ch = alt.Chart(df).mark_line(strokeWidth=2.5).encode(
        x=alt.X("t:Q", title="Temps (s)"),
        y=alt.Y("v:Q", title="Vitesse normalisée", scale=alt.Scale(domain=[0, max(1.6, float(min(y.max() * 1.1, 4)))])),
        color=alt.Color("Signal:N", scale=alt.Scale(domain=["Consigne", "Vitesse moteur"], range=["#8a9bbd", "#ffb020"]),
                        legend=alt.Legend(orient="bottom", title=None)),
        strokeDash=alt.condition(alt.datum.Signal == "Consigne", alt.value([6, 5]), alt.value([1, 0])),
    ).properties(height=240)
    band = alt.Chart(pd.DataFrame({"lo": [0.98], "hi": [1.02]})).mark_rect(color="#2bd46b", opacity=0.18).encode(y="lo:Q", y2="hi:Q")
    st.altair_chart((band + ch).configure_view(strokeWidth=0))
    st.caption("Bande verte : ± 2 % autour de la consigne.")
    m1, m2, m3 = st.columns(3)
    m1.metric("Erreur finale", f"{sse:.1f} %")
    m2.metric("Dépassement", f"{over:.0f} %")
    m3.metric("Montée 10→90 %", f"{rise:.2f} s" if rise else "n/a")
    if unstable:
        st.error("Le système diverge. Baisse Kp ou Ki, ou ajoute un peu de Kd.")
    elif sse < 2:
        st.success("Objectif du jalon 2.3 atteint : erreur en régime permanent sous 2 %.")
        if over > 25:
            st.info("Ça tient la consigne, mais ça dépasse beaucoup. Un peu de Kd amortirait.")
    elif ki == 0:
        st.warning("Avec un P seul, il reste un écart permanent. Essaie d’ajouter du Ki.")
    else:
        st.warning("Presque. L’écart final dépasse encore 2 %. Ajuste Ki ou Kp.")
    footer_nav("ecu")


def page_cap():
    header("cap")
    html('<p>Dans cinq ans, je me vois ingénieure Controls / Electronics en sport automobile, avec une équipe de Formule 1 comme destination possible. Chaque étape doit me laisser une preuve à montrer.</p>')
    S = {
        "2026-27": ("Poser les fondations", "Déc. 2026 – juil. 2027", "Diplôme, PFE orienté contrôle/embarqué, socle « Mini-ECU »",
                    ["Diplôme ENSTAB", "Démonstrateur Simulink/CAN/SIL", "GitHub"], False),
        "2027-28": ("Premier poste", "2027 – 2028", "Contrôle ou systèmes embarqués, CDI ou CDD de 12 à 18 mois, rôle technique clair",
                    ["Automobile", "Aéronautique", "Énergie"], False),
        "2029-30": ("Entrer en sport automobile", "2029 – 2030", "Poste Controls / Electronics",
                    ["HIL/SIL", "CAN/EtherCAT", "Contrôle véhicule", "GT", "Endurance", "Formules"], False),
        "2031": ("Viser la Formule 1", "2031", "Intégrer une équipe, ou présenter une candidature solide, avec portfolio, réseau et 3 à 4 ans d’expérience pertinente",
                 ["Portfolio", "Réseau", "3–4 ans d’expérience"], True),
    }
    k = st.select_slider("Étape", options=list(S), value="2026-27", label_visibility="collapsed", key="cap_s")
    title, when, what, tags, fut = S[k]
    html(f'<div class="mute" style="font-size:.88rem">{when}</div>')
    block(title, what, amber=fut)
    html(chips(tags, "on" if fut else ""))

    html('<div class="kerb thin"></div>')
    st.markdown("#### L’écart à combler")
    st.caption("Repère : les attentes chez Mercedes-AMG Petronas F1 (MATLAB/Simulink et conception basée sur les modèles, Python, réseaux CAN, Ethernet et EtherCAT, SIL/HIL, bancs et simulateurs).")
    when_ = st.segmented_control("Moment", ["Aujourd’hui", "Juin 2027, Mini-ECU livré"], default="Aujourd’hui", label_visibility="collapsed", key="gap") or "Aujourd’hui"
    done = when_ != "Aujourd’hui"
    have = ["STM32, ESP32, C/C++", "Boucle fermée (AquaTrack)", "MATLAB, Python"]
    miss = ["Simulink (model-based design)", "Bus CAN", "Tests SIL / HIL"]
    cols = '<div class="cols3"><div><h4>Ce que j’ai</h4>' + chips(have + (miss if done else []), "have") + "</div>"
    cols += "<div><h4>Ce qui me manque</h4>" + (chips(miss, "miss") if not done else '<p class="mute">Plus rien de cette liste. Reste à le prouver sur un vrai projet.</p>') + "</div></div>"
    html(cols)

    html('<div class="kerb thin"></div>')
    st.markdown("#### Six objectifs, une grille de priorité")
    st.caption("Score = impact × faisabilité. Positions lues sur mon graphique d’origine.")
    pts = pd.DataFrame(
        [("O1", "Diplôme + PFE", 5, 5), ("O2", "Mini-ECU", 4, 5), ("O4", "Équipe, délégation", 4, 4),
         ("O3", "Anglais C1", 5, 3), ("O6", "Premier poste", 2, 5), ("O5", "Réseau", 3, 3)],
        columns=["o", "nom", "faisabilite", "impact"],
    )
    pts["score"] = pts.faisabilite * pts.impact
    pts["label"] = pts.o + " · " + pts.score.astype(str)
    base = alt.Chart(pts).encode(
        x=alt.X("faisabilite:Q", scale=alt.Scale(domain=[1, 5.6]), title="Faisabilité"),
        y=alt.Y("impact:Q", scale=alt.Scale(domain=[2, 5.6]), title="Impact"),
        tooltip=["o", "nom", "score"],
    )
    c = base.mark_circle(size=520, color="#4c8dff", opacity=0.9) + base.mark_text(dy=-24, color="#e8eefb", fontWeight="bold").encode(text="label:N")
    st.altair_chart(c.properties(height=260).configure_view(strokeWidth=0))
    OBJ = [
        ("O1 · Diplôme et PFE en embarqué / FPGA / IoT, idéalement contrôle ou auto", "Juillet 2027", "le PFE est soutenu et le diplôme obtenu"),
        ("O2 · Socle « Mini-ECU » : Simulink, bus CAN, tests SIL", "Juin 2027", "le démonstrateur fonctionne"),
        ("O3 · Anglais C1 certifié et vocabulaire du sport automobile", "Sept. 2027", "j’ai la certification C1"),
        ("O4 · Travail d’équipe technique et délégation", "Juin 2027", "j’ai délégué une tâche et reçu un retour"),
        ("O5 · Un réseau dans le sport automobile", "Déc. 2027", "10 contacts et 3 échanges"),
        ("O6 · Un premier poste en contrôle / embarqué, idéalement auto", "Déc. 2027", "j’ai accepté une offre"),
    ]
    for t_, e_, ok in OBJ:
        with st.expander(t_):
            st.markdown(f"**Échéance :** {e_}  \n**Réussi quand :** {ok}.")
    st.caption("Le premier poste (O6) compte beaucoup, mais il dépend d’abord de O1 et O2.")
    footer_nav("cap")


def page_plan():
    header("plan")
    html('<p>De décembre 2026 à juillet 2027, le diplôme et le Mini-ECU avancent ensemble. Le reste s’installe autour.</p>')
    D = dt.date
    R = [
        ("1.1", "Thèmes, CV, candidatures", "O1 · Diplôme", D(2026, 12, 7), D(2027, 1, 15), "15 candidatures"),
        ("1.2", "Sujet et convention", "O1 · Diplôme", D(2027, 1, 18), D(2027, 2, 12), "1 sujet, 1 convention signée"),
        ("1.3", "Réalisation du PFE", "O1 · Diplôme", D(2027, 2, 15), D(2027, 5, 31), "≥ 90 % des jalons à temps"),
        ("1.4", "Rapport et soutenance", "O1 · Diplôme", D(2027, 5, 3), D(2027, 7, 31), "rapport à temps, 3 répétitions, diplôme"),
        ("2.1", "Onramps Simulink et Control", "O2 · Mini-ECU", D(2026, 12, 7), D(2027, 1, 15), "2 attestations"),
        ("2.2", "Moteur sur STM32", "O2 · Mini-ECU", D(2027, 1, 18), D(2027, 2, 26), "3 programmes fonctionnels sur GitHub"),
        ("2.3", "Simulink, SIL et PID", "O2 · Mini-ECU", D(2027, 3, 1), D(2027, 4, 16), "erreur en régime permanent < 2 %"),
        ("2.4", "Télémétrie CAN", "O2 · Mini-ECU", D(2027, 4, 19), D(2027, 5, 28), "< 1 % de trames perdues sur 10 min"),
        ("2.5", "Publication", "O2 · Mini-ECU", D(2027, 5, 31), D(2027, 6, 30), "1 dépôt documenté, 1 vidéo"),
        ("3.1", "Anglais C1", "En parallèle", D(2026, 12, 1), D(2027, 9, 30), "inscription, préparation régulière"),
        ("4.1", "Déléguer une tâche", "En parallèle", D(2027, 1, 1), D(2027, 6, 30), "1 délégation réussie, retour écrit"),
        ("5.1", "Contacts LinkedIn", "En parallèle", D(2027, 3, 1), D(2027, 12, 31), "10 messages, 3 échanges"),
    ]
    df = pd.DataFrame(R, columns=["id", "action", "grp", "start", "end", "cible"])
    df["nom"] = df.id + "  " + df.action
    domain = ["O1 · Diplôme", "O2 · Mini-ECU", "En parallèle"]
    bars = alt.Chart(df).mark_bar(cornerRadius=4, height=14).encode(
        y=alt.Y("nom:N", sort=list(df.nom), title=None, axis=alt.Axis(labelLimit=170)),
        x=alt.X("start:T", title=None, axis=alt.Axis(format="%b %y", tickCount=6)),
        x2="end:T",
        color=alt.Color("grp:N", scale=alt.Scale(domain=domain, range=["#4c8dff", "#ffb020", "#6c7fa6"]),
                        legend=alt.Legend(orient="bottom", title=None)),
        tooltip=["id", "action", "cible"],
    )
    layers = bars
    today = dt.date.today()
    if df.start.min() <= today <= df.end.max():
        rule = alt.Chart(pd.DataFrame({"t": [pd.Timestamp(today)]})).mark_rule(color="#ff2a2a", strokeWidth=2).encode(x="t:T")
        layers = bars + rule
    st.altair_chart(layers.properties(height=330).configure_view(strokeWidth=0))
    st.caption("Ligne rouge : aujourd’hui (si dans la période).")
    pick = st.selectbox("Voir la cible mesurable d’une action", list(df.nom), index=6)
    r = df[df.nom == pick].iloc[0]
    block(f"{r.id} · {r.action}", f"{r.start:%d/%m/%y} → {r.end:%d/%m/%y}. Cible : {r.cible}.")

    html('<div class="kerb thin"></div>')
    st.markdown("#### Garder le cap")
    html(
        '<div class="cols3"><div><h4>Chaque dimanche</h4><p class="mute">Actions faites, blocages, prochaine étape.</p></div>'
        '<div><h4>Chaque mois</h4><p class="mute">Un retour d’un enseignant ou d’un encadrant.</p></div>'
        '<div><h4>Chaque semaine</h4><p class="mute">Un créneau sport et un créneau repos, non négociables.</p></div></div>'
    )
    st.markdown("**Si je bloque**")
    html('<div class="chain"><span class="node on">Formuler le problème</span><span class="arrow">▸</span>'
         '<span class="node on">Lister deux options</span><span class="arrow">▸</span>'
         '<span class="node on">Demander un avis</span><span class="arrow">▸</span><span class="node on">Agir</span></div>')
    footer_nav("plan")


def page_arrivee():
    header("arrivee")
    n = len(visited)
    if n >= len(STATIONS):
        if not st.session_state.get("flag_done"):
            st.balloons()
            st.session_state.flag_done = True
        html('<p><strong>Tour complet.</strong> Tu as vu toutes les stations.</p>')
    else:
        left = [META[s[0]][2] for s in STATIONS if s[0] not in visited]
        html(f'<p class="mute">{n}/{len(STATIONS)} stations vues. Il reste : {", ".join(left)}.</p>')
    html('<div class="quote">Sur le tatami, j’ai appris à viser un titre.<br>Sur la piste, je veux apprendre à <em>gagner en équipe</em>.</div>')
    html('<div class="kerb thin"></div>')
    block("Soufia Bahrini", f"Élève ingénieure en technologies avancées, électronique avancée et nanotechnologies, ENSTAB.<br>{EMAIL}<br>{PHONE}")
    st.write("")
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("Écrire un mot", f"mailto:{EMAIL}?subject=Retour sur Du tatami à la piste")
    with c2:
        st.link_button("Appeler", f"tel:{PHONE.replace(' ', '')}")
    st.write("")
    st.button("Refaire un tour", key="again", on_click=go, args=("home",))
    html('<div class="mute" style="text-align:center;font-size:.8rem;margin-top:1.2rem">Ma prochaine ceinture se gagne en équipe.</div>')


PAGES = {
    "home": page_home, "tatami": page_tatami, "stands": page_stands, "garage": page_garage,
    "paddock": page_paddock, "ecu": page_ecu, "cap": page_cap, "plan": page_plan, "arrivee": page_arrivee,
}
PAGES[cur]()

# Remonter en haut de page après un changement de station
if st.session_state.get("scroll"):
    st.session_state.scroll = False
    JS = ("<script>const d=window.parent.document;"
          "const m=d.querySelector('[data-testid=\"stMain\"]')||d.querySelector('section.main');"
          "if(m){m.scrollTo({top:0});}</script>")
    try:
        if hasattr(st, "iframe"):
            st.iframe(JS, height=1)
        else:
            import streamlit.components.v1 as components
            components.html(JS, height=0)
    except Exception:
        pass
