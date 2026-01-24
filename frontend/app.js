const API_BASE = 'http://localhost:5000/api';

let currentFile = null;
let currentColumn = null;
let currentResults = null;

document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('fileInput');
    const resetButton = document.getElementById('resetButton');
    const queryButton = document.getElementById('queryButton');
    
    if (fileInput) fileInput.addEventListener('change', handleFileSelect);
    if (resetButton) resetButton.addEventListener('click', resetApplication);
    if (queryButton) queryButton.addEventListener('click', handleQuery);
});

async function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    
    fileInfo.innerHTML = '<div class="loading"></div> Datei wird verarbeitet...';
    fileInfo.style.display = 'block';

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_BASE}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            currentFile = data.filename;
            displayFileInfo(data);
            showStep2(data);
        } else {
            fileInfo.innerHTML = `<strong>Fehler:</strong> ${data.error || 'Unbekannter Fehler'}`;
            fileInfo.style.color = 'red';
            fileInput.value = '';
        }
    } catch (error) {
        fileInfo.innerHTML = `<strong>Verbindungsfehler:</strong> ${error.message}<br><small>Server läuft nicht oder ist nicht erreichbar.</small>`;
        fileInfo.style.color = 'red';
        fileInput.value = '';
    }
}

function displayFileInfo(data) {
    const fileInfo = document.getElementById('fileInfo');
    fileInfo.innerHTML = `
        <strong>Datei erfolgreich hochgeladen!</strong><br>
        Dateiname: ${data.filename}<br>
        Spalten: ${data.columns.join(', ')}<br>
        ${data.preview_data ? `Zeilen im Preview: ${data.preview_data.length}` : ''}
    `;
    fileInfo.style.color = 'green';
}

function showStep2(data) {
    document.getElementById('step2').style.display = 'block';
    
    const columnSelection = document.getElementById('columnSelection');
    columnSelection.innerHTML = '<h3>Schritt 2: UID-Spalte auswählen</h3>';
    
    data.columns.forEach(column => {
        const label = document.createElement('label');
        const radio = document.createElement('input');
        radio.type = 'radio';
        radio.name = 'columnRadio';
        radio.value = column;
        radio.addEventListener('change', () => {
            currentColumn = column;
            showStep3();
        });
        label.appendChild(radio);
        label.appendChild(document.createTextNode(column));
        columnSelection.appendChild(label);
        columnSelection.appendChild(document.createElement('br'));
    });
    
    if (data.preview_data) {
        columnSelection.appendChild(document.createElement('hr'));
        columnSelection.innerHTML += '<h4>Preview:</h4>';
        
        const table = document.createElement('table');
        table.className = 'preview-table';
        
        const headerRow = document.createElement('tr');
        data.columns.forEach(col => {
            const th = document.createElement('th');
            th.textContent = col;
            headerRow.appendChild(th);
        });
        table.appendChild(headerRow);
        
        data.preview_data.slice(0, 5).forEach(row => {
            const tr = document.createElement('tr');
            data.columns.forEach(col => {
                const td = document.createElement('td');
                td.textContent = row[col] || '';
                tr.appendChild(td);
            });
            table.appendChild(tr);
        });
        
        columnSelection.appendChild(table);
    }
    
    document.getElementById('step2').scrollIntoView({ behavior: 'smooth' });
}

function showStep3() {
    document.getElementById('step3').style.display = 'block';
    document.getElementById('step3').scrollIntoView({ behavior: 'smooth' });
}

async function handleQuery() {
    if (!currentFile || !currentColumn) {
        alert('Bitte wählen Sie zuerst eine Datei und eine Spalte aus.');
        return;
    }

    const dayFilter = document.getElementById('dayFilter');
    const days = dayFilter ? parseInt(dayFilter.value) : 0;

    const queryButton = document.getElementById('queryButton');
    queryButton.disabled = true;
    queryButton.textContent = 'Wird abgefragt...';

    try {
        const response = await fetch(`${API_BASE}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                filename: currentFile,
                column_name: currentColumn,
                days: days
            })
        });

        const data = await response.json();

        if (response.ok) {
            currentResults = data;
            showResults(data);
        } else {
            alert('Fehler: ' + (data.error || 'Unbekannter Fehler'));
        }
    } catch (error) {
        alert('Verbindungsfehler: ' + error.message);
    } finally {
        queryButton.disabled = false;
        queryButton.textContent = 'Abfrage starten';
    }
}

function showResults(data) {
    document.getElementById('step4').style.display = 'block';
    
    const dashboard = document.getElementById('dashboard');
    const stats = data.statistics || {};
    
    dashboard.innerHTML = `
        <div class="dashboard-grid">
            <div class="dashboard-card primary">
                <h3>Gesamt</h3>
                <div class="value">${stats.total || 0}</div>
            </div>
            <div class="dashboard-card success">
                <h3>Aktiv</h3>
                <div class="value">${stats.active || 0}</div>
            </div>
            <div class="dashboard-card warning">
                <h3>Wird gelöscht</h3>
                <div class="value">${stats.being_cancelled || 0}</div>
            </div>
            <div class="dashboard-card danger">
                <h3>Gelöscht</h3>
                <div class="value">${stats.cancelled || 0}</div>
            </div>
        </div>
    `;
    
    const resultsTable = document.getElementById('resultsTable');
    if (data.results && data.results.length > 0) {
        let html = '<h3>Firmen:</h3>';
        data.results.forEach(result => {
            let statusClass = 'cancelled';
            let statusText = 'Gelöscht';
            if (result.status === 'ACTIVE') {
                statusClass = 'active';
                statusText = 'Aktiv';
            } else if (result.status === 'BEING_CANCELLED') {
                statusClass = 'being-cancelled';
                statusText = 'Wird gelöscht';
            }
            
            html += `
                <div class="result-row">
                    <strong>${escapeHtml(result.name)}</strong>
                    <span class="status-badge ${statusClass}">${statusText}</span><br>
                    <small>UID: ${result.uid}</small>
            `;
            
            if (result.changes && result.changes.length > 0) {
                html += `<div class="changes-list">
                    <strong>Änderungen (${result.changes.length}):</strong>`;
                result.changes.forEach((change, idx) => {
                    const changeId = `change-${Math.random().toString(36).substr(2, 9)}`;
                    html += `
                        <div class="change-item clickable" data-change-id="${changeId}" data-company="${escapeHtml(result.name)}" data-date="${change.date}" data-codes="${window.btoa(JSON.stringify(change.codes))}" data-message="${escapeHtml(change.message || '')}">
                            <strong>${change.date}</strong>
                            <div class="change-codes">
                                ${change.codes.map(code => `<span class="change-code">${code}</span>`).join('')}
                            </div>
                            ${change.message ? `<div class="change-preview">${escapeHtml(change.message.substring(0, 100))}</div>` : ''}
                        </div>
                    `;
                });
                html += '</div>';
            }
            html += '</div>';
        });
        resultsTable.innerHTML = html;
    } else {
        resultsTable.innerHTML = '<p>Keine Ergebnisse gefunden.</p>';
    }
    
    const downloadButton = document.getElementById('downloadButton');
    if (downloadButton && data.output_file) {
        downloadButton.style.display = 'inline-block';
        downloadButton.onclick = () => {
            window.location.href = `${API_BASE}/download/${data.output_file}`;
        };
    }
    
    const downloadReportButton = document.getElementById('downloadReportButton');
    if (downloadReportButton && data.results) {
        downloadReportButton.style.display = 'inline-block';
        downloadReportButton.onclick = async () => {
            downloadReportButton.disabled = true;
            downloadReportButton.textContent = 'Wird erstellt...';
            try {
                const reportResponse = await fetch(`${API_BASE}/report`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        results: data.results
                    })
                });
                
                const reportData = await reportResponse.json();
                if (reportResponse.ok && reportData.report_file) {
                    window.location.href = `${API_BASE}/download/${reportData.report_file}`;
                } else {
                    alert('Fehler beim Erstellen des Berichts: ' + (reportData.error || 'Unbekannter Fehler'));
                }
            } catch (error) {
                alert('Fehler beim Erstellen des Berichts: ' + error.message);
            } finally {
                downloadReportButton.disabled = false;
                downloadReportButton.textContent = 'Änderungs-Bericht herunterladen';
            }
        };
    }
    
    document.getElementById('step4').scrollIntoView({ behavior: 'smooth' });
    
    // Event Listener für die Meldungen hinzufügen
    document.querySelectorAll('.change-item.clickable').forEach(item => {
        item.addEventListener('click', function() {
            const companyName = this.dataset.company;
            const date = this.dataset.date;
            const codes = JSON.parse(window.atob(this.dataset.codes));
            const message = this.dataset.message;
            showChangeDetails(companyName, date, codes, message);
        });
    });
}

function showChangeDetails(companyName, date, codes, message) {
    let modal = document.getElementById('changeModal');
    if (modal) modal.remove();
    
    modal = document.createElement('div');
    modal.className = 'change-modal';
    modal.innerHTML = `
        <div class="change-modal-content">
            <div class="change-modal-header">
                <h2>Änderungsdetails</h2>
                <button class="change-modal-close" onclick="closeChangeModal()">&times;</button>
            </div>
            <div class="change-modal-body">
                <div class="detail-section">
                    <label>Firma:</label>
                    <div class="detail-value">${escapeHtml(companyName)}</div>
                </div>
                <div class="detail-section">
                    <label>Datum:</label>
                    <div class="detail-value">${date}</div>
                </div>
                <div class="detail-section">
                    <label>Mutation Codes:</label>
                    <div class="detail-codes">
                        ${codes.map(c => `<span class="badge">${escapeHtml(c)}</span>`).join(' ')}
                    </div>
                </div>
                <div class="detail-section">
                    <label>Vollständige Meldung:</label>
                    <div class="detail-message">${escapeHtml(message || 'Keine Meldung verfügbar')}</div>
                </div>
            </div>
            <div class="change-modal-footer">
                <button class="btn btn-secondary" onclick="closeChangeModal()">Schließen</button>
            </div>
        </div>
    `;
    modal.id = 'changeModal';
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) closeChangeModal();
    });
    
    document.body.appendChild(modal);
    modal.style.display = 'flex';
}

function closeChangeModal() {
    const modal = document.getElementById('changeModal');
    if (modal) {
        modal.style.display = 'none';
        modal.remove();
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function resetApplication() {
    currentFile = null;
    currentColumn = null;
    currentResults = null;
    
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('step2').style.display = 'none';
    document.getElementById('step3').style.display = 'none';
    document.getElementById('step4').style.display = 'none';
    
    document.getElementById('step1').scrollIntoView({ behavior: 'smooth' });
}
