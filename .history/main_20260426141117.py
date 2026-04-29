from fastapi import FastAPI, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import get_db, User
from sqlalchemy.orm import Session
from agent import ask_agent
import pypdf
import io
from auth import (
    generer_code,
    creer_ou_get_user,
    sauvegarder_code,
    verifier_code,
    create_access_token,
    get_current_user
)

app = FastAPI()
class LoginRequest(BaseModel):
    email: str
@app.post("/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()

    if not user:
        return {"status": "erreur", "message": "Utilisateur non trouvé"}

    if not user.is_verified:
        return {"status": "erreur", "message": "Compte non vérifié"}

    token = create_access_token({"sub": user.email})

    return {
        "status": "ok",
        "access_token": token,
        "user": {
            "nom": user.nom,
            "email": user.email,
            "poste": user.poste
        }
    }
# ─────────────────────────────────────────
# Autoriser React à communiquer avec FastAPI
# ─────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# Modèles de données
# ─────────────────────────────────────────
class QuestionRequest(BaseModel):
    question: str
    chat_history: list = []

class EmployeRequest(BaseModel):
    nom: str
    poste: str
    date: str
    cv: str = ""

# ─────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────

@app.get("/")
def home():
    return {"message": "Agent Onboarding Guard Industrie"}

@app.post("/chat")
def chat(request: QuestionRequest, user: str = Depends(get_current_user)):
    reponse = ask_agent(request.question, request.chat_history)
    return {"reponse": reponse}

@app.post("/bienvenue")
def bienvenue(employe: EmployeRequest):
    question = (
        f"Genere un message de bienvenue pour "
        f"{employe.nom}, poste: {employe.poste}, "
        f"date debut: {employe.date}"
    )
    reponse = ask_agent(question, [])
    return {"reponse": reponse}

@app.post("/planning")
def planning(employe: EmployeRequest):
    question = (
        f"Genere un planning detaille sur 30 jours pour "
        f"Nom: {employe.nom}, Poste: {employe.poste}, "
        f"Date debut: {employe.date}"
    )
    reponse = ask_agent(question, [])
    return {"reponse": reponse}

@app.post("/formations")
def formations(employe: EmployeRequest):
    question = (
        f"Quelles sont les formations obligatoires "
        f"pour un {employe.poste} chez Guard Industrie ?"
    )
    reponse = ask_agent(question, [])
    return {"reponse": reponse}

@app.post("/quiz")
def quiz(request: QuestionRequest):
    question = f"Genere un quiz sur : {request.question}"
    reponse = ask_agent(question, [])
    return {"reponse": reponse}

@app.post("/score")
def score(request: QuestionRequest):
    question = (
        f"Calcule mon score onboarding, "
        f"formations completees : {request.question}"
    )
    reponse = ask_agent(question, [])
    return {"reponse": reponse}

@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):
    contenu = await file.read()
    if file.content_type == "application/pdf":
        try:
            pdf_reader = pypdf.PdfReader(io.BytesIO(contenu))
            texte = ""
            for page in pdf_reader.pages:
                texte += page.extract_text()
            return {"texte": texte, "status": "ok"}
        except Exception as e:
            return {"texte": "", "status": f"erreur: {e}"}
    return {"texte": "", "status": "format non supporte"}