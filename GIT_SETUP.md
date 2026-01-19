# Git und GitHub Setup - Schnellanleitung

## 📦 Git-Repository initialisieren (falls noch nicht geschehen)

### 1. **Git initialisieren**
```bash
cd "C:\Users\benst\Documents\coding_stuff\Zefix App"
git init
```

### 2. **Erste Dateien hinzufügen**
```bash
# Alle Dateien hinzufügen (außer denen in .gitignore)
git add .

# Status prüfen
git status
```

### 3. **Ersten Commit erstellen**
```bash
git commit -m "Initial commit: Zefix UID Abfrage Tool"
```

## 🔐 GitHub-Repository erstellen

### 1. **Neues Repository auf GitHub erstellen**
1. Gehen Sie zu [GitHub.com](https://github.com)
2. Klicken Sie auf **"New"** oder **"+"** → **"New repository"**
3. Repository-Name wählen (z.B. `zefix-app` oder `zefix-uid-abfrage`)
4. **WICHTIG:** Setzen Sie es auf **Private** (empfohlen) oder **Public**
5. **NICHT** "Initialize with README" ankreuzen (wir haben bereits eines)
6. Klicken Sie auf **"Create repository"**

### 2. **Lokales Repository mit GitHub verbinden**
```bash
# Fügen Sie GitHub als Remote hinzu (ersetzen Sie USERNAME und REPO-NAME)
git remote add origin https://github.com/USERNAME/REPO-NAME.git

# Oder mit SSH (falls Sie SSH-Keys eingerichtet haben)
git remote add origin git@github.com:USERNAME/REPO-NAME.git
```

### 3. **Code zu GitHub pushen**
```bash
# Zu GitHub pushen
git push -u origin main

# Falls Ihr Branch "master" heißt:
git branch -M main
git push -u origin main
```

## ✅ Vor dem Push - Sicherheitscheck

### 1. **Sicherheitsprüfung ausführen**
```bash
python check_security.py
```

Sollte erfolgreich sein:
```
✅ Keine sensiblen Dateien im Git-Status
✅ .gitignore enthält .env
✅ .env.example existiert
```

### 2. **Nochmal prüfen**
```bash
git status
```

**WICHTIG:** `.env` sollte **NICHT** aufgelistet sein!

## 🔄 Standard-Workflow für zukünftige Änderungen

```bash
# 1. Änderungen anzeigen
git status

# 2. Sicherheitscheck (optional)
python check_security.py

# 3. Dateien hinzufügen
git add .

# 4. Commit mit aussagekräftiger Nachricht
git commit -m "Beschreibung der Änderungen"

# 5. Zu GitHub pushen
git push
```

## 🚨 Falls .env versehentlich committed wurde

### Entfernen aus Git (aber lokal behalten)
```bash
# Entfernt .env aus Git, behält lokale Datei
git rm --cached .env

# Commit die Änderung
git commit -m "Remove .env from repository"

# Push
git push
```

## 📋 Komplette Checkliste vor dem ersten Push

- [ ] Git Repository initialisiert (`git init`)
- [ ] `.env` existiert lokal (mit echten Daten)
- [ ] `.env.example` existiert (ohne echte Daten)
- [ ] `.gitignore` enthält `.env`
- [ ] `check_security.py` erfolgreich ausgeführt
- [ ] `git status` zeigt keine `.env` Datei
- [ ] GitHub Repository erstellt
- [ ] Remote hinzugefügt
- [ ] Erster Commit erstellt
- [ ] Code zu GitHub gepusht

## 🔗 Nützliche Git-Befehle

```bash
# Aktuellen Status anzeigen
git status

# Änderungen anzeigen
git diff

# Commit-Historie anzeigen
git log

# Remote-Repository anzeigen
git remote -v

# Branch-Name ändern
git branch -M main

# Neues GitHub-Repository als Remote hinzufügen
git remote add origin https://github.com/USERNAME/REPO-NAME.git
```

