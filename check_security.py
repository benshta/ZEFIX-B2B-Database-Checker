#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sicherheitscheck vor Git-Commit
Überprüft ob sensible Dateien versehentlich committed werden würden
"""

import os
import subprocess
import sys

# Windows-Encoding Fix
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def check_git_status():
    """Prüft ob .env oder andere sensible Dateien in Git-Status sind"""
    try:
        result = subprocess.run(['git', 'status', '--porcelain'], 
                              capture_output=True, text=True, check=True)
        files = result.stdout.strip().split('\n') if result.stdout.strip() else []
        
        sensitive_files = []
        for file in files:
            # Ignoriere gelöschte Dateien
            if file.startswith('D '):
                continue
            # Extrahiere Dateinamen
            filename = file.split()[-1] if len(file.split()) > 1 else file
            # Prüfe auf sensible Dateien
            if filename in ['.env', '.env.local'] or filename.endswith('/.env'):
                sensitive_files.append(filename)
            # Prüfe auf Uploads-Verzeichnis
            if 'uploads/' in filename and not filename.startswith('uploads/.gitkeep'):
                sensitive_files.append(filename)
        
        return sensitive_files
    except subprocess.CalledProcessError:
        return []
    except FileNotFoundError:
        print("⚠️  Git nicht gefunden. Überspringe Git-Checks.")
        return []

def check_env_in_code():
    """Prüft ob Passwörter hardcoded im Code sind"""
    code_files = []
    
    # Suche nach Python-Dateien
    for root, dirs, files in os.walk('.'):
        # Ignoriere venv, __pycache__, etc.
        dirs[:] = [d for d in dirs if d not in ['venv', 'env', '__pycache__', '.git', 'node_modules']]
        
        for file in files:
            if file.endswith(('.py', '.js', '.html')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # Prüfe auf hardcoded Passwörter (einfache Heuristik)
                        if 'ZEFIX_PASSWORD=' in content and 'ZEFIX_PASSWORD=your-' not in content:
                            if 'os.getenv' not in content:  # OK wenn aus env gelesen
                                code_files.append(filepath)
                except:
                    pass
    
    return code_files

def main():
    print("🔒 Sicherheitscheck vor Git-Commit\n")
    
    # 1. Prüfe Git-Status
    sensitive_files = check_git_status()
    if sensitive_files:
        print("❌ FEHLER: Sensible Dateien wurden hinzugefügt!")
        print("   Folgende Dateien sollten NICHT committed werden:")
        for file in sensitive_files:
            print(f"   - {file}")
        print("\n   Bitte entfernen Sie diese Dateien mit:")
        print("   git rm --cached <datei>")
        return 1
    
    print("✅ Keine sensiblen Dateien im Git-Status")
    
    # 2. Prüfe .gitignore
    if os.path.exists('.gitignore'):
        with open('.gitignore', 'r') as f:
            gitignore = f.read()
            if '.env' not in gitignore:
                print("⚠️  WARNUNG: .env ist nicht in .gitignore!")
                return 1
        print("✅ .gitignore enthält .env")
    else:
        print("⚠️  WARNUNG: .gitignore existiert nicht!")
        return 1
    
    # 3. Prüfe auf hardcoded Passwörter
    code_with_passwords = check_env_in_code()
    if code_with_passwords:
        print("⚠️  WARNUNG: Möglicherweise hardcoded Passwörter gefunden in:")
        for file in code_with_passwords:
            print(f"   - {file}")
        print("   Bitte überprüfen Sie diese Dateien manuell!")
    
    # 4. Prüfe ob .env.example existiert
    if os.path.exists('.env.example'):
        print("✅ .env.example existiert")
    else:
        print("⚠️  WARNUNG: .env.example existiert nicht!")
        print("   Erstellen Sie eine .env.example als Vorlage für andere Benutzer.")
    
    print("\n✅ Sicherheitscheck abgeschlossen!")
    print("   Sie können sicher committen und pushen.")
    return 0

if __name__ == '__main__':
    sys.exit(main())

