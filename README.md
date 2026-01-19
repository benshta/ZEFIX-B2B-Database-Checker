# Zefix UID Abfrage Tool

Eine moderne Webanwendung zur Abfrage von Firmendaten über die Zefix API basierend auf Mehrwertsteuernummern (UIDs) aus Excel- oder CSV-Dateien. Ideal für die Verwaltung und Analyse Ihres Kundenstamms.

## 🚀 Features

- 📤 **Flexibler Datei-Upload**: Unterstützt CSV, XLSX und XLS Dateien
- 🔍 **Intelligente Spaltenanalyse**: Automatische Erkennung und Auswahl der UID-Spalte
- 🔄 **Zefix API-Integration**: Vollständige Abfrage von Firmendaten über die Zefix REST API
- 📊 **Dashboard & Statistiken**: Übersichtliche Darstellung mit Active/Cancelled Verteilung
- 📅 **Änderungsfilter**: Optional Filterung von Änderungen der letzten X Tage
- 🏷️ **Mutation Codes**: Anzeige aller Änderungscodes (z.B. aenderungorgane, fusion)
- 💾 **Export-Funktionen**: 
  - Download der Ergebnisse als Excel-Datei (inkl. Status-Spalte)
  - Detaillierter Änderungs-Bericht pro Firma
- 🎨 **Modernes UI**: Professionelles, responsives Design

## 📋 Voraussetzungen

- Python 3.8 oder höher
- Internetverbindung für Zefix API-Zugriff
- Zefix API-Zugangsdaten (Email und Passwort)

## 🔧 Installation

### Option 1: Von GitHub klonen (falls bereits publiziert)
```bash
git clone <repository-url>
cd "Zefix App"
```

### Option 2: Lokales Setup (falls Repository noch nicht auf GitHub)
Siehe [GIT_SETUP.md](GIT_SETUP.md) für Anleitung zum Git- und GitHub-Setup.

2. **Python-Abhängigkeiten installieren:**
```bash
pip install -r requirements.txt
```

3. **Umgebungsvariablen konfigurieren:**
```bash
# Kopieren Sie die Beispiel-Konfigurationsdatei
cp .env.example .env

# Bearbeiten Sie .env und tragen Sie Ihre Zefix-Zugangsdaten ein
# Windows: notepad .env
# Linux/Mac: nano .env
```

## ⚙️ Konfiguration

Erstellen Sie eine `.env` Datei im Projektverzeichnis mit Ihren Zefix-Zugangsdaten:

**Option 1: Email und Passwort (empfohlen)**
```env
ZEFIX_EMAIL=ihre-email@beispiel.com
ZEFIX_PASSWORD=ihr-passwort
```

**Option 2: Base64-kodierte Basic Auth**
```env
ZEFIX_AUTH_BASE64=cnBhLkNIQGFsc28uY29tOjhYNWFLUFZm
```

⚠️ **Wichtig**: Die `.env` Datei enthält sensible Daten und wird automatisch von Git ignoriert.

**Sicherheitscheck vor dem Commit:**
```bash
python check_security.py
```

Dieses Script prüft, ob versehentlich sensible Dateien committed werden würden.

## 🚀 Verwendung

1. **Backend starten:**
```bash
cd backend
python app.py
```

Das Backend läuft auf `http://localhost:5000`

2. **Browser öffnen:**
Öffnen Sie `http://localhost:5000` in Ihrem Browser

3. **Workflow:**
   - **Schritt 1**: Laden Sie eine Excel- oder CSV-Datei hoch
   - **Schritt 2**: Wählen Sie die Spalte mit den Mehrwertsteuernummern (UIDs) aus
   - **Schritt 3**: Konfigurieren Sie optional die Anzahl Tage für Änderungsfilter (0 = alle Änderungen)
   - **Abfrage starten**: Alle UIDs werden automatisch abgefragt
   - **Dashboard**: Übersicht über Ihren Kundenstamm mit Statistiken
   - **Download**: 
     - Ergebnis-Datei: Excel-Datei mit allen Daten + Status-Spalte
     - Änderungs-Bericht: Detaillierte Liste aller Änderungen pro Firma

## 📁 Projektstruktur

```
Zefix App/
├── backend/
│   └── app.py              # Flask Backend Server
├── frontend/
│   ├── index.html          # Hauptseite
│   ├── styles.css          # Styling
│   └── app.js              # Frontend-Logik
├── uploads/                # Hochgeladene Dateien und Ergebnisse (wird automatisch erstellt)
├── .env                    # Umgebungsvariablen (nicht im Git)
├── .env.example            # Beispiel-Konfigurationsdatei
├── requirements.txt        # Python-Abhängigkeiten
├── .gitignore             # Git Ignore Datei
└── README.md              # Diese Datei
```

## 🔌 API Endpunkte

### Backend API

- `POST /api/upload` - Datei hochladen und analysieren
- `POST /api/analyze` - Spalten analysieren (optional)
- `POST /api/query` - Zefix API abfragen
  - Body: `{filename: string, column_name: string, days: number}`
- `POST /api/report` - Detaillierten Änderungs-Bericht generieren
  - Body: `{results: array}`
- `GET /api/download/<filename>` - Ergebnis-Datei herunterladen

### Zefix API

Die Anwendung nutzt die offizielle Zefix REST API:
- Endpoint: `https://www.zefix.admin.ch/ZefixPublicREST/api/v1/company/uid/{uid}`
- Authentifizierung: Basic Auth

## 🎯 Funktionalitäten im Detail

### UID-Formatierung

Die Anwendung unterstützt verschiedene UID-Formate automatisch:
- `CHE106008242` (Standard)
- `CHE-106.008.242` (mit Formatierung)
- `106008242` (ohne CHE-Präfix)
- `CHE105825317MWST` (mit Suffixen wie MWST, VAT, etc.)

### Dashboard-Statistiken

Nach der Abfrage erhalten Sie:
- **Gesamtanzahl** erfolgreich abgefragter Firmen
- **Aktiv/Gelöscht** Verteilung mit Prozentsätzen
- **Firmen mit Änderungen** im gewählten Zeitraum
- **Fehlerstatistik** für nicht gefundene UIDs

### Änderungsfilter

Mit dem Tage-Filter können Sie:
- Änderungen der letzten X Tage anzeigen (z.B. letzte 30 Tage)
- Alle Änderungen anzeigen (Tage = 0)
- Mutation Codes filtern (z.B. nur Organänderungen)

## 🔒 Sicherheit

- ✅ Authentifizierungsdaten werden in `.env` gespeichert (nicht im Git)
- ✅ `.env` ist automatisch in `.gitignore` eingetragen
- ✅ Upload-Dateien werden in einem separaten Ordner gespeichert
- ✅ CORS ist für lokale Entwicklung konfiguriert

### 📤 Sicheres Publishen auf GitHub

**WICHTIG:** Stellen Sie sicher, dass keine sensiblen Daten ins Repository gelangen:

1. ✅ Überprüfen Sie, dass `.env` in `.gitignore` ist
2. ✅ Prüfen Sie `git status` vor dem Commit
3. ✅ Stellen Sie sicher, dass `.env` nicht in der Git-Historie ist
4. ✅ Verwenden Sie nur `.env.example` im Repository

📋 **Detaillierte Anleitung:** Siehe [PUBLISHING.md](PUBLISHING.md) für eine vollständige Checkliste

## 🐛 Fehlerbehebung

### "Keine Daten gefunden" Fehler
- Überprüfen Sie, ob die UID korrekt formatiert ist
- Prüfen Sie Ihre Zefix-Zugangsdaten in der `.env` Datei
- Stellen Sie sicher, dass die Firma im Zefix-Register existiert

### Authentifizierungsfehler
- Überprüfen Sie die `.env` Datei
- Stellen Sie sicher, dass entweder `ZEFIX_EMAIL` + `ZEFIX_PASSWORD` ODER `ZEFIX_AUTH_BASE64` gesetzt sind

## 📝 Lizenz

MIT License - Siehe LICENSE Datei für Details

## 🤝 Beitragen

Beiträge sind willkommen! Bitte erstellen Sie einen Pull Request.

## 📞 Support

Bei Fragen oder Problemen öffnen Sie bitte ein Issue im Repository.
