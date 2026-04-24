from pathlib import Path
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
import os, shutil

# ─────────────────────────────────────────
# 1. Charger les documents
# ─────────────────────────────────────────
print("📂 Chargement des documents...")
documents = []

# Charger le PDF
pdf_path = "REGLEMENT-INTERIEUR.pdf"
if os.path.exists(pdf_path):
    loader = PyPDFLoader(pdf_path)
    documents.extend(loader.load())
    print(f"✅ PDF chargé !")

# Charger les fichiers texte
txt_files = ["formations.txt", "onboarding.txt", "fiches_postes.txt"]
for txt in txt_files:
    if os.path.exists(txt):
        loader = TextLoader(txt, encoding="utf-8")
        documents.extend(loader.load())
        print(f"✅ {txt} chargé !")

print(f"\n📄 Total : {len(documents)} documents chargés")

# ─────────────────────────────────────────
# 2. Découper en chunks
# ─────────────────────────────────────────
print("\n✂️ Découpage en chunks...")
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = splitter.split_documents(documents)
print(f"✅ {len(chunks)} chunks créés !")

# ─────────────────────────────────────────
# 3. Créer la base vectorielle
# ─────────────────────────────────────────
print("\n🧠 Création de la base vectorielle...")

if os.path.exists("onboarding_db"):
    shutil.rmtree("onboarding_db")

embeddings = OllamaEmbeddings(model="nomic-embed-text")

vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="onboarding_db"
)

print("✅ Base vectorielle créée !")
print("📁 Dossier onboarding_db prêt !")