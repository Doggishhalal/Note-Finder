# 📚 Notenverwaltungs-Web-App

Eine vollständige Schulprojekt-Anwendung zur Verwaltung von Schulnoten mit FastAPI als Backend und einer modernen HTML/CSS/JavaScript Frontend.

## 🌟 Features

✅ **Fächer verwalten** - Erstelle, bearbeite und lösche Schulenfächere  
✅ **Noten eingeben** - Füge Noten mit Typ und Datum ein  
✅ **Gewichtete Durchschnitte** - Intelligente Berechnung mit unterschiedlichen Gewichtungen  
✅ **Modernes UI** - Responsive Design mit Gradient-Design  
✅ **Vanilla JavaScript** - Ohne Framework, nur Fetch API  
✅ **SQLite Datenbank** - Lokale Persistenz ohne externe DB

### 📊 Notentypen mit Gewichtungen

Die App unterstützt drei verschiedene Notentypen mit intelligenter Gewichtung:

| Notentyp | Gewichtung | Erklärung |
|----------|-----------|-----------|
| **📝 Schularbeit** | **3x** | Höchste Gewichtung - zählt am meisten |
| **🎯 Projekt** | **2x** | Mittlere Gewichtung |
| **✏️ Test** | **1x** | Normale Gewichtung |

**Beispiel:** Eine Schularbeit mit Note 2,5 zählt genauso viel wie drei Tests mit Note 2,5!

## 📋 Projektstruktur

```
noteprojekt/
├── backend/
│   └── main.py              # FastAPI Anwendung
├── frontend/
│   ├── index.html           # HTML Frontend
│   ├── styles.css           # CSS Styling
│   └── app.js               # JavaScript Logik
├── requirements.txt         # Python Dependencies
├── grades.db                # SQLite Datenbank (wird automatisch erstellt)
└── README.md                # Diese Datei
```

## 🛠 Installation

### Voraussetzungen

- Python 3.8+
- Ein moderner Browser
- VS Code (optional, aber empfohlen)

### Schritt 1: Python Dependencies installieren

```powershell
pip install -r requirements.txt
```

### Schritt 2: Backend starten

```powershell
cd backend
uvicorn main:app --reload
```

Die API läuft dann auf: **http://127.0.0.1:8000**

API Dokumentation (automatisch): **http://127.0.0.1:8000/docs**

### Schritt 3: Frontend öffnen

#### Option 1: Mit VS Code Live Server (empfohlen)
1. Installiere die Erweiterung "Live Server" von Ritwick Dey
2. Klicke auf "Go Live" im unteren rechten Bereich
3. Der Browser öffnet sich automatisch

#### Option 2: Direkter Dateizugriff
1. Öffne `frontend/index.html` direkt im Browser
2. Die App funktioniert sofort!

## 🚀 Schnellstart

### Backend in Terminal 1 starten:
```powershell
cd backend
uvicorn main:app --reload
```

### Frontend öffnen:
- VS Code: Rechtsklick auf `frontend/index.html` → "Open with Live Server"
- Oder: `frontend/index.html` direkt im Browser öffnen

## 📖 API Dokumentation

### SUBJECTS Endpoints

**GET /subjects**
```bash
curl http://127.0.0.1:8000/subjects
```
Liefert alle Fächer als JSON-Array.

**POST /subjects**
```bash
curl -X POST http://127.0.0.1:8000/subjects \
  -H "Content-Type: application/json" \
  -d '{"name": "Mathematik"}'
```
Erstellt ein neues Fach.

**DELETE /subjects/{id}**
```bash
curl -X DELETE http://127.0.0.1:8000/subjects/1
```
Löscht ein Fach und alle zugehörigen Noten.

### GRADES Endpoints

**GET /subjects/{id}/grades**
```bash
curl http://127.0.0.1:8000/subjects/1/grades
```
Liefert alle Noten eines Fachs.

**POST /subjects/{id}/grades**
```bash
curl -X POST http://127.0.0.1:8000/subjects/1/grades \
  -H "Content-Type: application/json" \
  -d '{"value": 2.5, "type": "Schularbeit", "date": "2025-12-03"}'
```
Erstellt eine neue Note. 

**Gültige type-Werte:**
- `"Schularbeit"` - 3x Gewichtung
- `"Projekt"` - 2x Gewichtung
- `"Test"` - 1x Gewichtung
- `null` oder `""` - keine Gewichtung (1x)

**DELETE /grades/{id}**
```bash
curl -X DELETE http://127.0.0.1:8000/grades/1
```
Löscht eine Note.

### AVERAGES Endpoints

**GET /subjects/{id}/average**
```bash
curl http://127.0.0.1:8000/subjects/1/average
```
Liefert den **gewichteten Durchschnitt** eines Fachs mit folgender Berechnung:
- Schularbeit: Notenwert × 3
- Projekt: Notenwert × 2
- Test: Notenwert × 1

**Beispiel:**
```
Noten: 1,5 (Schularbeit), 2,0 (Test), 3,0 (Projekt)
Berechnung: (1,5×3 + 2,0×1 + 3,0×2) / (3+1+2) = 14,5 / 6 = 2,42
```

**GET /average**
```bash
curl http://127.0.0.1:8000/average
```
Liefert den **gewichteten Gesamtdurchschnitt** aller Noten aus allen Fächern nach den gleichen Regeln.

### HEALTH CHECK

**GET /health**
```bash
curl http://127.0.0.1:8000/health
```
Überprüft, ob die API läuft.

## 🗄 Datenbank Schema

### subjects Tabelle
```sql
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
```

### grades Tabelle
```sql
CREATE TABLE grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    value REAL NOT NULL,
    type TEXT,
    date TEXT,
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);
```

Die Datenbank wird beim ersten Start automatisch erstellt!

## 🎨 Design Features

- **Gradient Hintergrund** - Schöne Farbverlauf Design
- **Responsive Layout** - Funktioniert auf Handys, Tablets und Desktop
- **Tabellen UI** - Klare Darstellung der Noten
- **Fehlerbehandlung** - Informative Fehlermeldungen
- **Dynamisches Rendering** - Keine Seite aktualisiert sich automatisch

## 📱 Responsive Design

- **Desktop**: Zwei-Spalten Layout (Fächer + Noten)
- **Tablet**: Ein-Spalten Layout
- **Mobil**: Optimiert für kleine Bildschirme

## 🔒 CORS Handling

Die API hat CORS aktiviert, damit das Frontend von überall darauf zugreifen kann.

## 💡 Tipps & Tricks

### Debug-Modus
Falls etwas nicht funktioniert:
1. Öffne die Browser-Console (F12)
2. Überprüfe die Netzwerk-Requests im Tab "Network"
3. Stelle sicher, dass die API auf http://127.0.0.1:8000 läuft

### Datenbank zurücksetzen
Um die Datenbank komplett zu löschen und neu zu starten:
1. Lösche die Datei `grades.db`
2. Starte den Backend neu
3. Die Datenbank wird automatisch neu erstellt

### Beispiel-Daten einfügen
Starten Sie das Backend und nehmen Sie die REST-API-Befehle aus der API-Dokumentation oben.

## 🐛 Bekannte Limitationen

- Keine Benutzer-Authentifizierung (für Schulprojekt nicht nötig)
- SQLite ist nur für lokale Entwicklung gedacht (für Production würde man PostgreSQL verwenden)
- Keine Backup-Funktion (könnte später hinzugefügt werden)

## 📚 Lernziele

Dieses Projekt lehrt:
- ✅ FastAPI Basics
- ✅ REST API Design
- ✅ SQLite mit Python
- ✅ CORS in Web APIs
- ✅ Vanilla JavaScript mit Fetch API
- ✅ HTML/CSS/JavaScript Frontend Development
- ✅ Responsive Web Design
- ✅ Frontend-Backend Integration

## 🎓 Schulprojekt Checkliste

- [x] Backend mit FastAPI
- [x] SQLite Datenbank
- [x] REST API Endpoints
- [x] CRUD-Operationen
- [x] Durchschnitte berechnen
- [x] HTML Frontend
- [x] CSS Styling & Responsive Design
- [x] JavaScript mit Fetch API
- [x] Fehlerbehandlung
- [x] Dokumentation

## 🚀 Zusätzliche Funktionen (Optional)

Falls du das Projekt erweitern möchtest:

1. **Export zu PDF** - Noten als PDF exportieren
2. **Dark Mode** - Dunkles Design-Theme
3. **Daten-Import** - CSV oder Excel importieren
4. **Grafiken** - Notenverlauf visualisieren
5. **Benutzer** - Mehrere Benutzer unterstützen
6. **Benachrichtigungen** - Push-Benachrichtigungen für schlechte Noten

## 📞 Support

Falls Fragen entstehen:
1. Überprüfe die Console (F12)
2. Schaue in die API-Doku: http://127.0.0.1:8000/docs
3. Überprüfe, dass beide (Backend und Frontend) laufen

## 📄 Lizenz

Dieses Projekt ist für Schulzwecke gedacht und kann frei verwendet werden.

---

**Happy Learning! 🚀📚**
