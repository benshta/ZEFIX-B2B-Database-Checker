const API_BASE = 'http://localhost:5000/api';

let currentFile = null;
let currentColumn = null;
let currentResults = null;

document.getElementById('fileInput').addEventListener('change', handleFileSelect);
document.getElementById('resetButton').addEventListener('click', resetApplication);

async function handleFileSelect(event) {
    const file = event.target.files[0];
    if (!file) return;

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
            alert('Fehler: ' + data.error);
        }
    } catch (error) {
        alert('Fehler beim Hochladen: ' + error.message);
    }
}

function displayFileInfo(data) {
    const fileInfo = document.getElementById('fileInfo');
    fileInfo.innerHTML = `
        <strong>Datei:</strong> ${data.filename}<br>
        <strong>Spalten:</strong> ${data.columns.length}<br>
        <strong>Zeilen:</strong> ${data.row_count}
    `;
    fileInfo.style.display = 'block';
}

function showStep2(data) {
    document.getElementById('step2').style.display = 'block';
    
    const columnSelection = document.getElementById('columnSelection');
    columnSelection.innerHTML = '<h3>Wählen Sie die Spalte mit den UIDs:</h3>';
    
    data.columns.forEach(column => {
        const option = document.createElement('div');
        option.className = 'column-option';
        option.innerHTML = `
            <input type="radio" name="column" value="${column}" id="col_${column}">
            <label for="col_${column}">${column}</label>
        `;
        option.addEventListener('click', () => {
            document.querySelectorAll('.column-option').forEach(el => el.classList.remove('selected'));
            option.classList.add('selected');
            option.querySelector('input').checked = true;
            currentColumn = column;
            showPreview(data.preview, column);
        });
        columnSelection.appendChild(option);
    });
    
    document.getElementById('step3').style.display = 'block';
}

function showPreview(preview, selectedColumn) {
    const previewTable = document.getElementById('previewTable');
    
    if (preview.length === 0) {
        previewTable.innerHTML = '<p>Keine Daten verfügbar</p>';
        return;
    }
    
    const columns = Object.keys(preview[0]);
    let html = '<table><thead><tr>';
    columns.forEach(col => {
        const highlight = col === selectedColumn ? ' style="background: #fbbf24;"' : '';
        html += `<th${highlight}>${col}</th>`;
    });
    html += '</tr></thead><tbody>';
    
    preview.forEach(row => {
        html += '<tr>';
        columns.forEach(col => {
            const highlight = col === selectedColumn ? ' style="background: #fef3c7;"' : '';
            html += `<td${highlight}>${row[col] || ''}</td>`;
        });
        html += '</tr>';
    });
    
    html += '</tbody></table>';
    previewTable.innerHTML = html;
}

document.getElementById('queryButton').addEventListener('click', async () => {
    if (!currentFile || !currentColumn) {
        alert('Bitte wählen Sie zuerst eine Datei und eine Spalte aus.');
        return;
    }
    
    const days = parseInt(document.getElementById('daysInput').value) || 0;
    const queryButton = document.getElementById('queryButton');
    const progress = document.getElementById('queryProgress');
    
    queryButton.disabled = true;
    progress.style.display = 'block';
    progress.innerHTML = '<div class="loading"></div> Abfrage läuft...';
    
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
            alert('Fehler: ' + data.error);
        }
    } catch (error) {
        alert('Fehler bei der Abfrage: ' + error.message);
    } finally {
        queryButton.disabled = false;
        progress.style.display = 'none';
    }
});

function resetApplication() {
    // Reset alle Variablen
    currentFile = null;
    currentColumn = null;
    currentResults = null;
    
    // Reset Datei Input
    document.getElementById('fileInput').value = '';
    document.getElementById('fileInfo').style.display = 'none';
    
    // Verstecke alle Steps außer Step 1
    document.getElementById('step2').style.display = 'none';
    document.getElementById('step3').style.display = 'none';
    document.getElementById('step4').style.display = 'none';
    
    // Reset Formular
    document.getElementById('daysInput').value = 0;
    document.getElementById('columnSelection').innerHTML = '';
    document.getElementById('previewTable').innerHTML = '';
    document.getElementById('queryProgress').style.display = 'none';
    
    // Scroll nach oben
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function showResults(data) {
    document.getElementById('step4').style.display = 'block';
    
    // Dashboard mit Statistiken
    const dashboard = document.getElementById('dashboard');
    const stats = data.statistics || {};
    
    dashboard.innerHTML = `
        <div class="dashboard-grid">
            <div class="dashboard-card primary">
                <h3>Gesamt Firmen</h3>
                <div class="value" style="color: #2563eb;">${stats.total || 0}</div>
                <div class="label">Erfolgreich abgefragt</div>
            </div>
            <div class="dashboard-card success">
                <h3>Aktiv</h3>
                <div class="value" style="color: #059669;">${stats.active || 0}</div>
                <div class="label">${stats.active_percentage || 0}%</div>
                <div class="progress-bar-container">
                    <div class="progress-bar active" style="width: ${stats.active_percentage || 0}%"></div>
                </div>
            </div>
            <div class="dashboard-card warning">
                <h3>Wird gelöscht</h3>
                <div class="value" style="color: #f59e0b;">${stats.being_cancelled || 0}</div>
                <div class="label">${stats.being_cancelled_percentage || 0}%</div>
                <div class="progress-bar-container">
                    <div class="progress-bar being-cancelled" style="width: ${stats.being_cancelled_percentage || 0}%"></div>
                </div>
            </div>
            <div class="dashboard-card danger">
                <h3>Gelöscht</h3>
                <div class="value" style="color: #dc2626;">${stats.cancelled || 0}</div>
                <div class="label">${stats.cancelled_percentage || 0}%</div>
                <div class="progress-bar-container">
                    <div class="progress-bar cancelled" style="width: ${stats.cancelled_percentage || 0}%"></div>
                </div>
            </div>
            <div class="dashboard-card primary">
                <h3>Mit Änderungen</h3>
                <div class="value" style="color: #2563eb;">${stats.with_changes || 0}</div>
                <div class="label">${stats.total_changes || 0} Änderungen total</div>
            </div>
            ${data.error_count > 0 ? `
            <div class="dashboard-card danger">
                <h3>Fehler</h3>
                <div class="value" style="color: #dc2626;">${data.error_count}</div>
                <div class="label">Nicht gefunden</div>
            </div>
            ` : ''}
        </div>
    `;
    
    // Zusammenfassung
    const summary = document.getElementById('resultsSummary');
    summary.innerHTML = `
        <div class="results-summary">
            <div class="summary-card success">
                <h3>Erfolgreich</h3>
                <div class="value">${data.success_count}</div>
            </div>
            <div class="summary-card error">
                <h3>Fehler</h3>
                <div class="value">${data.error_count}</div>
            </div>
        </div>
    `;
    
    // Ergebnisse
    const resultsTable = document.getElementById('resultsTable');
    if (data.results.length > 0) {
        let html = '<h3>Firmendaten:</h3>';
        data.results.forEach(result => {
            let statusClass = 'cancelled';
            let statusText = result.status;
            if (result.status === 'ACTIVE') {
                statusClass = 'active';
                statusText = 'Aktiv';
            } else if (result.status === 'BEING_CANCELLED') {
                statusClass = 'being-cancelled';
                statusText = 'Wird gelöscht';
            } else if (result.status === 'CANCELLED') {
                statusClass = 'cancelled';
                statusText = 'Gelöscht';
            }
            html += `
                <div class="result-row">
                    <strong>${result.name}</strong>
                    <span class="status-badge ${statusClass}">${statusText}</span><br>
                    <small>UID: ${result.uid} | Rechtsform: ${result.legalForm}</small>
                    ${result.address ? `<br><small>Adresse: ${result.address.street} ${result.address.houseNumber}, ${result.address.city}</small>` : ''}
                    ${result.changes.length > 0 ? `
                        <div class="changes-list">
                            <strong>Änderungen:</strong>
                            ${result.changes.map((change, idx) => {
                                const changeId = `change-${result.uid.replace(/[^a-zA-Z0-9]/g, '')}-${idx}`;
                                const changeData = {
                                    companyName: result.name,
                                    date: change.date,
                                    codes: change.codes,
                                    message: change.message || ''
                                };
                                return `
                                    <div class="change-item clickable" data-change-id="${changeId}">
                                        <div class="change-header">
                                            <strong>${escapeHtml(change.date)}</strong>
                                            <div class="change-codes">
                                                ${change.codes.map(code => `<span class="change-code">${code}</span>`).join('')}
                                            </div>
                                        </div>
                                        ${change.message ? `<div class="change-preview">${escapeHtml(change.message.substring(0, 100))}${change.message.length > 100 ? '...' : ''}</div>` : ''}
                                        <div class="change-click-hint">Klicken für Details →</div>
                                        <script type="application/json" class="change-data">${JSON.stringify(changeData)}</script>
                                    </div>
                                `;
                            }).join('')}
                        </div>
                    ` : ''}
                </div>
            `;
        });
        resultsTable.innerHTML = html;
        
        // Event Listener für anklickbare Änderungen hinzufügen
        setTimeout(() => {
            document.querySelectorAll('.change-item.clickable').forEach(item => {
                item.addEventListener('click', function() {
                    const dataScript = this.querySelector('.change-data');
                    if (dataScript) {
                        try {
                            const changeData = JSON.parse(dataScript.textContent);
                            showChangeDetails(changeData.companyName, changeData.date, changeData.codes, changeData.message);
                        } catch (e) {
                            console.error('Fehler beim Laden der Änderungsdaten:', e);
                        }
                    }
                });
            });
        }, 100);
    } else {
        resultsTable.innerHTML = '<p>Keine Ergebnisse gefunden.</p>';
    }
    
    // Fehler
    if (data.errors.length > 0) {
        const errorsSection = document.getElementById('errorsSection');
        errorsSection.style.display = 'block';
        errorsSection.innerHTML = `
            <h3>Fehler:</h3>
            ${data.errors.map(err => `
                <div class="error-item">
                    <strong>UID ${err.uid}:</strong> ${err.error}
                </div>
            `).join('')}
        `;
    }
    
    // Download Buttons
    if (data.output_file) {
        const downloadButton = document.getElementById('downloadButton');
        downloadButton.style.display = 'inline-block';
        downloadButton.onclick = () => {
            window.location.href = `${API_BASE}/download/${data.output_file}`;
        };
        
        // Bericht-Download Button
        const reportButton = document.getElementById('downloadReportButton');
        reportButton.style.display = 'inline-block';
        reportButton.onclick = async () => {
            try {
                const response = await fetch(`${API_BASE}/report`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        results: data.results
                    })
                });
                
                const reportData = await response.json();
                if (response.ok && reportData.report_file) {
                    window.location.href = `${API_BASE}/download/${reportData.report_file}`;
                } else {
                    alert('Fehler beim Generieren des Berichts: ' + (reportData.error || 'Unbekannter Fehler'));
                }
            } catch (error) {
                alert('Fehler beim Generieren des Berichts: ' + error.message);
            }
        };
    }
    
    // Scroll zu Ergebnissen
    document.getElementById('step4').scrollIntoView({ behavior: 'smooth' });
}

// Hilfsfunktion zum Escapen von HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Zeige Details einer Änderung
function showChangeDetails(companyName, date, codes, message) {
    // Erstelle Modal
    const modal = document.createElement('div');
    modal.className = 'change-modal';
    modal.innerHTML = `
        <div class="change-modal-content">
            <div class="change-modal-header">
                <h2>Änderungsdetails</h2>
                <button class="change-modal-close" onclick="closeChangeModal()">&times;</button>
            </div>
            <div class="change-modal-body">
                <div class="change-detail-section">
                    <label>Firma:</label>
                    <div class="change-detail-value">${escapeHtml(companyName)}</div>
                </div>
                <div class="change-detail-section">
                    <label>Datum:</label>
                    <div class="change-detail-value">${date}</div>
                </div>
                <div class="change-detail-section">
                    <label>Mutation Codes:</label>
                    <div class="change-detail-value">
                        ${codes.map(code => `<span class="change-code">${code}</span>`).join('')}
                    </div>
                </div>
                <div class="change-detail-section">
                    <label>Meldung:</label>
                    <div class="change-detail-message">${escapeHtml(message || 'Keine Meldung verfügbar')}</div>
                </div>
            </div>
            <div class="change-modal-footer">
                <button class="btn btn-secondary" onclick="closeChangeModal()">Schließen</button>
            </div>
        </div>
    `;
    modal.id = 'changeModal';
    document.body.appendChild(modal);
    
    // Schließe bei Klick außerhalb
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            closeChangeModal();
        }
    });
}

// Schließe Modal
function closeChangeModal() {
    const modal = document.getElementById('changeModal');
    if (modal) {
        modal.remove();
    }
}

// ESC Taste zum Schließen
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeChangeModal();
    }
});

