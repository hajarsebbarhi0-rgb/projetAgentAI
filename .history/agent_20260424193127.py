from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from tools import all_tools  # ← importe tes 6 tools

# ─────────────────────────────────────────
# 1. Connexion au LLM
# ─────────────────────────────────────────
llm = ChatOllama(model="llama3.2:3b", temperature=0)

# ─────────────────────────────────────────
# 2. Charger la base vectorielle RAG
#    (créée par ta collègue dans le .ipynb)
# ─────────────────────────────────────────
embeddings = OllamaEmbeddings(model="nomic-embed-text")

vectorstore = Chroma(
    persist_directory="onboarding_db",  # ← dossier créé par ta collègue
    embedding_function=embeddings
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

print("✅ Base RAG chargée !")

# ─────────────────────────────────────────
# 3. Créer un tool RAG
#    (pour que l'agent puisse chercher dans les docs)
# ─────────────────────────────────────────
@tool
def rag_search_tool(question: str) -> str:
    """Cherche dans les documents de Guard Industrie :
    règlement intérieur, formations, fiches postes, guide onboarding.
    Utilise ce tool pour toute question sur les règles, horaires,
    sanctions, formations obligatoires, procédures d'intégration."""
    
    docs = retriever.invoke(question)
    
    if not docs:
        return "Aucune information trouvée dans les documents."
    
    resultats = []
    for i, doc in enumerate(docs):
        resultats.append(f"📄 Source {i+1} :\n{doc.page_content}")
    
    return "\n\n".join(resultats)

# ─────────────────────────────────────────
# 4. Tous les tools ensemble
# ─────────────────────────────────────────
tous_les_tools = all_tools + [rag_search_tool]

print(f"✅ {len(tous_les_tools)} tools chargés !")

# ─────────────────────────────────────────
# 5. Prompt système de l'agent
# ─────────────────────────────────────────
prompt = ChatPromptTemplate.from_messages([
    ("system", """Tu es un assistant RH intelligent de Guard Industrie.
    Tu aides les nouveaux employés dans leur intégration.
    
    Tu as accès à ces outils :
    - rag_search_tool : pour répondre aux questions sur le règlement, 
      les formations, les horaires, les procédures
    - cv_analyzer_tool : pour analyser un CV
    - skill_gap_tool : pour détecter les compétences manquantes
    - onboarding_score_tool : pour calculer le score de progression
    - smart_planning_tool : pour générer un planning sur 30 jours
    - quiz_tool : pour générer un quiz après une formation
    - welcome_message_tool : pour créer un message de bienvenue
    
    Règles :
    - Réponds toujours en français
    - Sois chaleureux et professionnel
    - Utilise toujours le bon tool selon la question
    - Si tu ne sais pas, dis-le honnêtement
    """),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# ─────────────────────────────────────────
# 6. Créer l'agent
# ─────────────────────────────────────────
agent = create_tool_calling_agent(
    llm=llm,
    tools=tous_les_tools,
    prompt=prompt
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tous_les_tools,
    verbose=True,        # ← affiche ce que fait l'agent (utile pour débugger)
    max_iterations=5     # ← max 5 étapes par réponse
)

print("✅ Agent créé !")

# ─────────────────────────────────────────
# 7. Fonction principale à appeler depuis app.py
# ─────────────────────────────────────────
def ask_agent(question: str, chat_history: list = []) -> str:
    """Envoie une question à l'agent et retourne sa réponse."""
    try:
        response = agent_executor.invoke({
            "input": question,
            "chat_history": chat_history
        })
        return response["output"]
    except Exception as e:
        return f"❌ Erreur : {str(e)}"

# ─────────────────────────────────────────
# 8. TEST RAPIDE
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🧪 TEST 1 : Question sur le règlement")
    print(ask_agent("Que faire en cas d'accident au travail ?"))

    print("\n" + "="*50)
    print("🧪 TEST 2 : Planning")
    print(ask_agent("Génère un planning pour Ahmed, technicien, début le 01/05/2025"))

    print("\n" + "="*50)
    print("🧪 TEST 3 : Score")
    print(ask_agent("Calcule mon score, j'ai fait securite et cnc"))