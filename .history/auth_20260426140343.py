import random
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from database import User, CodeVerification

# 🔐 CONFIG JWT
SECRET_KEY = "secret123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# 🔐 OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# ─────────────────────────────
# CODE VERIFICATION
# ─────────────────────────────

def generer_code():
    return str(random.randint(100000, 999999))


def creer_ou_get_user(db: Session, email: str, nom: str, poste: str, date_embauche: str):
    user = db.query(User).filter(User.email == email).first()

    if not user:
        # convertir date string → date
        date_obj = datetime.strptime(date_embauche, "%Y-%m-%d") if date_embauche else None

        user = User(
            email=email,
            nom=nom,
            poste=poste,
            date_embauche=date_obj
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return user


def sauvegarder_code(db: Session, email: str, code: str):
    # supprimer anciens codes
    db.query(CodeVerification).filter(CodeVerification.email == email).delete()

    new_code = CodeVerification(
        email=email,
        code=code,
        expires_at=datetime.now() + timedelta(minutes=10)
    )

    db.add(new_code)
    db.commit()


def verifier_code(db: Session, email: str, code: str):
    code_db = db.query(CodeVerification).filter(
        CodeVerification.email == email,
        CodeVerification.code == code,
        CodeVerification.expires_at > datetime.now()
    ).first()

    if code_db:
        user = db.query(User).filter(User.email == email).first()

        if user:
            user.is_verified = True
            db.commit()

        db.delete(code_db)
        db.commit()

        return True

    return False

# ─────────────────────────────
# JWT TOKEN
# ─────────────────────────────

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")

        if email is None:
            raise HTTPException(status_code=401, detail="Token invalide")

        return email

    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalide")