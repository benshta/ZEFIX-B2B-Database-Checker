#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Security check before git commits"""

import os
import subprocess
import sys

if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def check_git_status():
    """Check if .env or other sensitive files are in git status"""
    try:
        result = subprocess.run(['git', 'status', '--porcelain'], 
                              capture_output=True, text=True, check=True)
        files = result.stdout.strip().split('\n') if result.stdout.strip() else []
        
        sensitive_files = []
        for file in files:
            if file.startswith('D '):
                continue
            filename = file.split()[-1] if len(file.split()) > 1 else file
            if filename in ['.env', '.env.local'] or filename.endswith('/.env'):
                sensitive_files.append(filename)
            if 'uploads/' in filename and not filename.startswith('uploads/.gitkeep'):
                sensitive_files.append(filename)
        
        return sensitive_files
    except subprocess.CalledProcessError:
        return []
    except FileNotFoundError:
        print("⚠️  Git nicht gefunden. Überspringe Git-Checks.")
        return []

def check_env_in_code():
    """Check if passwords are hardcoded in code"""
    code_files = []
    
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in ['venv', 'env', '__pycache__', '.git', 'node_modules']]
        
        for file in files:
            if file.endswith(('.py', '.js', '.html')):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if 'ZEFIX_PASSWORD=' in content and 'ZEFIX_PASSWORD=your-' not in content:
                            if 'os.getenv' not in content:
                                code_files.append(filepath)
                except:
                    pass
    
    return code_files

def main():
    print("🔒 Sicherheitscheck vor Git-Commit\n")
    
    
    sensitive_files = check_git_status()
    if sensitive_files:
        print("❌ ERROR: Sensitive files were added!")
        print("   These files should NOT be committed:")
        for file in sensitive_files:
            print(f"   - {file}")
        print("\n   Please remove these files with:")
        print("   git rm --cached <file>")
        return 1
    
    print("✅ No sensitive files in git status")
    
    if os.path.exists('.gitignore'):
        with open('.gitignore', 'r') as f:
            gitignore = f.read()
            if '.env' not in gitignore:
                print("⚠️  WARNING: .env is not in .gitignore!")
                return 1
        print("✅ .gitignore contains .env")
    else:
        print("⚠️  WARNING: .gitignore does not exist!")
        return 1
    
    code_with_passwords = check_env_in_code()
    if code_with_passwords:
        print("⚠️  WARNING: Possibly hardcoded passwords found in:")
        for file in code_with_passwords:
            print(f"   - {file}")
        print("   Please check these files manually!")
    
    if os.path.exists('.env.example'):
        print("✅ .env.example exists")
    else:
        print("⚠️  WARNING: .env.example does not exist!")
        print("   Create a .env.example as a template for other users.")
    
    print("\n✅ Security check completed!")
    print("You can safely commit and push")
    sys.exit(main())

