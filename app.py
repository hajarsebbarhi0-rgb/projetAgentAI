import streamlit as st
from agent import ask_agent

# ─────────────────────────────────────────
# 1. Configuration
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Guard Industrie — Onboarding",
    page_icon="",
    layout="wide"
)

# ─────────────────────────────────────────
# 2. CSS Thème Industriel Orange/Noir
# ─────────────────────────────────────────
st.markdown("""
<style>
.stApp {
    background-color: #0f0f0f;
    color: #ffffff;
}
[data-testid="stSidebar"] {
    background-color: #1a1a1a;
    border-right: 2px solid #FF6B00;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FF6B00 !important;
}
input, textarea, select {
    background-color: #2a2a2a !important;
    color: #ffffff !important;
    border: 1px solid #FF6B00 !important;
    border-radius: 8px !important;
}
.stButton > button {
    background: linear-gradient(135deg, #FF6B00, #FF9500);
    color: white !important;
    font-weight: bold;
    border: none;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 16px;
    width: 100%;
    transition: all 0.3s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #FF9500, #FFB700);
    transform: translateY(-2px);
    box-shadow: 0 4px 15px rgba(255, 107, 0, 0.4);
}
.stTabs [data-baseweb="tab-list"] {
    background-color: #1a1a1a;
    border-radius: 10px;
    padding: 5px;
}
.stTabs [data-baseweb="tab"] {
    color: #aaaaaa !important;
    font-weight: bold;
    border-radius: 8px;
}
.stTabs [aria-selected="true"] {
    background-color: #FF6B00 !important;
    color: white !important;
}
[data-testid="stChatMessage"] {
    background-color: #1a1a1a;
    border-radius: 12px;
    border-left: 3px solid #FF6B00;
    margin: 8px 0;
    padding: 10px;
}
[data-testid="stMetric"] {
    background-color: #1a1a1a;
    border: 1px solid #FF6B00;
    border-radius: 10px;
    padding: 15px;
}
.stProgress > div > div {
    background-color: #FF6B00 !important;
}
hr {
    border-color: #FF6B00 !important;
    opacity: 0.3;
}
.stCheckbox label {
    color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 3. Header
# ─────────────────────────────────────────
st.markdown("""
<div style="
    background: linear-gradient(135deg, #1a1a1a, #2a2a2a);
    border: 1px solid #FF6B00;
    border-radius: 15px;
    padding: 25px;
    margin-bottom: 20px;
    text-align: center;
">
    <h1 style="color: #FF6B00; margin: 0; font-size: 2.5em;">
        GUARD INDUSTRIE
    </h1>
    <h3 style="color: #ffffff; margin: 5px 0; font-weight: normal;">
        Agent d'Onboarding Intelligent
    </h3>
    <p style="color: #aaaaaa; margin: 0;">
        Votre assistant pour une intégration réussie
    </p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 4. Session state
# ─────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "employe" not in st.session_state:
    st.session_state.employe = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ─────────────────────────────────────────
# 5. Sidebar
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 10px;">
        <h2 style="color:#FF6B00;">Nouvel Employe</h2>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    nom = st.text_input("Nom complet", placeholder="Ex: Ahmed Benali")

    poste = st.selectbox("Poste", [
        "Technicien",
        "Ingenieur",
        "Manager",
        "Informaticien"
    ])

    date_debut = st.date_input("Date d'embauche")

    # ─── CV IMPORT ───────────────────────────
    st.markdown("**CV (optionnel)**")

    cv_option = st.radio("Format du CV", [
        "Coller le texte",
        "Importer un fichier (PDF/Image)"
    ], horizontal=True)

    cv_text = ""

    if cv_option == "Coller le texte":
        cv_text = st.text_area(
            "Collez votre CV ici",
            placeholder="Experiences, competences...",
            height=120
        )
    else:
        cv_file = st.file_uploader(
            "Importer votre CV",
            type=["pdf", "png", "jpg", "jpeg"]
        )
        if cv_file is not None:
            if cv_file.type == "application/pdf":
                try:
                    import pypdf
                    import io
                    pdf_reader = pypdf.PdfReader(
                        io.BytesIO(cv_file.read())
                    )
                    cv_text = ""
                    for page in pdf_reader.pages:
                        cv_text += page.extract_text()
                    st.success(
                        f"PDF lu ! {len(cv_text)} caracteres extraits."
                    )
                except Exception as e:
                    st.error(f"Erreur lecture PDF : {e}")

            elif cv_file.type in [
                "image/png", "image/jpeg", "image/jpg"
            ]:
                try:
                    import pytesseract
                    from PIL import Image
                    import io
                    pytesseract.pytesseract.tesseract_cmd = (
                        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
                    )
                    image = Image.open(io.BytesIO(cv_file.read()))
                    st.image(image, caption="CV importe", width=250)
                    cv_text = pytesseract.image_to_string(
                        image, lang="fra"
                    )
                    st.success(
                        f"Image lue ! {len(cv_text)} caracteres extraits."
                    )
                except Exception as e:
                    st.warning(
                        "Pour lire les images installez : "
                        "pip install pytesseract Pillow "
                        "et Tesseract OCR sur votre PC"
                    )
    # ─── FIN CV IMPORT ───────────────────────

    st.divider()

    if st.button("Demarrer l'onboarding"):
        if nom:
            st.session_state.employe = {
                "nom": nom,
                "poste": poste,
                "date": str(date_debut),
                "cv": cv_text
            }
            with st.spinner("Generation du message de bienvenue..."):
                bienvenue = ask_agent(
                    f"Genere un message de bienvenue pour "
                    f"{nom}, poste: {poste}, "
                    f"date debut: {date_debut}",
                    []
                )
            st.session_state.messages.append({
                "role": "assistant",
                "content": bienvenue
            })
            st.success(f"Bienvenue {nom} !")
            st.rerun()
        else:
            st.error("Veuillez entrer un nom !")

    if st.session_state.employe:
        e = st.session_state.employe
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, #2a2a2a, #1a1a1a);
            border: 1px solid #FF6B00;
            border-radius: 10px;
            padding: 15px;
            margin-top: 10px;
        ">
            <p style="color:#FF6B00; font-weight:bold; margin:0;">
                Employe connecte
            </p>
            <p style="color:white; margin:5px 0;">
                <b>{e['nom']}</b>
            </p>
            <p style="color:#aaaaaa; margin:0;">
                {e['poste']} | {e['date']}
            </p>
        </div>
        """, unsafe_allow_html=True)
# ─────────────────────────────────────────
# 6. Tabs
# ─────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "Chat",
    "Planning",
    "Formations",
    "Score"
])

# ════════════════════════════════════════
# TAB 1 — CHAT
# ════════════════════════════════════════
with tab1:
    st.markdown("""
    <h3 style="color:#FF6B00;">Posez vos questions</h3>
    """, unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ex: Quels sont mes horaires ? Genere mon planning..."):
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("L'agent reflechit..."):
                question_complete = prompt
                if st.session_state.employe:
                    e = st.session_state.employe
                    question_complete = (
                        f"{prompt} "
                        f"(Employe: {e['nom']}, "
                        f"Poste: {e['poste']}, "
                        f"Date: {e['date']})"
                    )
                reponse = ask_agent(
                    question_complete,
                    st.session_state.chat_history
                )
                st.write(reponse)

        st.session_state.messages.append({
            "role": "assistant",
            "content": reponse
        })
        st.session_state.chat_history.append({
            "role": "user", "content": prompt
        })
        st.session_state.chat_history.append({
            "role": "assistant", "content": reponse
        })

# ════════════════════════════════════════
# TAB 2 — PLANNING
# ════════════════════════════════════════
with tab2:
    st.markdown("""
    <h3 style="color:#FF6B00;">Planning 30 premiers jours</h3>
    """, unsafe_allow_html=True)

    if st.session_state.employe:
        e = st.session_state.employe
        st.markdown(f"""
        <div style="
            background:#1a1a1a;
            border:1px solid #FF6B00;
            border-radius:10px;
            padding:15px;
            margin-bottom:15px;
        ">
            <p style="color:#FF6B00; margin:0;">
                Planning pour : <b style="color:white">{e['nom']}</b>
                — {e['poste']} — Debut : {e['date']}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # APRÈS
        if st.button("Generer mon planning", use_container_width=True):
         with st.spinner("Generation du planning..."):
          info_texte = f"Nom: {e['nom']}, Poste: {e['poste']}, Date debut: {e['date']}"
          planning = ask_agent(
                f"Genere un planning detaille sur 30 jours pour cet employe : {info_texte}",
              []
                    )
         st.success("Planning genere !")
         st.markdown(planning)
    else:
        st.markdown("""
        <div style="
            background:#1a1a1a;
            border:1px solid #FF6B00;
            border-radius:10px;
            padding:20px;
            text-align:center;
        ">
            <p style="color:#FF6B00; font-size:1.2em;">
                Remplissez vos informations dans le menu gauche !
            </p>
        </div>
        """, unsafe_allow_html=True)

# ════════════════════════════════════════
# TAB 3 — FORMATIONS
# ════════════════════════════════════════
with tab3:
    st.markdown("""
    <h3 style="color:#FF6B00;">Formations</h3>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div style="
            background:#1a1a1a;
            border:1px solid #FF6B00;
            border-radius:10px;
            padding:15px;
            margin-bottom:10px;
        ">
            <h4 style="color:#FF6B00; margin:0;">Mon plan de formation</h4>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.employe:
            e = st.session_state.employe
            if st.button("Voir mes formations", use_container_width=True):
                with st.spinner("Recherche..."):
                    formations = ask_agent(
                        f"Quelles sont les formations obligatoires "
                        f"pour un {e['poste']} chez Guard Industrie ?",
                        []
                    )
                st.markdown(formations)
        else:
            st.info("Connectez-vous d'abord !")

    with col2:
        st.markdown("""
        <div style="
            background:#1a1a1a;
            border:1px solid #FF6B00;
            border-radius:10px;
            padding:15px;
            margin-bottom:10px;
        ">
            <h4 style="color:#FF6B00; margin:0;">Quiz de formation</h4>
        </div>
        """, unsafe_allow_html=True)

        formation_quiz = st.selectbox("Choisir une formation", [
            "Securite industrielle",
            "Machines CNC",
            "Management d'equipe",
            "Qualite ISO 9001",
            "Informatique et outils",
            "Gestion de projet"
        ])

        if st.button("Lancer le quiz", use_container_width=True):
            with st.spinner("Generation du quiz..."):
                quiz = ask_agent(
                    f"Genere un quiz sur : {formation_quiz}", []
                )
            st.markdown(quiz)

# ════════════════════════════════════════
# TAB 4 — SCORE
# ════════════════════════════════════════
with tab4:
    st.markdown("""
    <h3 style="color:#FF6B00;">Score de progression</h3>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="
        background:#1a1a1a;
        border:1px solid #FF6B00;
        border-radius:10px;
        padding:15px;
        margin-bottom:15px;
    ">
        <p style="color:#aaaaaa; margin:0;">
            Cochez les formations completees
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        f_securite   = st.checkbox("Securite industrielle (25 pts)")
        f_cnc        = st.checkbox("Machines CNC (20 pts)")
        f_management = st.checkbox("Management d'equipe (25 pts)")
    with col2:
        f_iso        = st.checkbox("Qualite ISO 9001 (15 pts)")
        f_info       = st.checkbox("Informatique (10 pts)")
        f_projet     = st.checkbox("Gestion de projet (20 pts)")

    if st.button("Calculer mon score", use_container_width=True):
        formations_faites = []
        if f_securite:   formations_faites.append("securite")
        if f_cnc:        formations_faites.append("cnc")
        if f_management: formations_faites.append("management")
        if f_iso:        formations_faites.append("iso")
        if f_info:       formations_faites.append("informatique")
        if f_projet:     formations_faites.append("gestion_projet")

        points = {
            "securite": 25, "cnc": 20, "management": 25,
            "iso": 15, "informatique": 10, "gestion_projet": 20
        }
        total = sum(points.get(f, 0) for f in formations_faites)

        if formations_faites:
            st.progress(total / 100)

            if total >= 80:
                couleur = "#00FF88"
                niveau = "Expert"
            elif total >= 50:
                couleur = "#FFB700"
                niveau = "Intermediaire"
            else:
                couleur = "#FF4444"
                niveau = "Debutant"

            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1a1a1a, #2a2a2a);
                border: 2px solid {couleur};
                border-radius: 15px;
                padding: 25px;
                text-align: center;
                margin-top: 15px;
            ">
                <h1 style="color:{couleur}; margin:0;">{total}/100</h1>
                <h3 style="color:white; margin:10px 0;">{niveau}</h3>
                <p style="color:#aaaaaa; margin:0;">
                    {len(formations_faites)} formation(s) completee(s)
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.warning("Cochez au moins une formation !")