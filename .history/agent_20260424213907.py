from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.tools import tool
from tools import all_tools

# ─────────────────────────────────────────
# 1. Connexion au LLM
# ─────────────────────────────────────────
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    timeout=120,
    num_predict=500
)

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
    reglement interieur, formations, fiches postes, guide onboarding.
    Utilise ce tool pour toute question sur les regles, horaires,
    sanctions, formations obligatoires, procedures integration."""
    docs = retriever.invoke(question)
    if not docs:
        return "Aucune information trouvee dans les documents."
    resultats = []
    for i, doc in enumerate(docs):
        resultats.append(f"Source {i+1} :\n{doc.page_content}")
    return "\n\n".join(resultats)

# ─────────────────────────────────────────
# 4. Tous les tools
# ─────────────────────────────────────────
tous_les_tools = all_tools + [rag_search_tool]
llm_with_tools = llm.bind_tools(tous_les_tools)
tools_dict = {t.name: t for t in tous_les_tools}
print(f"✅ {len(tous_les_tools)} tools chargés !")

# ─────────────────────────────────────────
# 5. Fonction principale
# ─────────────────────────────────────────
def ask_agent(question: str, chat_history: list = []) -> str:
    try:
        # Système prompt
        messages = [
            {
                "role": "system",
                "content": """Tu es un assistant RH de Guard Industrie.
                Tu aides les nouveaux employes dans leur integration.
                
                IMPORTANT : Quand tu utilises un tool, tu dois toujours
                passer les arguments comme une chaine de texte simple,
                jamais comme un dictionnaire.
                
                Par exemple pour welcome_message_tool :
                - CORRECT : "Nom: Ahmed, Poste: Technicien, Date: 2026-01-01"
                - INCORRECT : {"nom": "Ahmed", "poste": "Technicien"}
                
                Pour smart_planning_tool :
                - CORRECT : "Nom: Ahmed, Poste: Technicien, Date debut: 2026-01-01"
                - INCORRECT : {"nom": "Ahmed"}
                
                Reponds toujours en francais, sois chaleureux et professionnel."""
            }
        ]

        # Historique
        for msg in chat_history:
            messages.append(msg)

        # Question
        messages.append({"role": "user", "content": question})

        # Appel LLM
        response = llm_with_tools.invoke(messages)

        # Si tool appelé
        if response.tool_calls:
            tool_call = response.tool_calls[0]
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"🔧 Tool : {tool_name} | Args : {tool_args}")

            # Convertir les args en string si c'est un dict
            if tool_name in tools_dict:
                if isinstance(tool_args, dict):
                    # Convertir dict en string propre
                    args_str = ", ".join(
                        f"{k}: {v}" for k, v in tool_args.items()
                    )
                    # Trouver le bon paramètre du tool
                    tool_func = tools_dict[tool_name]
                    first_param = list(
                        tool_func.args_schema.schema()
                        ["properties"].keys()
                    )[0]
                    tool_result = tool_func.invoke(
                        {first_param: args_str}
                    )
                else:
                    tool_result = tools_dict[tool_name].invoke(tool_args)
            else:
                tool_result = "Tool non trouve"

            # Renvoyer résultat au LLM
            messages.append(response)
            messages.append({
                "role": "tool",
                "content": str(tool_result),
                "tool_call_id": response.tool_calls[0]["id"]
            })

            final_response = llm_with_tools.invoke(messages)
            return final_response.content

        return response.content

    except Exception as e:
        return f"Erreur : {str(e)}"

# ─────────────────────────────────────────
# 6. TEST
# ─────────────────────────────────────────
if __name__ == "__main__":
    print(ask_agent("Que faire en cas d accident ?"))
    print(ask_agent("Calcule mon score, j ai fait securite et cnc"))