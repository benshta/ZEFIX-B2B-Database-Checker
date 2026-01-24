# Zefix UID Abfrage Tool (Proof of Concept)

Dies ist eine reine Demo-Anwendung (Proof of Concept). Das Tool wurde primär mit Unterstützung von KI erstellt, um zu zeigen, dass die automatisierte Validierung von B2B-Stammdaten über die offizielle Zefix-Schnittstelle lokal und sicher möglich ist.

## � Geschäftszweck - B2B Kundenstamm-Validierung

Dieses Tool unterstützt Unternehmen dabei, ihre B2B Kundenstammdaten regelmäßig zu überprüfen und deren Aktualität zu gewährleisten. Die automatisierte Abfrage der Zefix-Daten ermöglicht es:

- **Stammdatenqualität**: Überprüfung, ob eingetragene Firmendaten noch aktuell und korrekt sind.
- **Betrugsprävention**: Frühzeitige Erkennung von geschlossenen oder inaktiven Kundennummern, um potenzielle Betrugsfälle zu vermeiden.
- **Risikoverwaltung**: Automatisches Identifizieren von problematischen Geschäftspartnern durch Statuschanges.
- **Compliance**: Unterstützung bei der Einhaltung von Due-Diligence-Anforderungen im B2B-Geschäft.

## �🛡️ Warum dieses Tool? (Datenschutz-Fokus)

Der Hauptgrund für diese Entwicklung ist der Datenschutz. Viele Unternehmen möchten ihren Kundenstamm nicht auf externe Webseiten hochladen, um UIDs zu prüfen.

- **Lokal**: Die Anwendung läuft komplett auf Ihrem Rechner.
- **Direkt**: Nur Sie und der offizielle API-Endpunkt des Bundesamtes für Justiz (Zefix) sehen die Daten.
- **Keine Drittanbieter**: Es findet keine Zwischenspeicherung auf fremden Servern statt.

## 🚀 Features (Demo-Umfang)

- **Datei-Upload**: Akzeptiert CSV, XLSX und XLS Dateien.
- **Spaltenanalyse**: Erkennt automatisch, in welcher Spalte die UIDs stehen.
- **Zefix API-Integration**: Abfrage von Firmenstatus (Aktiv/Gelöscht) und Mutations-Codes.
- **Dashboard**: Einfache Visualisierung der Ergebnisse direkt im Browser.
- **Export**: Ergebnisse können als Excel für die interne Weiterverarbeitung gespeichert werden.

## 🔑 Authentifizierung & Zugang

Um das Tool zu nutzen, wird ein offizieller API-Zugang benötigt. Dieser kann beim Bundesamt für Justiz (BJ) beantragt werden:

- **Informationen**: Handelsregister - Dienstleistungen des EHRA
- **Kontakt für Zugang**: Senden Sie eine E-Mail an zefix@bj.admin.ch.

## 🧪 Testing

Im Repository befinden sich Testdaten, mit denen die Funktionalität (nach Konfiguration des API-Zugangs) direkt geprüft werden kann.

## 🔧 Installation & Setup

1. **Repository klonen:**
   ```bash
   git clone https://github.com/benshta/ZEFIX-B2B-Database-Checker
   cd "Zefix App"
   ```

2. **Abhängigkeiten installieren:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Konfiguration (.env):**
   Erstellen Sie eine Datei namens `.env` im Hauptverzeichnis (nutzen Sie `.env.example` als Vorlage). Tragen Sie dort ZEFIX_EMAIL und ZEFIX_PASSWORD ein.

4. **Starten:**
   Wechseln Sie in den Ordner backend und starten Sie die App mit `python app.py`.

## 🛑 Wichtige Hinweise

- **Kein Support**: Dies ist ein privates Projekt eines einzelnen Entwicklers.
- **Keine Lizenzierung**: Das Tool wird "wie besehen" (as-is) zur Verfügung gestellt.
- **KI-Unterstützt**: Der Code wurde unter starker Zuhilfenahme von KI generiert.
