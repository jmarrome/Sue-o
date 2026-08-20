from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import engine, SessionLocal, Base
from models import SolicitudCreditoDB
from fastapi.staticfiles import StaticFiles
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
# --- CORS: permite que el navegador haga fetch sin bloqueos ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # en producción, reemplaza "*" por tu dominio real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Sirve los archivos estáticos (CSS/JS si los separas después) ---
app.mount("/static", StaticFiles(directory="static"), name="static")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class SolicitudCredito(BaseModel):
    cedula: str
    score: int

# --- Ruta raíz: sirve el dashboard directamente ---
@app.get("/")
def dashboard():
    return FileResponse("static/index.html")

@app.post("/evaluar-credito")
def evaluar_credito(solicitud: SolicitudCredito, db: Session = Depends(get_db)):
    if solicitud.score > 650:
        resultado = "Aprobado"
        cupo = 1_000_000
    else:
        resultado = "Rechazado"
        cupo = None

    registro = SolicitudCreditoDB(
        cedula=solicitud.cedula,
        score=solicitud.score,
        resultado=resultado,
        cupo=cupo
    )
    db.add(registro)
    db.commit()
    db.refresh(registro)

    return {
        "id": registro.id,
        "cedula": registro.cedula,
        "resultado": registro.resultado,
        "cupo": registro.cupo
    }

@app.get("/solicitudes")
def listar_solicitudes(db: Session = Depends(get_db)):
    return db.query(SolicitudCreditoDB).order_by(SolicitudCreditoDB.id.desc()).all()