import json
import re
import unicodedata
from pathlib import Path

import streamlit as st
from rapidfuzz import fuzz, process

st.set_page_config(page_title="PMF Suits 1.0 | Le Barreau PMF", page_icon="⚖️", layout="centered")

DATA_PATH = Path(__file__).with_name("data.json")
with DATA_PATH.open(encoding="utf-8") as f:
    DATA = json.load(f)

EVENT = DATA["event"]
CASES = {c["id"]: c for c in DATA["cases"]}
PEOPLE = DATA["participants"]

NAVY = "#101B32"
PAPER = "#F5F3ED"
INK = "#172235"
MUTED = "#687386"
BORDER = "#DCDDD8"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root {{ --navy:{NAVY}; --paper:{PAPER}; --ink:{INK}; }}
.stApp {{ background:var(--paper); color:var(--ink); }}
header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ max-width:900px; padding-top:2rem; padding-bottom:4rem; }}
h1,h2,h3 {{ color:var(--navy)!important; }}
.hero {{ background:var(--navy); color:#F5F3ED; padding:2.2rem 2rem; border-radius:18px; margin-bottom:1.5rem; }}
.hero-kicker {{ letter-spacing:.18em; font-size:.72rem; font-weight:700; color:#C8D0DC; }}
.hero-title {{ font-family:'Playfair Display',serif; font-size:clamp(2.3rem,7vw,4.2rem); line-height:1.05; margin:.55rem 0; color:#F5F3ED; }}
.hero-sub {{ color:#D5DAE2; font-size:1rem; max-width:560px; }}
.eyebrow {{ color:#697487; letter-spacing:.16em; font-size:.7rem; font-weight:700; text-transform:uppercase; }}
.result-card {{ background:#fff; border:1px solid {BORDER}; border-radius:16px; padding:1.35rem; margin-top:1rem; }}
.role {{ font-family:'Playfair Display',serif; font-size:2rem; color:{NAVY}; line-height:1.15; }}
.gold-line {{ width:52px; height:3px; background:#AEB9C8; margin:.7rem 0 1rem; }}
.info-label {{ color:{MUTED}; text-transform:uppercase; letter-spacing:.12em; font-size:.68rem; font-weight:700; margin-bottom:.25rem; }}
.info-value {{ color:{INK}; font-weight:600; font-size:1.02rem; }}
.case-card {{ background:white; border:1px solid {BORDER}; border-radius:14px; padding:1.1rem; height:100%; }}
.small-muted {{ color:{MUTED}; font-size:.88rem; }}
.stButton>button {{ background:{NAVY}; color:#F5F3ED; border:1px solid {NAVY}; border-radius:10px; min-height:2.8rem; font-weight:600; }}
.stButton>button:hover {{ background:#243653; color:white; border-color:#243653; }}
div[data-baseweb="input"] {{ border-radius:10px; }}
footer {{ visibility:hidden; }}
a {{ color:{NAVY}!important; }}
</style>
""", unsafe_allow_html=True)

def normalize(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.casefold().replace("’", "'")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())

def score_name(query, full_name):
    q = normalize(query)
    n = normalize(full_name)
    if not q or not n:
        return 0
    # Token-set comparison allows first/last name in either order and a two-token
    # query to match a three-token participant name.
    token_score = fuzz.token_set_ratio(q, n)
    sort_score = fuzz.token_sort_ratio(q, n)
    ratio_score = fuzz.ratio(q, n)
    return max(token_score, sort_score, ratio_score)

def find_matches(query):
    ranked = sorted(
        [(score_name(query, p["name"]), p) for p in PEOPLE],
        key=lambda item: item[0], reverse=True
    )
    if not ranked or ranked[0][0] < 76:
        return []
    top_score = ranked[0][0]
    # If multiple names are near-equal, ask the visitor to choose rather than guess.
    return [(s,p) for s,p in ranked if s >= max(76, top_score - 5)][:4]

def render_person(person):
    case = CASES[person["case_id"]]
    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.markdown('<div class="eyebrow">Affectation officielle · PMF Suits 1.0</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="role">{person["role"]}</div><div class="gold-line"></div>', unsafe_allow_html=True)
    st.markdown(f'**{person["name"]}**')
    st.markdown(f'<div class="info-label">Votre procès</div><div class="info-value">Cour {case["id"]} · {case["title"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="info-label" style="margin-top:1rem">Personnage représenté</div><div class="info-value">{person["character"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="info-label" style="margin-top:1rem">Description de votre fonction</div><div>{person["description"]}</div>', unsafe_allow_html=True)
    if person["order"] is not None:
        st.markdown(f'<div class="info-label" style="margin-top:1rem">Ordre de passage</div><div class="info-value">N° {person["order"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="small-muted" style="margin-top:1rem">Aucun ordre de passage individuel n’est indiqué pour cette fonction.</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.caption("Conservez ces informations : elles correspondent à votre affectation dans le dossier de l'événement.")

st.markdown(f"""
<div class="hero">
  <div class="hero-kicker">LE BARREAU PMF PRÉSENTE</div>
  <div class="hero-title">PMF Suits 1.0</div>
  <div class="hero-sub">Your role. Your courtroom.<br>Retrouvez votre affectation officielle en quelques secondes.</div>
</div>
""", unsafe_allow_html=True)

tab_search, tab_program, tab_courts = st.tabs(["MON AFFECTATION", "PROGRAMME", "LES CINQ COURS"])

with tab_search:
    st.markdown("### Identifiez-vous")
    st.write("Saisissez votre prénom et votre nom. L'ordre, les accents et les petites erreurs de frappe sont pris en compte.")
    query = st.text_input("Prénom et nom", placeholder="Ex. : Kais Zarrad", label_visibility="collapsed")
    if st.button("DÉCOUVRIR MON AFFECTATION", use_container_width=True):
        if len(normalize(query)) < 3:
            st.warning("Veuillez saisir au moins quelques lettres de votre nom.")
            st.session_state.pop("search_results", None)
        else:
            st.session_state["search_results"] = find_matches(query)
            st.session_state["last_query"] = query

    if "search_results" in st.session_state:
        results = st.session_state["search_results"]
        if not results:
            st.error("Nous n'avons pas trouvé de correspondance suffisamment fiable.")
            st.markdown(f"Besoin d'aide ? Contactez [lebarreau@ert.tn](mailto:{EVENT['email']}).")
        elif len(results) == 1:
            render_person(results[0][1])
            if st.button("Rechercher une autre personne"):
                st.session_state.pop("search_results", None)
                st.rerun()
        else:
            st.info("Plusieurs participants correspondent à cette recherche. Sélectionnez votre nom pour afficher la bonne affectation.")
            choices = [p["name"] for _,p in results]
            chosen = st.selectbox("Sélectionner votre identité", choices)
            selected = next(p for _,p in results if p["name"] == chosen)
            if st.button("Confirmer mon identité", use_container_width=True):
                st.session_state["selected_person"] = selected
            if st.session_state.get("selected_person"):
                render_person(st.session_state["selected_person"])
    st.markdown("---")
    st.markdown("**Vous ne parvenez pas à retrouver votre affectation ?**")
    st.markdown(f"Écrivez à [lebarreau@ert.tn](mailto:{EVENT['email']}) en précisant vos prénom et nom.")

with tab_program:
    st.markdown("### Deux jours au cœur de la justice")
    opening = EVENT["opening"]
    st.markdown(f"""<div class="case-card">
    <div class="eyebrow">{opening['day']} · Cérémonie d'ouverture</div>
    <h3 style="margin:.35rem 0">{opening['time']}</h3>
    <b>{opening['venue']}</b><p class="small-muted">{opening['description']}</p>
    </div>""", unsafe_allow_html=True)
    for time, label in opening["schedule"]:
        st.markdown(f"**{time}**  \\n{label}")
        st.markdown("---")
    st.write("")
    main = EVENT["main_day"]
    st.markdown(f"#### {main['day']} · Journée PMF Suits 1.0")
    st.write(f"**Lieu :** {main['venue']}")
    for time, label in EVENT["schedule"]:
        st.markdown(f"**{time}**  \\n{label}")
        st.markdown("---")

with tab_courts:
    st.markdown("### Les cinq dossiers judiciaires")
    for case in DATA["cases"]:
        with st.expander(f"COUR {case['id']} · {case['title']}"):
            st.markdown(f"**Accusé(s) principal(aux) :** {case['accused']}")
            st.markdown(f"**Chefs d'accusation :** {case['charges']}")
            st.write(case["summary"])
            st.caption(case["court_note"])

st.markdown("---")
st.markdown(
    f'<div style="text-align:center;color:{MUTED};font-size:.8rem">'
    f'LE BARREAU PMF · PMF SUITS 1.0<br>'
    f'<a href="mailto:{EVENT["email"]}">Assistance : {EVENT["email"]}</a>'
    f'</div>', unsafe_allow_html=True
)
