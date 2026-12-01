"""
1 minute dans le monde de Soufia Bahrini
Expérience interactive Streamlit – Du tatami à la piste
"""

import streamlit as st
from datetime import datetime

# ─────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="1 minute dans mon monde · Soufia Bahrini",
    page_icon="🏁",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# Custom CSS – dark / blue theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Hide Streamlit chrome */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    
    /* Background */
    .stApp {
        background: linear-gradient(180deg, #0a1628 0%, #0f2137 50%, #0a1628 100%);
        color: #e2e8f0;
    }
    
    /* Main container */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 480px;
    }
    
    /* Titles */
    h1, h2, h3 {
        color: #e2e8f0 !important;
        font-weight: 700 !important;
    }
    
    /* Cards */
    .card {
        background: #142a45;
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        margin-bottom: 0.9rem;
        box-shadow: 0 6px 18px rgba(0,0,0,0.25);
    }
    
    .card h3 {
        color: #60a5fa !important;
        font-size: 1rem !important;
        margin-bottom: 0.4rem !important;
    }
    
    .card p {
        color: #e2e8f0;
        font-size: 0.9rem;
        margin: 0;
        line-height: 1.5;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #3b82f6, #f59e0b);
    }
    
    /* Buttons */
    .stButton > button {
        width: 100%;
        border-radius: 12px;
        font-weight: 600;
        padding: 0.65rem 1rem;
        border: none;
        transition: all 0.15s ease;
    }
    
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #3b82f6, #2563eb);
        color: white;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.4);
    }
    
    .stButton > button[kind="secondary"] {
        background: rgba(59, 130, 246, 0.12);
        color: #e2e8f0;
        border: 1.5px solid rgba(59, 130, 246, 0.35);
    }
    
    /* Radio / choice cards */
    div[role="radiogroup"] label {
        background: rgba(59, 130, 246, 0.1);
        border: 1.5px solid rgba(59, 130, 246, 0.3);
        border-radius: 12px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.5rem;
        transition: all 0.2s;
    }
    
    div[role="radiogroup"] label:hover {
        background: rgba(59, 130, 246, 0.2);
        border-color: #3b82f6;
    }
    
    /* Metric */
    [data-testid="stMetricValue"] {
        color: #f59e0b !important;
        font-size: 2.2rem !important;
    }
    
    /* Timeline */
    .tl-item {
        position: relative;
        padding-left: 1.4rem;
        margin-bottom: 1rem;
        border-left: 2px solid #3b82f6;
    }
    
    .tl-item.future {
        border-left-color: #f59e0b;
    }
    
    .tl-year {
        font-size: 0.75rem;
        color: #60a5fa;
        font-weight: 600;
    }
    
    .tl-title {
        font-size: 0.95rem;
        font-weight: 600;
        color: #e2e8f0;
    }
    
    .tl-desc {
        font-size: 0.8rem;
        color: #94a3b8;
    }
    
    /* Trait grid */
    .trait-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.6rem;
    }
    
    .trait {
        background: rgba(15, 33, 55, 0.85);
        border: 1px solid rgba(59, 130, 246, 0.25);
        border-radius: 12px;
        padding: 0.9rem 0.6rem;
        text-align: center;
        cursor: pointer;
    }
    
    .trait .emoji {
        font-size: 1.6rem;
    }
    
    .trait .label {
        font-size: 0.7rem;
        color: #94a3b8;
    }
    
    .trait .value {
        font-size: 0.85rem;
        font-weight: 600;
        color: #e2e8f0;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        font-size: 0.75rem;
        color: #64748b;
        margin-top: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────
if "screen" not in st.session_state:
    st.session_state.screen = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = None
if "choice_tatami" not in st.session_state:
    st.session_state.choice_tatami = None
if "traits_clicked" not in st.session_state:
    st.session_state.traits_clicked = set()
if "affinity" not in st.session_state:
    st.session_state.affinity = 0

def go_to(screen: int):
    st.session_state.screen = screen
    st.rerun()

def start():
    st.session_state.start_time = datetime.now()
    go_to(1)

def finish():
    elapsed = (datetime.now() - st.session_state.start_time).total_seconds()
    score = 65
    if st.session_state.choice_tatami:
        score += 12
    score += min(len(st.session_state.traits_clicked) * 4, 23)
    st.session_state.affinity = min(score, 98)
    st.session_state.elapsed = int(elapsed)
    go_to(5)

# ─────────────────────────────────────────────
# Progress bar
# ─────────────────────────────────────────────
progress_map = {0: 0, 1: 20, 2: 40, 3: 60, 4: 80, 5: 100}
st.progress(progress_map.get(st.session_state.screen, 0) / 100)

# ─────────────────────────────────────────────
# SCREEN 0 – Intro
# ─────────────────────────────────────────────
if st.session_state.screen == 0:
    st.markdown("<div style='text-align:center; font-size:3rem; margin:0.5rem 0;'>🏁</div>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align:center; margin-bottom:0.3rem;'>1 minute dans mon monde</h1>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center; color:#94a3b8; font-size:0.95rem;'>"
        "Découvrez Soufia Bahrini en moins de 60 secondes.<br/>"
        "Du tatami à la piste de Formule 1."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown("""
    <div class="card">
        <h3>Ce que vous allez explorer</h3>
        <p>
            • Ma personnalité (INTJ, bleu, chouette…)<br/>
            • Mes compétences techniques & soft<br/>
            • Ma trajectoire jusqu’en 2031<br/>
            • Pourquoi le sport automobile
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Commencer l’exploration →", type="primary"):
        start()

    st.markdown("<div class='footer'>Expérience interactive · ~1 minute</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SCREEN 1 – Tatami
# ─────────────────────────────────────────────
elif st.session_state.screen == 1:
    st.markdown("<div style='text-align:center; font-size:2.8rem;'>🥋</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Sur le tatami</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center; color:#94a3b8; font-size:0.9rem;'>"
        "Ceinture noire. Championnats nationaux.<br/>Ce que le combat m’a appris."
        "</p>",
        unsafe_allow_html=True,
    )

    st.write("Choisissez ce qui vous parle le plus :")

    options = {
        "🧊 Garder la tête froide sous pression": "pression",
        "⚡ La discipline d’un objectif long": "discipline",
        "👁️ Lire, décider, agir en une fraction de seconde": "decision",
    }

    choice = st.radio(
        "Choix",
        list(options.keys()),
        index=None,
        label_visibility="collapsed",
        key="tatami_radio",
    )

    if choice:
        st.session_state.choice_tatami = options[choice]
        messages = {
            "pression": "Exactement. Le taekwondo m’a appris à rester froide le jour de la compétition.",
            "discipline": "Oui. Un titre se prépare entraînement après entraînement — même méthode pour le diplôme et la F1.",
            "decision": "C’est mon réflexe de combat : lire la situation, choisir, agir.",
        }
        st.success(messages[st.session_state.choice_tatami])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Retour", type="secondary"):
            go_to(0)
    with col2:
        if st.button("Continuer →", type="primary", disabled=not choice):
            go_to(2)

# ─────────────────────────────────────────────
# SCREEN 2 – Personnalité
# ─────────────────────────────────────────────
elif st.session_state.screen == 2:
    st.markdown("<div style='text-align:center; font-size:2.8rem;'>🧩</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Qui suis-je ?</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center; color:#94a3b8; font-size:0.9rem;'>"
        "Cliquez sur les éléments pour découvrir mon portrait."
        "</p>",
        unsafe_allow_html=True,
    )

    traits = [
        ("🧠", "MBTI", "INTJ", "INTJ – « L’Architecte »\nStratège, indépendante, vision long terme"),
        ("🔵", "Couleur", "Bleu", "Le bleu : méthodique, fiable, organisée, attachée à la précision"),
        ("🦉", "Animal", "Chouette", "La chouette : j’observe et je prends du recul avant d’agir"),
        ("🔌", "Composant", "Transistor", "Le transistor : discret, mais à la base de systèmes complexes"),
        ("♟️", "Jeu", "Échecs", "Les échecs : j’aime anticiper et construire une stratégie"),
        ("✏️", "Verbe", "Concevoir", "Concevoir : transformer une idée en solution structurée"),
    ]

    cols = st.columns(2)
    for i, (emoji, label, value, detail) in enumerate(traits):
        with cols[i % 2]:
            key = f"trait_{i}"
            if st.button(f"{emoji}  {value}\n{label}", key=key, use_container_width=True):
                st.session_state.traits_clicked.add(i)
                st.info(detail)

    st.caption(f"Éléments découverts : {len(st.session_state.traits_clicked)} / 6")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Retour", type="secondary", key="back2"):
            go_to(1)
    with col2:
        if st.button("Voir mes compétences →", type="primary", key="next2",
                     disabled=len(st.session_state.traits_clicked) < 2):
            go_to(3)

# ─────────────────────────────────────────────
# SCREEN 3 – Compétences
# ─────────────────────────────────────────────
elif st.session_state.screen == 3:
    st.markdown("<div style='text-align:center; font-size:2.8rem;'>⚙️</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Mon équipement</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center; color:#94a3b8; font-size:0.9rem;'>Ce que j’apporte déjà sur la table.</p>",
        unsafe_allow_html=True,
    )

    st.markdown("""
    <div class="card">
        <h3>Hard skills clés</h3>
        <p>
            <strong>Embarqué :</strong> STM32, ESP32, Raspberry Pi, C/C++<br/>
            <strong>Contrôle :</strong> Boucle fermée, fusion de capteurs (AquaTrack)<br/>
            <strong>FPGA :</strong> Verilog, AXI, ZedBoard<br/>
            <strong>IA embarquée :</strong> LSTM + TensorFlow Lite<br/>
            <strong>Outils :</strong> MATLAB, Python, FastAPI, React, Git
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>Soft skills issus du tatami & des stages</h3>
        <p>
            Gestion de la pression · Discipline · Décision rapide · 
            Amélioration continue (Lean Safran) · Autonomie (INTJ)
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card" style="border-color: rgba(245,158,11,0.35);">
        <h3 style="color:#f59e0b !important;">Mon écart à combler (O2)</h3>
        <p>
            Simulink (model-based design) · Bus CAN · Tests SIL/HIL<br/>
            → Projet « Mini-ECU » en cours jusqu’à juin 2027
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Retour", type="secondary", key="back3"):
            go_to(2)
    with col2:
        if st.button("Ma trajectoire →", type="primary", key="next3"):
            go_to(4)

# ─────────────────────────────────────────────
# SCREEN 4 – Trajectoire
# ─────────────────────────────────────────────
elif st.session_state.screen == 4:
    st.markdown("<div style='text-align:center; font-size:2.8rem;'>🗺️</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Ma ligne d’arrivée</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align:center; color:#94a3b8; font-size:0.9rem;'>De décembre 2026 à 2031.</p>",
        unsafe_allow_html=True,
    )

    timeline = [
        ("2026 – 2027", "Fondation", "Diplôme ENSTAB + PFE + Mini-ECU (Simulink / CAN / SIL)", False),
        ("2027 – 2028", "Première accélération", "Premier poste Controls / Embarqué (auto, aéro ou énergie)", False),
        ("2029 – 2030", "Spécialisation motorsport", "Équipe sport automobile (GT, endurance, Formule…)", False),
        ("2031", "Ambition Formule 1", "Ingénieure Controls / Electronics – équipe F1", True),
    ]

    for year, title, desc, future in timeline:
        cls = "tl-item future" if future else "tl-item"
        st.markdown(f"""
        <div class="{cls}">
            <div class="tl-year">{year}</div>
            <div class="tl-title">{title}</div>
            <div class="tl-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Retour", type="secondary", key="back4"):
            go_to(3)
    with col2:
        if st.button("Voir le résultat →", type="primary", key="next4"):
            finish()

# ─────────────────────────────────────────────
# SCREEN 5 – Final
# ─────────────────────────────────────────────
elif st.session_state.screen == 5:
    st.markdown("<div style='text-align:center; font-size:2.8rem;'>🏆</div>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Merci d’avoir exploré</h2>", unsafe_allow_html=True)

    elapsed = st.session_state.get("elapsed", 0)
    m, s = divmod(elapsed, 60)
    st.markdown(
        f"<p style='text-align:center; color:#94a3b8;'>Vous avez passé {m} min {s:02d} s dans mon monde.</p>",
        unsafe_allow_html=True,
    )

    st.metric("Affinité avec mon profil", f"{st.session_state.affinity}%")

    badge = "Curieux"
    if st.session_state.affinity >= 90:
        badge = "Presque collègue"
    elif st.session_state.affinity >= 80:
        badge = "Très aligné"
    elif st.session_state.affinity >= 70:
        badge = "Bonne affinité"
    st.markdown(f"<div style='text-align:center;'><span style='background:rgba(34,197,94,0.15); color:#4ade80; padding:4px 12px; border-radius:99px; font-size:0.85rem; font-weight:600;'>{badge}</span></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card" style="margin-top:1.2rem;">
        <h3>En une phrase</h3>
        <p style="font-style:italic;">
            « Sur le tatami j’ai appris à viser un titre.<br/>
            Sur la piste, je veux apprendre à gagner en équipe. »
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>Contact</h3>
        <p>
            <strong>Soufia Bahrini</strong><br/>
            sofiabahrini@gmail.com<br/>
            +216 97 864 648<br/>
            LinkedIn : Sofia Bahrini
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Rejouer l’expérience", type="primary"):
        st.session_state.screen = 0
        st.session_state.start_time = None
        st.session_state.choice_tatami = None
        st.session_state.traits_clicked = set()
        st.session_state.affinity = 0
        st.rerun()

    st.markdown("<div class='footer'>Soufia Bahrini · ENSTAB · Décembre 2026</div>", unsafe_allow_html=True)
