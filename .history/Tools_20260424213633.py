from langchain_core.tools import tool
from langchain_ollama import ChatOllama

# Connexion au LLM
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    timeout=120,
    num_predict=500
)

@tool
def cv_analyzer_tool(cv_text: str) -> str:
    """Analyse un CV et suggère des formations adaptées."""
    prompt = f"""
    Analyse ce CV et retourne :
    - niveau : debutant/intermediaire/expert
    - competences_detectees : liste
    - formations_recommandees : liste
    - points_forts : liste
    - lacunes : liste
    CV : {cv_text}
    """
    return llm.invoke(prompt).content

@tool
def skill_gap_tool(poste_et_competences: str) -> str:
    """Detecte les competences manquantes pour un poste donne."""
    competences_requises = {
        "technicien": ["Securite industrielle", "Machines CNC",
                       "Lecture de plans", "Maintenance"],
        "ingenieur":  ["ISO 9001", "Gestion de projet",
                       "ERP", "AutoCAD"],
        "manager":    ["Management equipe", "Reporting",
                       "Gestion des conflits", "Lean Management"],
        "informaticien": ["Reseaux", "Cybersecurite",
                          "ERP", "Support technique"]
    }
    prompt = f"""
    Competences requises par poste : {competences_requises}
    Analyse cette situation : {poste_et_competences}
    Retourne :
    1. Competences manquantes
    2. Formations recommandees avec duree
    3. Priorite (urgent / normal / optionnel)
    """
    return llm.invoke(prompt).content

@tool
def onboarding_score_tool(formations_completees: str) -> str:
    """Calcule le score de progression de l employe."""
    scores = {
        "securite":       25,
        "cnc":            20,
        "management":     25,
        "iso":            15,
        "informatique":   10,
        "gestion_projet": 20
    }
    total = 0
    details = []
    for formation, points in scores.items():
        if formation in formations_completees.lower():
            total += points
            details.append(f"{formation} : +{points} points")

    if total >= 80:
        niveau = "Expert"
    elif total >= 50:
        niveau = "Intermediaire"
    else:
        niveau = "Debutant"

    return f"""
Score d onboarding : {total}/100
Niveau : {niveau}
Details :
{chr(10).join(details) if details else "Aucune formation completee"}
    """

@tool
def smart_planning_tool(info: str) -> str:
    """Genere un planning d onboarding sur 30 jours.
    Le parametre info doit etre une chaine de texte contenant
    le nom, poste et date de debut de l employe."""
    prompt = f"""
    Genere un planning d onboarding detaille sur 30 jours.
    Informations employe : {info}
    Format :
    - Semaine 1 : actions jour par jour
    - Semaine 2 : actions jour par jour
    - Semaine 3 : formations techniques
    - Semaine 4 : autonomie progressive
    - Inclure les formations obligatoires avec dates
    """
    return llm.invoke(prompt).content

@tool
def quiz_tool(formation: str) -> str:
    """Genere un quiz de 5 questions QCM sur une formation."""
    prompt = f"""
    Genere un quiz de 5 questions QCM sur : {formation}
    Format pour chaque question :
    Question X : ...
    A) ...
    B) ...
    C) ...
    D) ...
    Bonne reponse : X) ...
    """
    return llm.invoke(prompt).content

@tool
def welcome_message_tool(info_employe: str) -> str:
    """Genere un message de bienvenue personnalise pour un nouvel employe."""
    prompt = f"""
    Genere un message de bienvenue chaleureux et professionnel
    pour un nouvel employe de Guard Industrie.
    Informations : {info_employe}
    Inclure :
    - Accueil personnalise avec le prenom
    - Presentation rapide de Guard Industrie
    - Ce qui l attend la premiere semaine
    - Contacts importants
    - Message d encouragement
    """
    return llm.invoke(prompt).content

# Liste exportee pour agent.py
all_tools = [
    cv_analyzer_tool,
    skill_gap_tool,
    onboarding_score_tool,
    smart_planning_tool,
    quiz_tool,
    welcome_message_tool
]

if __name__ == "__main__":
    print("Test score :")
    print(onboarding_score_tool.invoke("securite, cnc"))