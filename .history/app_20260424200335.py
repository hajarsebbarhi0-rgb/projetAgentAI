import streamlit as st
from agent import ask_agent

# ─────────────────────────────────────────
# 1. Configuration de la page
# ─────────────────────────────────────────
st.set_page_config(
    page_title="🏭 Agent Onboarding Guard Industrie",
    page_icon="🏭",
    layout="wide"
)

# ─────────────────────────────────────────
# 2. Style CSS personnalisé
# ─────────────────────────────────────────
st.markdown("""
    <style>
    .main { background-color: #f5f5f5; }
    .stButton>button {
        background-color: #FFD700;
        color: black;
        font-weight: bold;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 3. Header
# ─────────────────────────────────────────
st.title("🏭 Agent d'Onboarding — Guard Industrie")
st.markdown("*Votre assistant intelligent pour une intégration réussie*")
st.divider()

# ─────────────────────────────────────────
# 4. Initialiser la session
# ─────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "employe" not in st.session_state:
    st.session_state.employe = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ─────────────────────────────────────────
# 5. Sidebar — Infos employé
# ─────────────────────────────────────────
with st.sidebar:
    st.header("👤 Nouvel Employé")
    st.divider()

    nom = st.text_input("Nom complet", placeholder="Ex: Ahmed Benali")
    
    poste = st.selectbox("Poste", [
        "Technicien",
        "Ingénieur",
        "Manager",
        "Informaticien"
    ])
    
    date_debut = st.date_input("Date d'embauche")
    
    cv_text = st.text_area(
        "Collez votre CV ici (optionnel)",
        placeholder="Expériences, compétences...",
        height=150
    )

    st.divider()

    # Bouton démarrer
    if st.button("🚀 Démarrer l'onboarding", use_container_width=True):
        if nom:
            st.session_state.employe = {
                "nom": nom,
                "poste": poste,
                "date": str(date_debut),
                "cv": cv_text
            }
            # Message de bienvenue automatique
            with st.spinner("Génération du message de bienvenue..."):
                bienvenue = ask_agent(
                    f"Génère un message de bienvenue pour {nom}, "
                    f"poste: {poste}, date début: {date_debut}",
                    []
                )
            st.session_state.messages.append({
                "role": "assistant",
                "content": bienvenue
            })
            st.success(f"✅ Bienvenue {nom} !")
            st.rerun()
        else:
            st.error("⚠️ Veuillez entrer un nom !")

    # Infos employé si connecté
    if st.session_state.employe:
        st.divider()
        st.success("✅ Employé connecté")
        e = st.session_state.employe
        st.write(f"👤 **{e['nom']}**")
        st.write(f"💼 {e['poste']}")
        st.write(f"📅 {e['date']}")

# ─────────────────────────────────────────
# 6. Tabs principales
# ─────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Chat",
    "📅 Planning",
    "📝 Formations",
    "📊 Score"
])

# ════════════════════════════════════════
# TAB 1 — CHAT
# ════════════════════════════════════════
with tab1:
    st.subheader("💬 Posez vos questions à l'agent")

    # Afficher l'historique des messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Input utilisateur
    if prompt := st.chat_input("Ex: Quels sont mes horaires ? Génère mon planning..."):
        
        # Ajouter message utilisateur
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        with st.chat_message("user"):
            st.write(prompt)

        # Obtenir réponse de l'agent
        with st.chat_message("assistant"):
            with st.spinner("L'agent réfléchit..."):
                
                # Ajouter infos employé si disponible
                question_complete = prompt
                if st.session_state.employe:
                    e = st.session_state.employe
                    question_complete = (
                        f"{prompt} "
                        f"(Employé: {e['nom']}, "
                        f"Poste: {e['poste']}, "
                        f"Date: {e['date']})"
                    )
                
                reponse = ask_agent(
                    question_complete,
                    st.session_state.chat_history
                )
                st.write(reponse)

        # Sauvegarder dans l'historique
        st.session_state.messages.append({
            "role": "assistant",
            "content": reponse
        })
        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": reponse
        })

# ════════════════════════════════════════
# TAB 2 — PLANNING
# ════════════════════════════════════════
with tab2:
    st.subheader("📅 Planning 30 premiers jours")

    if st.session_state.employe:
        e = st.session_state.employe
        
        if st.button("📅 Générer mon planning", use_container_width=True):
            with st.spinner("Génération du planning..."):
                planning = ask_agent(
                    f"Génère un planning détaillé sur 30 jours pour "
                    f"{e['nom']}, poste: {e['poste']}, "
                    f"date début: {e['date']}",
                    []
                )
            st.success("✅ Planning généré !")
            st.markdown(planning)
    else:
        st.info("👈 Remplissez vos informations dans le menu gauche d'abord !")

# ════════════════════════════════════════
# TAB 3 — FORMATIONS
# ════════════════════════════════════════
with tab3:
    st.subheader("📝 Formations")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📋 Plan de formation")
        if st.session_state.employe:
            e = st.session_state.employe
            if st.button("📋 Voir mes formations", use_container_width=True):
                with st.spinner("Analyse en cours..."):
                    formations = ask_agent(
                        f"Quelles sont les formations obligatoires "
                        f"pour un {e['poste']} chez Guard Industrie ?",
                        []
                    )
                st.markdown(formations)
        else:
            st.info("👈 Connectez-vous d'abord !")

    with col2:
        st.markdown("### 🎯 Quiz formation")
        formation_quiz = st.selectbox("Choisir une formation", [
            "Sécurité industrielle",
            "Machines CNC",
            "Management d'équipe",
            "Qualité ISO 9001",
            "Informatique et outils",
            "Gestion de projet"
        ])
        if st.button("🎯 Lancer le quiz", use_container_width=True):
            with st.spinner("Génération du quiz..."):
                quiz = ask_agent(
                    f"Génère un quiz sur : {formation_quiz}",
                    []
                )
            st.markdown(quiz)

# ════════════════════════════════════════
# TAB 4 — SCORE
# ════════════════════════════════════════
with tab4:
    st.subheader("📊 Score de progression")

    st.markdown("### ✅ Formations complétées")

    # Checkboxes formations
    col1, col2 = st.columns(2)
    with col1:
        f_securite    = st.checkbox("🦺 Sécurité industrielle")
        f_cnc         = st.checkbox("⚙️ Machines CNC")
        f_management  = st.checkbox("👥 Management d'équipe")
    with col2:
        f_iso         = st.checkbox("📋 Qualité ISO 9001")
        f_info        = st.checkbox("💻 Informatique")
        f_projet      = st.checkbox("📊 Gestion de projet")

    if st.button("📊 Calculer mon score", use_container_width=True):
        # Construire la liste des formations cochées
        formations_faites = []
        if f_securite:   formations_faites.append("securite")
        if f_cnc:        formations_faites.append("cnc")
        if f_management: formations_faites.append("management")
        if f_iso:        formations_faites.append("iso")
        if f_info:       formations_faites.append("informatique")
        if f_projet:     formations_faites.append("gestion_projet")

        if formations_faites:
            with st.spinner("Calcul en cours..."):
                score_text = ask_agent(
                    f"Calcule mon score onboarding, "
                    f"formations complétées : "
                    f"{', '.join(formations_faites)}",
                    []
                )
            st.markdown(score_text)

            # Barre de progression visuelle
            total = 0
            points = {
                "securite": 25, "cnc": 20, "management": 25,
                "iso": 15, "informatique": 10, "gestion_projet": 20
            }
            for f in formations_faites:
                total += points.get(f, 0)

            st.progress(total / 100)
            st.metric("Score total", f"{total}/100")
        else:
            st.warning("⚠️ Cochez au moins une formation !")