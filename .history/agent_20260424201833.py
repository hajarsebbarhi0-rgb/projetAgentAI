from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.tools import tool
from tools import all_tools

# ─────────────────────────────────────────
# 1. Connexion au LLM
# ─────────────────────────────────────────
llm = ChatOllama(model="llama3.2:3b", temperature=0)

# ─────────────────────────────────────────
# 2. Charger la base RAG
# ─────────────────────────────────────────
embeddings = OllamaEmbeddings(model="nomic-embed-text")

vectorstore = Chroma(
    persist_directory="onboarding_db",
    embedding_function=embeddings
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 4})
print("✅ Base RAG chargée !")

# ─────────────────────────────────────────
# 3. Tool RAG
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
# 4. Tous les tools
# ─────────────────────────────────────────
tous_les_tools = all_tools + [rag_search_tool]
print(f"✅ {len(tous_les_tools)} tools chargés !")

# ─────────────────────────────────────────
# 5. Prompt
# ─────────────────────────────────────────
prompt = ChatPromptTemplate.from_messages([
    ("system", """Tu es un assistant RH intelligent de Guard Industrie.
    Tu aides les nouveaux employés dans leur intégration.
    Tu as accès à des outils pour :
    - Répondre aux questions sur le règlement et les formations
    - Analyser un CV
    - Détecter les compétences manquantes
    - Calculer le score de progression
    - Générer un planning sur 30 jours
    - Générer un quiz après une formation
    - Créer un message de bienvenue
    Réponds toujours en français, sois chaleureux et professionnel.
    """),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# ─────────────────────────────────────────
# 6. Créer l'agent
# ─────────────────────────────────────────
agent = create_openai_tools_agent(
    llm=llm,
    tools=tous_les_tools,
    prompt=prompt
)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tous_les_tools,
    verbose=True,
    max_iterations=5,
    handle_parsing_errors=True
)

print("✅ Agent créé !")

# ─────────────────────────────────────────
# 7. Fonction principale
# ─────────────────────────────────────────
def ask_agent(question: str, chat_history: list = []) -> str:
    try:
        response = agent_executor.invoke({
            "input": question,
            "chat_history": chat_history
        })
        return response["output"]
    except Exception as e:
        return f"❌ Erreur : {str(e)}"

# ─────────────────────────────────────────
# 8. TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    print(ask_agent("Que faire en cas d'accident au travail ?"))