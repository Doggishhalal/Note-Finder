from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import sqlite3
import os
from datetime import datetime

# ============================================================================
# Gewichtungen für Notentypen
# ============================================================================

GRADE_WEIGHTS = {
    "Schularbeit": 3,  # Höchste Gewichtung
    "Projekt": 2,      # Mittlere Gewichtung
    "Test": 1,         # Niedrigste Gewichtung
    None: 1            # Standard Gewichtung für keine Angabe
}

# ============================================================================
# Datenbank-Initialisierung
# ============================================================================

DB_PATH = "grades.db"

def init_database():
    """Initialisiere die SQLite-Datenbank mit den erforderlichen Tabellen."""
    if os.path.exists(DB_PATH):
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Tabelle für Fächer
    cursor.execute("""
        CREATE TABLE subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    
    # Tabelle für Noten
    cursor.execute("""
        CREATE TABLE grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER NOT NULL,
            value REAL NOT NULL,
            type TEXT,
            date TEXT,
            FOREIGN KEY (subject_id) REFERENCES subjects(id)
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"✓ Datenbank '{DB_PATH}' erfolgreich erstellt")


def get_db():
    """Verbindung zur Datenbank herstellen."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================================
# Pydantic Models
# ============================================================================

class SubjectCreate(BaseModel):
    name: str


class SubjectResponse(BaseModel):
    id: int
    name: str


class GradeCreate(BaseModel):
    value: float
    type: Optional[str] = None
    date: Optional[str] = None


class GradeResponse(BaseModel):
    id: int
    subject_id: int
    value: float
    type: Optional[str]
    date: Optional[str]


class AverageResponse(BaseModel):
    average: float
    count: int


# ============================================================================
# FastAPI App Initialisierung
# ============================================================================

app = FastAPI(
    title="Notenverwaltungs-API",
    description="Eine einfache REST-API zur Verwaltung von Schulnoten",
    version="1.0.0"
)

# CORS aktivieren für Frontend-Zugriff
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Datenbank beim Start initialisieren
@app.on_event("startup")
async def startup_event():
    init_database()
    print("Server gestartet auf http://127.0.0.1:8000")


# ============================================================================
# SUBJECTS Endpoints
# ============================================================================

@app.get("/subjects", response_model=List[SubjectResponse])
async def get_subjects():
    """Alle Fächer abrufen."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM subjects ORDER BY name")
    subjects = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return subjects


@app.post("/subjects", response_model=SubjectResponse)
async def create_subject(subject: SubjectCreate):
    """Neues Fach erstellen."""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO subjects (name) VALUES (?)", (subject.name,))
        conn.commit()
        subject_id = cursor.lastrowid
        conn.close()
        return {"id": subject_id, "name": subject.name}
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Fach '{subject.name}' existiert bereits")
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/subjects/{subject_id}")
async def delete_subject(subject_id: int):
    """Fach löschen (und alle zugehörigen Noten)."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Prüfe, ob Fach existiert
    cursor.execute("SELECT id FROM subjects WHERE id = ?", (subject_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Fach nicht gefunden")
    
    # Lösche Noten des Fachs
    cursor.execute("DELETE FROM grades WHERE subject_id = ?", (subject_id,))
    # Lösche das Fach
    cursor.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
    
    conn.commit()
    conn.close()
    return {"message": f"Fach {subject_id} und zugehörige Noten wurden gelöscht"}


# ============================================================================
# GRADES Endpoints
# ============================================================================

@app.get("/subjects/{subject_id}/grades", response_model=List[GradeResponse])
async def get_grades(subject_id: int):
    """Alle Noten eines Fachs abrufen."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Prüfe, ob Fach existiert
    cursor.execute("SELECT id FROM subjects WHERE id = ?", (subject_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Fach nicht gefunden")
    
    cursor.execute(
        "SELECT id, subject_id, value, type, date FROM grades WHERE subject_id = ? ORDER BY date DESC",
        (subject_id,)
    )
    grades = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return grades


@app.post("/subjects/{subject_id}/grades", response_model=GradeResponse)
async def create_grade(subject_id: int, grade: GradeCreate):
    """Neue Note zu einem Fach hinzufügen."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Prüfe, ob Fach existiert
    cursor.execute("SELECT id FROM subjects WHERE id = ?", (subject_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Fach nicht gefunden")
    
    # Setze Datum auf heute, wenn nicht angegeben
    date = grade.date or datetime.now().strftime("%Y-%m-%d")
    
    try:
        cursor.execute(
            "INSERT INTO grades (subject_id, value, type, date) VALUES (?, ?, ?, ?)",
            (subject_id, grade.value, grade.type, date)
        )
        conn.commit()
        grade_id = cursor.lastrowid
        conn.close()
        return {
            "id": grade_id,
            "subject_id": subject_id,
            "value": grade.value,
            "type": grade.type,
            "date": date
        }
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/grades/{grade_id}")
async def delete_grade(grade_id: int):
    """Note löschen."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Prüfe, ob Note existiert
    cursor.execute("SELECT id FROM grades WHERE id = ?", (grade_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Note nicht gefunden")
    
    cursor.execute("DELETE FROM grades WHERE id = ?", (grade_id,))
    conn.commit()
    conn.close()
    return {"message": f"Note {grade_id} wurde gelöscht"}


# ============================================================================
# Helper Functions für gewichtete Durchschnitte
# ============================================================================

def calculate_weighted_average(grades_data: List[dict]) -> float:
    """
    Berechnet den gewichteten Durchschnitt basierend auf Notentypen.
    Gewichtungen: Schularbeit=3, Projekt=2, Test=1
    """
    if not grades_data:
        return 0.0
    
    total_weighted_value = 0.0
    total_weight = 0
    
    for grade in grades_data:
        grade_type = grade["type"]
        weight = GRADE_WEIGHTS.get(grade_type, 1)
        total_weighted_value += grade["value"] * weight
        total_weight += weight
    
    if total_weight == 0:
        return 0.0
    
    return total_weighted_value / total_weight


# ============================================================================
# AVERAGES Endpoints
# ============================================================================

@app.get("/subjects/{subject_id}/average", response_model=AverageResponse)
async def get_subject_average(subject_id: int):
    """Gewichteter Durchschnitt eines Fachs berechnen.
    
    Gewichtungen:
    - Schularbeit: 3x
    - Projekt: 2x
    - Test: 1x
    """
    conn = get_db()
    cursor = conn.cursor()
    
    # Prüfe, ob Fach existiert
    cursor.execute("SELECT id FROM subjects WHERE id = ?", (subject_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Fach nicht gefunden")
    
    cursor.execute(
        "SELECT value, type FROM grades WHERE subject_id = ? ORDER BY date DESC",
        (subject_id,)
    )
    grades_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    count = len(grades_data)
    if count == 0:
        return {"average": 0.0, "count": 0}
    
    weighted_avg = calculate_weighted_average(grades_data)
    return {"average": round(weighted_avg, 2), "count": count}


@app.get("/average", response_model=AverageResponse)
async def get_global_average():
    """Gewichteter Gesamtdurchschnitt aller Noten berechnen.
    
    Gewichtungen:
    - Schularbeit: 3x
    - Projekt: 2x
    - Test: 1x
    """
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT value, type FROM grades")
    grades_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    count = len(grades_data)
    if count == 0:
        return {"average": 0.0, "count": 0}
    
    weighted_avg = calculate_weighted_average(grades_data)
    return {"average": round(weighted_avg, 2), "count": count}


# ============================================================================
# Health Check Endpoint
# ============================================================================

@app.get("/health")
async def health_check():
    """Health Check Endpoint."""
    return {"status": "ok", "message": "API läuft"}


if __name__ == "__main__":
    import uvicorn
    init_database()
    uvicorn.run(app, host="127.0.0.1", port=8000)
