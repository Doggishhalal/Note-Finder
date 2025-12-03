// ============================================================================
// Globale Variablen
// ============================================================================

const API_BASE_URL = "http://127.0.0.1:8000";
let currentSubjectId = null;

// ============================================================================
// Utility Functions
// ============================================================================

/**
 * Zeigt eine Fehlermeldung an
 */
function showError(message) {
    const errorDiv = document.getElementById("errorMessage");
    errorDiv.textContent = message;
    errorDiv.style.display = "block";
    setTimeout(() => {
        errorDiv.style.display = "none";
    }, 4000);
}

/**
 * Macht einen API-Request
 */
async function apiRequest(endpoint, method = "GET", body = null) {
    try {
        const options = {
            method,
            headers: {
                "Content-Type": "application/json",
            },
        };

        if (body) {
            options.body = JSON.stringify(body);
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || `HTTP Error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        showError(error.message);
        throw error;
    }
}

/**
 * Formatiert ein Datum im Format DD.MM.YYYY
 */
function formatDate(dateString) {
    if (!dateString) return "-";
    const date = new Date(dateString + "T00:00:00");
    const day = String(date.getDate()).padStart(2, "0");
    const month = String(date.getMonth() + 1).padStart(2, "0");
    const year = date.getFullYear();
    return `${day}.${month}.${year}`;
}

// ============================================================================
// Subjects Functions
// ============================================================================

/**
 * Lädt alle Fächer und zeigt sie an
 */
async function loadSubjects() {
    try {
        const subjects = await apiRequest("/subjects");
        const subjectsList = document.getElementById("subjectsList");

        if (subjects.length === 0) {
            subjectsList.innerHTML =
                '<p class="empty-message">Keine Fächer vorhanden. Füge ein Fach hinzu!</p>';
            return;
        }

        subjectsList.innerHTML = subjects
            .map(
                (subject) => `
            <div class="subject-item" data-subject-id="${subject.id}">
                <div class="subject-content" onclick="showGrades(${subject.id}, '${subject.name}')">
                    <div class="subject-name">${subject.name}</div>
                    <div class="subject-count">Klicke zum Anzeigen der Noten</div>
                </div>
                <div class="subject-actions">
                    <button onclick="deleteSubject(${subject.id})" class="btn btn-danger">🗑️ Löschen</button>
                </div>
            </div>
        `
            )
            .join("");
    } catch (error) {
        console.error("Fehler beim Laden der Fächer:", error);
    }
}

/**
 * Fügt ein neues Fach hinzu
 */
async function addSubject() {
    const input = document.getElementById("subjectInput");
    const name = input.value.trim();

    if (!name) {
        showError("Bitte einen Fächernamen eingeben");
        return;
    }

    try {
        await apiRequest("/subjects", "POST", { name });
        input.value = "";
        loadSubjects();
    } catch (error) {
        console.error("Fehler beim Erstellen des Fachs:", error);
    }
}

/**
 * Löscht ein Fach
 */
async function deleteSubject(subjectId) {
    if (!confirm("Möchtest du dieses Fach wirklich löschen? Alle Noten werden ebenfalls gelöscht.")) {
        return;
    }

    try {
        await apiRequest(`/subjects/${subjectId}`, "DELETE");
        if (currentSubjectId === subjectId) {
            closeGradesList();
        }
        loadSubjects();
    } catch (error) {
        console.error("Fehler beim Löschen des Fachs:", error);
    }
}

// ============================================================================
// Grades Functions
// ============================================================================

/**
 * Zeigt die Noten eines Fachs an
 */
async function showGrades(subjectId, subjectName) {
    currentSubjectId = subjectId;
    document.getElementById("gradesSection").style.display = "block";
    document.getElementById("gradesSectionTitle").textContent = `Noten für ${subjectName}`;

    // Lade Noten
    await loadGrades(subjectId);

    // Lade Durchschnitt
    await loadSubjectAverage(subjectId);

    // Scrolle zur Grades Section
    document.getElementById("gradesSection").scrollIntoView({ behavior: "smooth" });
}

/**
 * Lädt alle Noten eines Fachs
 */
async function loadGrades(subjectId) {
    try {
        const grades = await apiRequest(`/subjects/${subjectId}/grades`);
        const gradesList = document.getElementById("gradesList");

        if (grades.length === 0) {
            gradesList.innerHTML =
                '<tr class="empty-row"><td colspan="4" class="empty-message">Keine Noten vorhanden</td></tr>';
            return;
        }

        gradesList.innerHTML = grades
            .map(
                (grade) => `
            <tr>
                <td><strong>${grade.value}</strong></td>
                <td>${getGradeTypeDisplay(grade.type)}</td>
                <td>${formatDate(grade.date)}</td>
                <td>
                    <button onclick="deleteGrade(${grade.id})" class="btn btn-danger">🗑️</button>
                </td>
            </tr>
        `
            )
            .join("");

        // Update grade count
        document.getElementById("gradeCount").textContent = grades.length;
    } catch (error) {
        console.error("Fehler beim Laden der Noten:", error);
    }
}

/**
 * Gibt die Notentyp-Anzeige mit Gewichtung aus
 */
function getGradeTypeDisplay(type) {
    const weights = {
        "Schularbeit": "📝 Schularbeit (3x)",
        "Projekt": "🎯 Projekt (2x)",
        "Test": "✏️ Test (1x)",
        null: "-",
        "": "-"
    };
    return weights[type] || type;
}

/**
 * Fügt eine neue Note hinzu
 */
async function addGrade() {
    if (!currentSubjectId) {
        showError("Bitte wähle ein Fach aus");
        return;
    }

    const valueInput = document.getElementById("gradeValue");
    const typeInput = document.getElementById("gradeType");
    const dateInput = document.getElementById("gradeDate");

    const value = parseFloat(valueInput.value);
    const type = typeInput.value.trim() || null;
    const date = dateInput.value || null;

    if (isNaN(value) || value < 1 || value > 6) {
        showError("Bitte einen gültigen Notenwert eingeben (1-6)");
        return;
    }

    try {
        await apiRequest(`/subjects/${currentSubjectId}/grades`, "POST", {
            value,
            type,
            date,
        });

        valueInput.value = "";
        typeInput.value = "";
        dateInput.value = "";

        await loadGrades(currentSubjectId);
        await loadSubjectAverage(currentSubjectId);
        await loadGlobalAverage();
    } catch (error) {
        console.error("Fehler beim Erstellen der Note:", error);
    }
}

/**
 * Löscht eine Note
 */
async function deleteGrade(gradeId) {
    if (!confirm("Möchtest du diese Note wirklich löschen?")) {
        return;
    }

    try {
        await apiRequest(`/grades/${gradeId}`, "DELETE");
        await loadGrades(currentSubjectId);
        await loadSubjectAverage(currentSubjectId);
        await loadGlobalAverage();
    } catch (error) {
        console.error("Fehler beim Löschen der Note:", error);
    }
}

/**
 * Schließt die Grades-Sektion
 */
function closeGradesList() {
    document.getElementById("gradesSection").style.display = "none";
    currentSubjectId = null;
}

// ============================================================================
// Average Functions
// ============================================================================

/**
 * Lädt den Durchschnitt eines Fachs
 */
async function loadSubjectAverage(subjectId) {
    try {
        const data = await apiRequest(`/subjects/${subjectId}/average`);
        document.getElementById("subjectAverage").textContent =
            data.count > 0 ? data.average.toFixed(2) : "-";
    } catch (error) {
        console.error("Fehler beim Laden des Fachdurchschnitts:", error);
    }
}

/**
 * Lädt den Gesamtdurchschnitt
 */
async function loadGlobalAverage() {
    try {
        const data = await apiRequest("/average");
        document.getElementById("globalAverage").textContent =
            data.count > 0 ? data.average.toFixed(2) : "-";
        document.getElementById("globalCount").textContent = data.count;
    } catch (error) {
        console.error("Fehler beim Laden des Gesamtdurchschnitts:", error);
    }
}

// ============================================================================
// Event Listeners
// ============================================================================

/**
 * Enter-Taste in Subject-Input
 */
document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("subjectInput").addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            addSubject();
        }
    });

    document.getElementById("gradeValue").addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            addGrade();
        }
    });

    // Lade Initial-Daten
    loadSubjects();
    loadGlobalAverage();
});
