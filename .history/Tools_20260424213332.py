from langchain_core.tools import tool
from langchain_ollama import ChatOllama

# Connexion au LLM
llm = ChatOllama(model="llama3.2:3b", temperature=0)

# ─────────────────────────────────────────
# TOOL 1 : Analyse du CV
# ─────────────────────────────────────────
@tool
def cv_analyzer_tool(cv_text: str) -> str:
    """Analyse un CV et suggère des formations adaptées."""
    prompt = f"""
    Analyse ce CV et retourne :
    - niveau : débutant/intermédiaire/expert
    - competences_detectees : liste
    - formations_recommandees : liste
    - points_forts : liste
    - lacunes : liste
    
    CV : {cv_text}
    """
    return llm.invoke(prompt).content

# ─────────────────────────────────────────
# TOOL 2 : Skill Gap
# ─────────────────────────────────────────
@tool
def skill_gap_tool(poste_et_competences: str) -> str:
    """Détecte les compétences manquantes pour un poste donné."""
    competences_requises = {
        "technicien": ["Sécurité industrielle", "Machines CNC", 
                       "Lecture de plans", "Maintenance"],
        "ingenieur":  ["ISO 9001", "Gestion de projet", 
                       "ERP", "AutoCAD"],
        "manager":    ["Management d'équipe", "Reporting", 
                       "Gestion des conflits", "Lean Management"],
        "informaticien": ["Réseaux", "Cybersécurité", 
                          "ERP", "Support technique"]
    }
    prompt = f"""
    Compétences requises par poste : {competences_requises}
    Analyse cette situation : {poste_et_competences}
    Retourne :
    1. Compétences manquantes
    2. Formations recommandées avec durée
    3. Priorité (urgent / normal / optionnel)
    """
    return llm.invoke(prompt).content

# ─────────────────────────────────────────
# TOOL 3 : Score onboarding
# ─────────────────────────────────────────
@tool
def onboarding_score_tool(formations_completees: str) -> str:
    """Calcule le score de progression de l'employé."""
    scores = {
        "securite":      25,
        "cnc":           20,
        "management":    25,
        "iso":           15,
        "informatique":  10,
        "gestion_projet":20
    }
    total = 0
    details = []
    for formation, points in scores.items():
        if formation in formations_completees.lower():
            total += points
            details.append(f"✅ {formation} : +{points} points")

    if total >= 80:
        niveau = "🟢 Expert"
    elif total >= 50:
        niveau = "🟡 Intermédiaire"
    else:
        niveau = "🔴 Débutant"

    return f"""
📊 Score d'onboarding : {total}/100
🎯 Niveau : {niveau}
Détails :
{chr(10).join(details) if details else "Aucune formation complétée"}
    """

# ─────────────────────────────────────────
# TOOL 4 : Planning intelligent
# ─────────────────────────────────────────
@tool
@tool
def smart_planning_tool(info: str) -> str:
    """Génère un planning d'onboarding sur 30 jours. 
    Le paramètre info doit être une chaine de texte contenant 
    le nom, poste et date de debut de l employe."""
    prompt = f"""
    Génère un planning d'onboarding détaillé sur 30 jours.
    Informations employé : {info}
    Format :
    - Semaine 1 : actions jour par jour
    - Semaine 2 : actions jour par jour
    - Semaine 3 : formations techniques
    - Semaine 4 : autonomie progressive
    """
    return llm.invoke(prompt).content

# ─────────────────────────────────────────
# TOOL 5 : Quiz formation
# ─────────────────────────────────────────
@tool
def quiz_tool(formation: str) -> str:
    """Génère un quiz de 5 questions QCM sur une formation."""
    prompt = f"""
    Génère un quiz de 5 questions QCM sur : {formation}
    
    Format pour chaque question :
    Question X : ...
    A) ...
    B) ...
    C) ...
    D) ...
    Bonne réponse : X) ...
    """
    return llm.invoke(prompt).content

# ─────────────────────────────────────────
# TOOL 6 : Message de bienvenue
# ─────────────────────────────────────────
@tool
def welcome_message_tool(info_employe: str) -> str:
    """Génère un message de bienvenue personnalisé pour un nouvel employé."""
    prompt = f"""
    Génère un message de bienvenue chaleureux et professionnel
    pour un nouvel employé de Guard Industrie.
    
    Informations : {info_employe}
    
    Inclure :
    - Accueil personnalisé avec le prénom
    - Présentation rapide de Guard Industrie
    - Ce qui l'attend la première semaine
    - Contacts importants (RH, sécurité, IT)
    - Message d'encouragement
    """
    return llm.invoke(prompt).content

# ─────────────────────────────────────────
# Liste exportée pour agent.py
# ─────────────────────────────────────────
all_tools = [
    cv_analyzer_tool,
    skill_gap_tool,
    onboarding_score_tool,
    smart_planning_tool,
    quiz_tool,
    welcome_message_tool
]

# ─────────────────────────────────────────
# TEST RAPIDE
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("🧪 TEST 1 : Score onboarding")
    print(onboarding_score_tool.invoke("securite, cnc, informatique"))

    print("=" * 50)
    print("🧪 TEST 2 : Message de bienvenue")
    print(welcome_message_tool.invoke(
        "Nom: Ahmed, Poste: Technicien, Date début: 01/05/2025"
    ))

    print("=" * 50)
    print("🧪 TEST 3 : Quiz sécurité")
    print(quiz_tool.invoke("Sécurité industrielle"))