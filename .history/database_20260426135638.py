from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Date
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# ✅ SQLite (simple)
DATABASE_URL = "sqlite:///./guard_industrie.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

# ─────────────────────────────
# TABLE USERS
# ─────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    nom = Column(String, nullable=False)
    poste = Column(String, nullable=False)
    date_embauche = Column(Date, nullable=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

# ─────────────────────────────
# TABLE CODE VERIFICATION
# ─────────────────────────────
class CodeVerification(Base):
    __tablename__ = "codes_verification"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=False)
    code = Column(String, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.now)

# ✅ créer tables automatiquement
Base.metadata.create_all(bind=engine)

print("✅ SQLite connecté et tables créées !")

# ─────────────────────────────
# SESSION DB
# ─────────────────────────────
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()