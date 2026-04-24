from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, AIMessage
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
    sanctions, formations obligatoires, procédures d intégration."""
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
llm_with_tools = llm.bind_tools(tous_les_tools)
print(f"✅ {len(tous_les_tools)} tools chargés !")

# ─────────────────────────────────────────
# 5. Dictionnaire des tools pour exécution
# ─────────────────────────────────────────
tools_dict = {t.name: t for t in tous_les_tools}

# ─────────────────────────────────────────
# 6. Fonction principale
# ─────────────────────────────────────────
def ask_agent(question: str, chat_history: list = []) -> str:
    try:
        # Construire les messages
        messages = [
            {
                "role": "system",
                "content": """Tu es un assistant RH intelligent de Guard Industrie.
                Tu aides les nouveaux employés dans leur intégration.
                Tu as accès à des outils pour répondre aux questions.
                Réponds toujours en français, sois chaleureux et professionnel."""
            }
        ]

        # Ajouter l'historique
        for msg in chat_history:
            messages.append(msg)

        # Ajouter la question
        messages.append({"role": "user", "content": question})

        # Appel au LLM avec tools
        response = llm_with_tools.invoke(messages)

        # Si l'agent veut utiliser un tool
        if response.tool_calls:
            tool_name = response.tool_calls[0]["name"]
            tool_args = response.tool_calls[0]["args"]

            print(f"🔧 Tool utilisé : {tool_name}")

            # Exécuter le tool
            if tool_name in tools_dict:
                tool_result = tools_dict[tool_name].invoke(tool_args)
            else:
                tool_result = "Tool non trouvé"

            # Renvoyer le résultat au LLM pour formuler la réponse
            messages.append(response)
            messages.append({
                "role": "tool",
                "content": str(tool_result),
                "tool_call_id": response.tool_calls[0]["id"]
            })

            final_response = llm_with_tools.invoke(messages)
            return final_response.content

        # Si pas de tool, réponse directe
        return response.content

    except Exception as e:
        return f"❌ Erreur : {str(e)}"

# ─────────────────────────────────────────
# 7. TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🧪 TEST 1 : Règlement")
    print(ask_agent("Que faire en cas d'accident au travail ?"))

    print("\n" + "="*50)
    print("🧪 TEST 2 : Score")
    print(ask_agent("Calcule mon score, j'ai fait securite et cnc"))