# Anleitung zum sicheren Publishen auf GitHub

> **Hinweis:** Falls Sie Git noch nicht initialisiert haben, siehe [GIT_SETUP.md](GIT_SETUP.md) für die komplette Einrichtung.

## 🔒 Sicherheitscheckliste vor dem Publishen

### 1. **Überprüfen Sie die .gitignore**
Stellen Sie sicher, dass folgende Dateien in `.gitignore` enthalten sind:
- ✅ `.env`
- ✅ `.env.local`
- ✅ `uploads/` (enthält möglicherweise sensible Daten)

### 2. **Prüfen Sie Git-Historie**
Falls Sie `.env` versehentlich committed haben:

```bash
# Prüfen ob .env in der Git-Historie ist
git log --all --full-history -- .env

# Falls ja: Entfernen Sie die Datei aus der Historie
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch .env" --prune-empty --tag-name-filter cat -- --all

# Oder einfacher mit git-filter-repo (installieren mit: pip install git-filter-repo)
git filter-repo --path .env --invert-paths
```

### 3. **Prüfen Sie den aktuellen Status**
```bash
# Zeigt alle Dateien die committed werden würden
git status

# Stellen Sie sicher, dass .env NICHT aufgelistet ist

# Oder verwenden Sie das Sicherheitsscript:
python check_security.py
```

### 4. **Sicherheitsüberprüfung**
```bash
# Suche nach Passwörtern/Secrets im Code
grep -r "ZEFIX_EMAIL\|ZEFIX_PASSWORD\|ZEFIX_AUTH" --include="*.py" --include="*.js" --include="*.html"

# Sollte NUR in .env.example und README vorkommen (als Beispiele)
```

### 5. **Vor dem Push**
```bash
# 1. Stellen Sie sicher, dass keine sensible Daten committed werden
git add .
git status  # Doppelt prüfen!

# 2. Commit nur wenn sicher
git commit -m "Ihre Commit-Nachricht"

# 3. Pushen
git push origin main
```

## 📝 Wichtige Dateien

### ✅ Sollten NICHT ins Repository:
- `.env` - Enthält echte Credentials
- `uploads/*` - Kann sensible Daten enthalten
- `*.pyc`, `__pycache__/` - Python Cache-Dateien

### ✅ Sollten im Repository sein:
- `.env.example` - Vorlage ohne echte Daten
- `.gitignore` - Verhindert versehentliche Commits
- `requirements.txt` - Dependencies
- `README.md` - Dokumentation
- Alle Quellcode-Dateien

## 🚨 Falls Sie bereits Sensible Daten committed haben

### Option 1: Git-Historie bereinigen (empfohlen für neue Repositories)
```bash
# Entfernen Sie .env aus der gesamten Git-Historie
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch .env" --prune-empty --tag-name-filter cat -- --all

# Force Push (ACHTUNG: Löscht Historie!)
git push origin --force --all
git push origin --force --tags
```

### Option 2: Nur lokale Änderungen
```bash
# Entfernen Sie .env aus dem Index, aber behalten Sie die lokale Datei
git rm --cached .env

# Commit die Änderung
git commit -m "Remove .env from repository"

# Push
git push origin main
```

## ✅ Nach dem Publishen

1. **Testen Sie das Clone des Repositories:**
```bash
git clone <ihr-repo-url>
cd <repo-name>
cp .env.example .env
# Tragen Sie Ihre Credentials in .env ein
```

2. **Überprüfen Sie auf GitHub:**
   - Gehen Sie zu Ihrem Repository auf GitHub
   - Stellen Sie sicher, dass `.env` NICHT sichtbar ist
   - Überprüfen Sie, dass `.env.example` vorhanden ist

## 📌 Best Practices

1. **Nie committen:**
   - Passwörter
   - API-Keys
   - Private Schlüssel
   - Benutzerdaten

2. **Immer verwenden:**
   - `.env.example` für Templates
   - `.gitignore` für Schutz
   - Umgebungsvariablen für Secrets

3. **Regelmäßig prüfen:**
   ```bash
   # Prüfen Sie nach versehentlich committeden Secrets
   git log -p | grep -i "password\|secret\|key\|token"
   ```

## 🔐 Alternative: GitHub Secrets für CI/CD

Falls Sie GitHub Actions verwenden:
1. Gehen Sie zu Repository → Settings → Secrets
2. Fügen Sie Secrets hinzu:
   - `ZEFIX_EMAIL`
   - `ZEFIX_PASSWORD`
3. Verwenden Sie sie in Workflows:
   ```yaml
   env:
     ZEFIX_EMAIL: ${{ secrets.ZEFIX_EMAIL }}
     ZEFIX_PASSWORD: ${{ secrets.ZEFIX_PASSWORD }}
   ```

