import streamlit as st
import pandas as pd
import pydeck as pdk
import os

# --- CONFIGURATION DU SITE ---
st.set_page_config(page_title="Dufix SRM Control Tower", layout="wide")

# --- FONCTION POUR LE CHEMIN DU FICHIER ---
def get_path(filename):
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        current_dir = os.getcwd()
    return os.path.join(current_dir, filename)

# --- DESIGN CSS PROFESSIONNEL ---
st.markdown("""
    <style>
    /* Fond dégradé fluide */
    .stApp {
        background: linear-gradient(135deg, #f0f4f8 0%, #e2e8f0 100%);
    }
    
    /* Suppression des barres blanches natives */
    [data-testid="stHeader"] { background-color: transparent !important; }
    
    /* Métriques style corporatif */
    [data-testid="stMetric"] {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        border-left: 4px solid #3b82f6;
    }
    [data-testid="stMetricValue"] { font-size: 2rem; font-weight: 700; color: #0f172a; }
    
    /* Pied de page fixe (gris clair, fin) */
    .fixed-footer {
        position: fixed; left: 0; bottom: 0; width: 100%;
        background-color: rgba(248, 250, 252, 0.95);
        color: #64748b; text-align: center; padding: 15px 0;
        font-weight: 300; font-size: 0.85em; z-index: 100;
        border-top: 1px solid #cbd5e1;
        backdrop-filter: blur(5px);
        pointer-events: none;
    }
    
    /* Ajustement de l'espace pour le contenu */
    .block-container { padding-bottom: 8rem; padding-top: 3rem; }
    </style>
""", unsafe_allow_html=True)

# --- MOTEUR D'ÉTAT ---
if 'crise_active' not in st.session_state:
    st.session_state.crise_active = False

# --- DONNÉES DE BASE ---
HUB = {"coords": [1.4442, 43.6047], "nom": "Dufix Toulouse"}
SITES = [
    {"name": "CHU Nancy", "coords": [6.17, 48.68]},
    {"name": "Hôpital Bordeaux", "coords": [-0.57, 44.83]},
    {"name": "HCL Lyon", "coords": [4.83, 45.76]}
]

# --- BARRE LATÉRALE (AVEC LOGO INTÉGRÉ) ---
logo_filename = "logo dufix.png"
logo_full_path = get_path(logo_filename)

# Affichage du logo tout en haut de la sidebar
if os.path.exists(logo_full_path):
    st.sidebar.image(logo_full_path, use_container_width=True)
else:
    st.sidebar.warning(f"Fichier '{logo_filename}' introuvable dans : {get_path('')}")

st.sidebar.markdown("### Command Center")
st.sidebar.markdown("---")
st.sidebar.markdown("#### Pilotage de crise")
st.session_state.crise_active = st.sidebar.toggle("Simuler Rupture Certification", value=st.session_state.crise_active)
st.sidebar.markdown("---")
st.sidebar.info("Le modèle de planification MRP maintient une réserve de sécurité de 60 jours.")

# Variables dynamiques de simulation
stock_initial = 22 if st.session_state.crise_active else 60
conformite = 66 if st.session_state.crise_active else 100
co2_base = 54.2

# --- NAVIGATION PAR ONGLETS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Dashboard Stratégique", 
    "Control Tower", 
    "SRM & Sourcing", 
    "Analyse Environnementale", 
    "Stress-Test Supply Chain"
])

# --- MODULE 1 : DASHBOARD ---
with tab1:
    st.title("Performance Globale et Résilience")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Couverture de Stock", f"{stock_initial} Jours", "-38j" if st.session_state.crise_active else "Stable", delta_color="inverse")
    col2.metric("Conformité Réglementaire", f"{conformite} %", "Alerte" if st.session_state.crise_active else "Valide", delta_color="inverse")
    co2_display = co2_base * (3.5 if st.session_state.crise_active else 1.0)
    col3.metric("Émissions Logistiques", f"{co2_display:.1f} kg/j", "Hausse" if st.session_state.crise_active else "Optimisé", delta_color="inverse")
    col4.metric("Évaluation RSE", "Platinum", "Top 1%")

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Répartition du Portefeuille Client")
        df_clients = pd.DataFrame({'Part': [80, 11, 9]}, index=['Recherche Sous-traitée', 'Promoteurs', 'Laboratoires'])
        st.bar_chart(df_clients, color="#3b82f6")
    with c2:
        st.subheader("Statut Opérationnel")
        if st.session_state.crise_active:
            st.error("Rupture fournisseur principal. Activation des sources secondaires en urgence.")
        else:
            st.success("Opérations nominales conformes aux normes sanitaires ANSM et MDR.")

# --- MODULE 2 : CONTROL TOWER ---
with tab2:
    st.title("Flux Mondiaux et Arbitrage SRM")
    c_slider, c_impact = st.columns([2, 1])
    
    with c_slider:
        vol_terumo = st.slider("Allocation vers le Japon (Maritime)", 0, 100, 80 if not st.session_state.crise_active else 0)
        vol_bd = 100 - vol_terumo
    
    with c_impact:
        impact_dyn = (vol_terumo * 0.5 + vol_bd * 3.5)
        st.metric("Impact Carbone du Sourcing", f"{impact_dyn:.1f} kg CO2", "Fret Aérien Élevé" if vol_bd > 50 else "Optimisé", delta_color="inverse")

    arcs = []
    if vol_terumo > 0:
        arcs.append({"src": [139.65, 35.68], "tgt": HUB["coords"], "color": [16, 185, 129], "width": max(2, int(vol_terumo / 5))})
    if vol_bd > 0:
        arcs.append({"src": [-74.00, 40.71], "tgt": HUB["coords"], "color": [239, 68, 68], "width": max(2, int(vol_bd / 5))})
    for s in SITES:
        arcs.append({"src": HUB["coords"], "tgt": s["coords"], "color": [59, 130, 246], "width": 4})

    st.pydeck_chart(pdk.Deck(
        map_style=None, 
        initial_view_state=pdk.ViewState(latitude=35, longitude=10, zoom=1.5, pitch=40),
        layers=[pdk.Layer("ArcLayer", data=arcs, get_source_position="src", get_target_position="tgt", get_source_color="color", get_target_color="color", get_width="width")]
    ))

# --- MODULE 3 : SRM & SOURCING ---
with tab3:
    st.title("Plan d'Intervention SRM")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("#### 1. Diversification des Sources")
            st.write("Référencement obligatoire de plusieurs partenaires par famille de produits pour pallier les défaillances de certification.")
        with st.container(border=True):
            st.markdown("#### 2. Planification Collaboratrice")
            st.write("Anticipation des besoins via une interface partagée avec les donneurs d'ordre pour favoriser le fret maritime.")
    with c2:
        with st.container(border=True):
            st.markdown("#### 3. Indicateurs Contractuels")
            st.write("Inclusion des scores environnementaux dans la sélection finale des partenaires industriels.")
        with st.container(border=True):
            st.markdown("#### 4. Amélioration des Conditionnements")
            st.write("Transition vers des matériaux éco-responsables pour alléger le traitement des déchets médicaux.")

# --- MODULE 4 : ENVIRONNEMENT ---
with tab4:
    st.title("Analyse Environnementale")
    st.metric("Impact Carbone Logistique", f"{(vol_terumo * 0.5 + vol_bd * 3.5):.1f} kg CO2", delta_color="inverse")
    st.divider()
    st.subheader("Gestion de la Fin de Vie")
    st.warning("La réutilisation est proscrite pour les dispositifs stériles à usage unique.")
    st.info("Le point chaud réside dans l'incinération des déchets DASRI. L'effort doit porter sur l'éco-conception amont.")

# --- MODULE 5 : STRESS-TEST ---
with tab5:
    st.title("Simulateur de Rupture de Chaîne")
    duree_rupture = st.select_slider("Durée estimée de la rupture fournisseur (jours)", options=[0, 15, 30, 45, 60, 75, 90])
    
    stock_restant = stock_initial - duree_rupture
    conso_reserve = min(100, int((duree_rupture / stock_initial) * 100)) if stock_initial > 0 else 100
    
    col_a, col_b = st.columns(2)
    with col_a:
        if stock_restant >= 0:
            st.metric("Couverture résiduelle", f"{stock_restant} j", "Sécurisé")
            st.success(f"Résilience : Vos stocks de sécurité ({stock_initial} j) absorbent l'impact.")
        else:
            st.metric("Couverture résiduelle", "0 j", f"Rupture depuis {-stock_restant} j", delta_color="inverse")
            st.error(f"Rupture : Les opérations cliniques sont suspendues au jour {stock_initial}.")
    with col_b:
        st.write("**Consommation des réserves stratégiques**")
        st.progress(conso_reserve / 100)
        st.write(f"Utilisation des stocks : {conso_reserve}%")

# --- PIED DE PAGE FIXE ---
st.markdown(
    """
    <div class="fixed-footer">
        Projet réalisé par : Jade GENERET, Celia DONA, Inas DERRADJ et Wassim ABDELLI<br>
        Gestion des relations fournisseurs (SRM) et développement durable • ICN Business School
    </div>
    """,
    unsafe_allow_html=True
)
