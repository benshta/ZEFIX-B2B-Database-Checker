from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import requests
import os
from datetime import datetime, timedelta
import re
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import base64

# Lade Umgebungsvariablen
# Versuche .env im Projekt-Root zu finden (ein Verzeichnis höher vom backend/)
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    # Fallback: Versuche im aktuellen Verzeichnis
    load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
ZEFIX_API_BASE = 'https://www.zefix.admin.ch/ZefixPublicREST/api/v1/company/uid/'

# Lade Authentifizierung aus Umgebungsvariablen
ZEFIX_EMAIL = os.getenv('ZEFIX_EMAIL', '').strip()
ZEFIX_PASSWORD = os.getenv('ZEFIX_PASSWORD', '').strip()
ZEFIX_AUTH_BASE64 = os.getenv('ZEFIX_AUTH_BASE64', '').strip()

# Erstelle Basic Auth Header
if ZEFIX_AUTH_BASE64:
    # Falls Base64 direkt angegeben ist
    ZEFIX_AUTH = f'Basic {ZEFIX_AUTH_BASE64}'
elif ZEFIX_EMAIL and ZEFIX_PASSWORD:
    # Erstelle Base64 aus Email:Password
    credentials = f"{ZEFIX_EMAIL}:{ZEFIX_PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    ZEFIX_AUTH = f'Basic {encoded_credentials}'
else:
    # Warnung statt Fehler, damit App startet
    print("WARNUNG: ZEFIX_AUTH_BASE64 oder (ZEFIX_EMAIL und ZEFIX_PASSWORD) müssen in .env gesetzt sein")
    print(f"ZEFIX_EMAIL vorhanden: {bool(ZEFIX_EMAIL)}")
    print(f"ZEFIX_PASSWORD vorhanden: {bool(ZEFIX_PASSWORD)}")
    print(f"ZEFIX_AUTH_BASE64 vorhanden: {bool(ZEFIX_AUTH_BASE64)}")
    ZEFIX_AUTH = None

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def normalize_status(status):
    """Normalisiert Status - kann String oder Array sein"""
    if not status:
        return ''
    
    # Wenn Status ein Array/Liste ist, nehme den ersten Wert
    if isinstance(status, list):
        if len(status) > 0:
            status = status[0]
        else:
            return ''
    
    # Konvertiere zu String und normalisiere
    status_str = str(status).strip().upper()
    
    # Normalisiere verschiedene Varianten
    if status_str in ['BEING_CANCELLED', 'BEING CANCELLED', 'BEINGCANCELLED', 'BEING_CANCELED']:
        return 'BEING_CANCELLED'
    elif status_str in ['CANCELLED', 'CANCELED']:
        return 'CANCELLED'
    elif status_str == 'ACTIVE':
        return 'ACTIVE'
    else:
        # Fallback: gib den normalisierten String zurück
        return status_str

def clean_message(message):
    """Entfernt Formatierungstags wie <FT TYPE="F">, <FT TYPE="S">, <FT TYPE="A"> aus Meldungstexten"""
    if not message:
        return message
    
    # Entferne alle <FT TYPE="..."> und </FT> Tags, behalte aber den Inhalt
    # Beispiele: <FT TYPE="F">Text</FT> -> Text
    cleaned = re.sub(r'<FT\s+TYPE="[^"]*">(.*?)</FT>', r'\1', message, flags=re.IGNORECASE | re.DOTALL)
    
    # Entferne auch selbstschließende Tags falls vorhanden
    cleaned = re.sub(r'<FT\s+TYPE="[^"]*"\s*/>', '', cleaned, flags=re.IGNORECASE)
    
    # Entferne andere HTML-Entitäten die noch vorhanden sein könnten
    cleaned = cleaned.replace('&amp;', '&')
    cleaned = cleaned.replace('&apos;', "'")
    cleaned = cleaned.replace('&quot;', '"')
    cleaned = cleaned.replace('&lt;', '<')
    cleaned = cleaned.replace('&gt;', '>')
    
    # Entferne überflüssige Leerzeichen
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    return cleaned.strip()

def clean_uid(uid):
    """Reinigt und normalisiert UID (entfernt Bindestriche, Leerzeichen, etc.)"""
    if pd.isna(uid):
        return None
    
    uid_str = str(uid).strip().upper()
    
    # Entferne häufige Suffixe (MWST, MWS, VAT, etc.)
    uid_str = re.sub(r'\s*(MWST|MWS|VAT|UID|CHE)\s*$', '', uid_str, flags=re.IGNORECASE)
    
    # Entferne Bindestriche, Leerzeichen, Punkte
    cleaned = re.sub(r'[-\s.]', '', uid_str)
    
    # Entferne führende/trailing Whitespace falls noch vorhanden
    cleaned = cleaned.strip()
    
    # Wenn leer nach Bereinigung, zurückgeben
    if not cleaned:
        return None
    
    # Verschiedene UID-Formate handhaben
    # Format 1: CHE106008242 (korrekt)
    if cleaned.startswith('CHE') and len(cleaned) >= 9:
        # Entferne alles nach den 12 Zeichen (CHE + 9 Ziffern)
        match = re.match(r'^(CHE\d{9})', cleaned)
        if match:
            return match.group(1)
        # Prüfe ob nur CHE ohne Nummer
        if cleaned == 'CHE':
            return None
    
    # Format 2: 106008242 oder CHE-106.008.242
    # Suche nach 9-stelliger Nummer
    number_match = re.search(r'(\d{9})', cleaned)
    if number_match:
        return 'CHE' + number_match.group(1)
    
    # Format 3: Beginnt mit 106 (Schweizer UID beginnt oft mit 106)
    if cleaned.startswith('106') and len(cleaned) >= 9:
        match = re.match(r'^(106\d{6})', cleaned)
        if match:
            return 'CHE' + match.group(1)
    
    # Wenn alles andere fehlschlägt, versuche es trotzdem wenn es mit CHE beginnt
    if cleaned.startswith('CHE') and len(cleaned) >= 12:
        return cleaned[:12]  # Erste 12 Zeichen
    
    return None

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'Keine Datei hochgeladen'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Keine Datei ausgewählt'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        try:
            # Lese Datei
            if filename.endswith('.csv'):
                df = pd.read_csv(filepath, encoding='utf-8')
            else:
                df = pd.read_excel(filepath)
            
            # Konvertiere DataFrame zu Dict
            columns = df.columns.tolist()
            # Zeige nur erste 10 Zeilen für Vorschau
            preview = df.head(10).fillna('').to_dict('records')
            
            return jsonify({
                'filename': filename,
                'columns': columns,
                'preview': preview,
                'row_count': len(df)
            })
        except Exception as e:
            return jsonify({'error': f'Fehler beim Lesen der Datei: {str(e)}'}), 500
    
    return jsonify({'error': 'Ungültiger Dateityp'}), 400

@app.route('/api/analyze', methods=['POST'])
def analyze_columns():
    data = request.json
    filename = data.get('filename')
    column_name = data.get('column_name')
    
    if not filename or not column_name:
        return jsonify({'error': 'Filename und Spaltenname erforderlich'}), 400
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    
    try:
        # Lese Datei erneut
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath, encoding='utf-8')
        else:
            df = pd.read_excel(filepath)
        
        if column_name not in df.columns:
            return jsonify({'error': 'Spalte nicht gefunden'}), 400
        
        # Extrahiere UIDs aus der Spalte
        uids = df[column_name].apply(clean_uid).dropna().unique().tolist()
        
        return jsonify({
            'uid_count': len(uids),
            'uids': uids[:100]  # Limitiere auf 100 für die Anzeige
        })
    except Exception as e:
        return jsonify({'error': f'Fehler bei der Analyse: {str(e)}'}), 500

@app.route('/api/query', methods=['POST'])
def query_zefix():
    data = request.json
    filename = data.get('filename')
    column_name = data.get('column_name')
    days = data.get('days', 0)  # Tage für Änderungen
    
    if not filename or not column_name:
        return jsonify({'error': 'Filename und Spaltenname erforderlich'}), 400
    
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    
    try:
        # Lese Datei
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath, encoding='utf-8')
        else:
            df = pd.read_excel(filepath)
        
        if column_name not in df.columns:
            return jsonify({'error': 'Spalte nicht gefunden'}), 400
        
        # Extrahiere UIDs
        df['cleaned_uid'] = df[column_name].apply(clean_uid)
        uids = df['cleaned_uid'].dropna().unique().tolist()
        
        results = []
        errors = []
        cutoff_date = None
        
        if days > 0:
            cutoff_date = datetime.now() - timedelta(days=days)
        
        # Prüfe Authentifizierung
        if not ZEFIX_AUTH:
            return jsonify({'error': 'Authentifizierung nicht konfiguriert. Bitte .env Datei überprüfen.'}), 500
        
        for uid in uids:
            try:
                url = f"{ZEFIX_API_BASE}{uid}"
                headers = {
                    'Authorization': ZEFIX_AUTH,
                    'Accept': 'application/json',
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    company_data = response.json()
                    if isinstance(company_data, list) and len(company_data) > 0:
                        company = company_data[0]
                        
                        # Extrahiere relevante Informationen
                        raw_status = company.get('status', '')
                        normalized_status = normalize_status(raw_status)
                        
                        result = {
                            'uid': uid,
                            'name': company.get('name', ''),
                            'status': normalized_status,
                            'legalForm': company.get('legalForm', {}).get('shortName', {}).get('de', ''),
                            'address': company.get('address', {}),
                            'changes': []
                        }
                        
                        # Filtere Änderungen nach Tagen
                        if 'sogcPub' in company:
                            for change in company['sogcPub']:
                                change_date_str = change.get('sogcDate')
                                if change_date_str:
                                    try:
                                        change_date = datetime.strptime(change_date_str, '%Y-%m-%d')
                                        # Wenn days > 0, nur Änderungen im Zeitraum anzeigen
                                        # Wenn days == 0, alle Änderungen anzeigen
                                        if days == 0 or (days > 0 and change_date >= cutoff_date):
                                            mutation_types = change.get('mutationTypes', [])
                                            mutation_codes = [mt.get('key', '') for mt in mutation_types]
                                            raw_message = change.get('message', '')
                                            cleaned_message = clean_message(raw_message)
                                            result['changes'].append({
                                                'date': change_date_str,
                                                'codes': mutation_codes,
                                                'message': cleaned_message
                                            })
                                    except:
                                        pass
                        
                        results.append(result)
                    else:
                        errors.append({'uid': uid, 'error': 'Keine Daten gefunden'})
                elif response.status_code == 401:
                    # Authentifizierungsfehler - zeige mehr Details
                    error_msg = f'HTTP 401 - Authentifizierungsfehler'
                    try:
                        error_detail = response.text[:200]
                        if 'unauthorized' in error_detail.lower() or 'authenticate' in error_detail.lower():
                            error_msg += ': Überprüfen Sie Ihre Zugangsdaten in der .env Datei'
                    except:
                        pass
                    errors.append({'uid': uid, 'error': error_msg})
                else:
                    errors.append({'uid': uid, 'error': f'HTTP {response.status_code}'})
                    
            except Exception as e:
                errors.append({'uid': uid, 'error': str(e)})
        
        # Füge Status zur ursprünglichen Datei hinzu
        status_map = {r['uid']: r['status'] for r in results}
        df['status'] = df['cleaned_uid'].map(status_map)
        
        # Status ist bereits normalisiert beim Extrahieren
        
        # Berechne Statistiken
        active_count = sum(1 for r in results if r['status'] == 'ACTIVE')
        being_cancelled_count = sum(1 for r in results if r['status'] == 'BEING_CANCELLED')
        cancelled_count = sum(1 for r in results if r['status'] == 'CANCELLED')
        total_with_status = active_count + being_cancelled_count + cancelled_count
        
        # Speichere Ergebnis
        output_filename = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        output_path = os.path.join(UPLOAD_FOLDER, output_filename)
        df.to_excel(output_path, index=False)
        
        # Bereite Dashboard-Daten vor
        stats = {
            'total': len(results),
            'active': active_count,
            'being_cancelled': being_cancelled_count,
            'cancelled': cancelled_count,
            'active_percentage': round((active_count / total_with_status * 100) if total_with_status > 0 else 0, 1),
            'being_cancelled_percentage': round((being_cancelled_count / total_with_status * 100) if total_with_status > 0 else 0, 1),
            'cancelled_percentage': round((cancelled_count / total_with_status * 100) if total_with_status > 0 else 0, 1),
            'with_changes': sum(1 for r in results if len(r.get('changes', [])) > 0),
            'total_changes': sum(len(r.get('changes', [])) for r in results)
        }
        
        return jsonify({
            'results': results,
            'errors': errors,
            'output_file': output_filename,
            'success_count': len(results),
            'error_count': len(errors),
            'statistics': stats
        })
        
    except Exception as e:
        return jsonify({'error': f'Fehler bei der Abfrage: {str(e)}'}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)

@app.route('/api/test-auth', methods=['GET'])
def test_auth():
    """Testet die Authentifizierung mit der Zefix API"""
    if not ZEFIX_AUTH:
        return jsonify({
            'success': False,
            'error': 'Authentifizierung nicht konfiguriert',
            'hint': 'Bitte überprüfen Sie die .env Datei'
        }), 500
    
    # Teste mit einer bekannten UID
    test_uid = 'CHE106008242'
    url = f"{ZEFIX_API_BASE}{test_uid}"
    
    # Teste verschiedene Header-Kombinationen
    headers_variations = [
        {
            'Authorization': ZEFIX_AUTH,
            'Accept': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        },
        {
            'Authorization': ZEFIX_AUTH,
            'Accept': 'application/json',
            'Cookie': 'cookiesession1=678B287434229284808C87AE91D26581',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    ]
    
    results = []
    for i, headers in enumerate(headers_variations):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                return jsonify({
                    'success': True,
                    'message': 'Authentifizierung erfolgreich',
                    'test_uid': test_uid,
                    'headers_variant': i + 1,
                    'company_name': response.json()[0].get('name', '') if response.json() else ''
                })
            
            results.append({
                'variant': i + 1,
                'status_code': response.status_code,
                'headers_used': {k: v for k, v in headers.items() if k != 'Authorization'}
            })
            
        except Exception as e:
            results.append({
                'variant': i + 1,
                'error': str(e)
            })
    
    # Wenn beide fehlschlagen
    if results:
        return jsonify({
            'success': False,
            'error': 'Authentifizierung fehlgeschlagen',
            'test_results': results,
            'hint': 'Überprüfen Sie Ihre ZEFIX_EMAIL und ZEFIX_PASSWORD in der .env Datei',
            'auth_configured': True,
            'email_set': bool(ZEFIX_EMAIL),
            'password_set': bool(ZEFIX_PASSWORD),
            'auth_header_preview': ZEFIX_AUTH[:20] + '...' if ZEFIX_AUTH else None
        }), 401

@app.route('/api/report', methods=['POST'])
def generate_report():
    """Generiert einen detaillierten Bericht mit allen Änderungen pro Firma"""
    data = request.json
    results = data.get('results', [])
    
    if not results:
        return jsonify({'error': 'Keine Ergebnisse vorhanden'}), 400
    
    # Erstelle Excel-Bericht mit allen Details
    report_data = []
    for result in results:
        if result.get('changes'):
            for change in result['changes']:
                report_data.append({
                    'Firma': result.get('name', ''),
                    'UID': result.get('uid', ''),
                    'Status': result.get('status', ''),
                    'Rechtsform': result.get('legalForm', ''),
                    'Änderungsdatum': change.get('date', ''),
                    'Mutation Codes': ', '.join(change.get('codes', [])),
                    'Nachricht': clean_message(change.get('message', ''))[:500]  # Limitiere Länge und bereinige
                })
        else:
            # Firmen ohne Änderungen auch auflisten
            report_data.append({
                'Firma': result.get('name', ''),
                'UID': result.get('uid', ''),
                'Status': result.get('status', ''),
                'Rechtsform': result.get('legalForm', ''),
                'Änderungsdatum': '',
                'Mutation Codes': '',
                'Nachricht': 'Keine Änderungen im ausgewählten Zeitraum'
            })
    
    df_report = pd.DataFrame(report_data)
    
    # Speichere Bericht
    report_filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    report_path = os.path.join(UPLOAD_FOLDER, report_filename)
    df_report.to_excel(report_path, index=False)
    
    return jsonify({
        'report_file': report_filename,
        'row_count': len(report_data)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)

