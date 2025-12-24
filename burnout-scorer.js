// Burnout Scoring Engine - Client-Side JavaScript
// Procesare 100% în browser, fără server

// Configurație scorare (din scoring_config.json)
const SCORING_CONFIG = {
    BAT: {
        total_items: 33,
        subscales: {
            epz: [0,1,2,3,4,5,6,7],
            dm: [8,9,10,11,12],
            acc: [13,14,15,16,17],
            ace: [18,19,20,21,22],
            ss_dp: [23,24,25,26,27],
            ss_sp: [28,29,30,31,32]
        }
    },
    PSS: {
        total_items: 14,
        reverse_items: [3,4,5,6,8,9,12]
    },
    DASS: {
        total_items: 21,
        subscales: {
            d: [0,1,9,12,14,17,19],
            a: [3,4,7,8,11,13,20],
            s: [2,5,6,10,15,16,18]
        }
    }
};

// Scale conversions
const BAT_SCALE = {
    'niciodată': 1, 'niciodata': 1,
    'rar': 2,
    'uneori': 3,
    'des': 4,
    'întotdeauna': 5, 'intotdeauna': 5
};

const PSS_SCALE = {
    'niciodată': 0, 'niciodata': 0,
    'rareori': 1,
    'uneori': 2,
    'adesea': 3,
    'foarte des': 4
};

const DASS_SCALE = {
    'nu mi se potrivește deloc': 0,
    'mi se potrivește doar într-o oarecare măsura, sau din când în când': 1,
    'mi se potrivește destul de mult sau destul de des': 2,
    'mi se potrivește foarte mult sau aproape întotdeauna': 3
};

// DASS severity categories
const DASS_SEVERITY = {
    d: [[0,9,'Normal'], [10,13,'Mild'], [14,20,'Moderate'], [21,27,'Severe'], [28,42,'Extremely Severe']],
    a: [[0,7,'Normal'], [8,9,'Mild'], [10,14,'Moderate'], [15,19,'Severe'], [20,42,'Extremely Severe']],
    s: [[0,14,'Normal'], [15,18,'Mild'], [19,25,'Moderate'], [26,33,'Severe'], [34,42,'Extremely Severe']]
};

// PSS interpretation
function interpretPSS(score) {
    if (score <= 13) return 'Low stress';
    if (score <= 26) return 'Moderate stress';
    return 'High stress';
}

// Get DASS severity
function getDASSeverity(score, subscale) {
    for (const [min, max, severity] of DASS_SEVERITY[subscale]) {
        if (score >= min && score <= max) return severity;
    }
    return 'Unknown';
}

// Convert response text to numeric
function convertResponse(value, testType) {
    if (value === null || value === undefined || value === '') return null;

    const text = value.toString().toLowerCase().trim();

    if (testType === 'BAT') {
        return BAT_SCALE[text] || null;
    } else if (testType === 'PSS') {
        return PSS_SCALE[text] || null;
    } else if (testType === 'DASS') {
        // Try exact match first
        if (DASS_SCALE[text] !== undefined) return DASS_SCALE[text];

        // Try prefix match for long responses
        for (const [key, value] of Object.entries(DASS_SCALE)) {
            if (text.startsWith(key.substring(0, 10))) {
                return value;
            }
        }
        return null;
    }
    return null;
}

// Parse CSV using PapaParse (handles multiline fields correctly)
function parseCSV(text) {
    // Parse with PapaParse
    const parsed = Papa.parse(text, {
        header: false,
        skipEmptyLines: true,
        trim: true
    });

    if (parsed.errors.length > 0) {
        console.error('CSV parse errors:', parsed.errors);
        throw new Error('CSV invalid: erori la parsare');
    }

    const data = parsed.data;
    if (data.length < 2) throw new Error('CSV invalid: prea puține linii');

    const header = data[0];
    const rows = data.slice(1);

    // Find item columns (those with brackets)
    const itemColumns = [];
    header.forEach((col, idx) => {
        if (col && col.includes('[') && col.includes(']')) {
            itemColumns.push(idx);
        }
    });

    if (itemColumns.length !== 68) {
        throw new Error(`CSV invalid: găsite ${itemColumns.length} items, așteptate 68`);
    }

    return { header, itemColumns, rows };
}

// Score single respondent
function scoreRespondent(row, itemColumns) {
    const result = {
        bat_scores: {},
        pss_score: null,
        dass_scores: {},
        quality: {
            missing_bat: 0,
            missing_pss: 0,
            missing_dass: 0,
            invalid_responses: 0
        }
    };

    // Extract item values
    const batCols = itemColumns.slice(0, 33);
    const pssCols = itemColumns.slice(33, 47);
    const dassCols = itemColumns.slice(47, 68);

    // BAT scoring
    const batValues = batCols.map(idx => convertResponse(row[idx], 'BAT'));
    for (const [subscale, positions] of Object.entries(SCORING_CONFIG.BAT.subscales)) {
        const subscaleValues = positions.map(pos => batValues[pos]).filter(v => v !== null);
        if (subscaleValues.length > 0) {
            result.bat_scores[subscale] = subscaleValues.reduce((a,b) => a+b, 0) / subscaleValues.length;
        } else {
            result.bat_scores[subscale] = null;
        }
        result.quality.missing_bat += positions.length - subscaleValues.length;
    }

    // BAT total
    const allBatValues = Object.values(result.bat_scores).filter(v => v !== null);
    result.bat_total = allBatValues.length > 0
        ? allBatValues.reduce((a,b) => a+b, 0) / allBatValues.length
        : null;

    // PSS scoring
    const pssValues = pssCols.map((idx, i) => {
        let value = convertResponse(row[idx], 'PSS');
        if (value !== null && SCORING_CONFIG.PSS.reverse_items.includes(i)) {
            value = 4 - value; // Reverse scoring
        }
        return value;
    });

    const validPss = pssValues.filter(v => v !== null);
    result.quality.missing_pss = pssValues.length - validPss.length;
    result.pss_score = validPss.length > 0 ? validPss.reduce((a,b) => a+b, 0) : null;

    // DASS scoring
    const dassValues = dassCols.map(idx => convertResponse(row[idx], 'DASS'));

    for (const [subscale, positions] of Object.entries(SCORING_CONFIG.DASS.subscales)) {
        const subscaleValues = positions.map(pos => dassValues[pos]).filter(v => v !== null);
        const score = subscaleValues.length > 0
            ? subscaleValues.reduce((a,b) => a+b, 0) * 2
            : null;
        result.dass_scores[subscale] = score;
        result.quality.missing_dass += positions.length - subscaleValues.length;
    }

    // Calculate completion rate
    const totalItems = 68;
    const missingTotal = result.quality.missing_bat + result.quality.missing_pss + result.quality.missing_dass;
    result.quality.completion_rate = ((totalItems - missingTotal) / totalItems * 100).toFixed(1);
    result.quality.data_quality = result.quality.completion_rate >= 90 ? 'high' :
                                   result.quality.completion_rate >= 70 ? 'medium' : 'low';

    return result;
}

// Generate GPT payload
function generateGPTPayload(scores) {
    return scores.map((score, idx) => ({
        respondent_index: idx,
        metadata: {
            assessment_date: new Date().toISOString().split('T')[0],
            instruments: ['BAT-33', 'PSS-14', 'DASS-21']
        },
        scores: {
            BAT: {
                subscales: score.bat_scores,
                total: score.bat_total
            },
            PSS: {
                total: score.pss_score,
                interpretation: score.pss_score !== null ? interpretPSS(score.pss_score) : null
            },
            DASS: {
                depression: {
                    score: score.dass_scores.d,
                    severity: score.dass_scores.d !== null ? getDASSeverity(score.dass_scores.d, 'd') : null
                },
                anxiety: {
                    score: score.dass_scores.a,
                    severity: score.dass_scores.a !== null ? getDASSeverity(score.dass_scores.a, 'a') : null
                },
                stress: {
                    score: score.dass_scores.s,
                    severity: score.dass_scores.s !== null ? getDASSeverity(score.dass_scores.s, 's') : null
                }
            }
        },
        quality: {
            completion_rate: `${score.quality.completion_rate}%`,
            data_quality: score.quality.data_quality
        }
    }));
}

// Download JSON file
function downloadJSON(data, filename) {
    const json = JSON.stringify(data, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

// Show error message
function showError(message) {
    const errorEl = document.getElementById('error');
    errorEl.textContent = '❌ ' + message;
    errorEl.classList.add('show');
    setTimeout(() => errorEl.classList.remove('show'), 5000);
}

// Show success message
function showSuccess(message) {
    const successEl = document.getElementById('success');
    successEl.textContent = '✅ ' + message;
    successEl.classList.add('show');
    setTimeout(() => successEl.classList.remove('show'), 5000);
}

// Update progress bar
function updateProgress(percent, text = null) {
    const progressFill = document.getElementById('progressFill');
    progressFill.style.width = percent + '%';
    progressFill.textContent = text || `${percent}%`;
}

// Display statistics
function displayStats(scores) {
    const statsEl = document.getElementById('stats');

    const avgBat = scores.filter(s => s.bat_total !== null)
        .reduce((sum, s) => sum + s.bat_total, 0) / scores.length;

    const avgPss = scores.filter(s => s.pss_score !== null)
        .reduce((sum, s) => sum + s.pss_score, 0) / scores.length;

    const avgDassD = scores.filter(s => s.dass_scores.d !== null)
        .reduce((sum, s) => sum + s.dass_scores.d, 0) / scores.length;

    const avgDassA = scores.filter(s => s.dass_scores.a !== null)
        .reduce((sum, s) => sum + s.dass_scores.a, 0) / scores.length;

    const avgDassS = scores.filter(s => s.dass_scores.s !== null)
        .reduce((sum, s) => sum + s.dass_scores.s, 0) / scores.length;

    statsEl.innerHTML = `
        <div class="stat-card">
            <div class="stat-value">${scores.length}</div>
            <div class="stat-label">Respondenți</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${avgBat.toFixed(2)}</div>
            <div class="stat-label">BAT mediu</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${avgPss.toFixed(1)}</div>
            <div class="stat-label">PSS mediu</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${avgDassD.toFixed(1)}</div>
            <div class="stat-label">DASS Depresie</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${avgDassA.toFixed(1)}</div>
            <div class="stat-label">DASS Anxietate</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">${avgDassS.toFixed(1)}</div>
            <div class="stat-label">DASS Stres</div>
        </div>
    `;
}

// Main processing function
let processedPayload = null;

async function processCSV() {
    const fileInput = document.getElementById('csvFile');
    const file = fileInput.files[0];

    if (!file) {
        showError('Te rog selectează un fișier CSV');
        return;
    }

    // Show progress
    document.getElementById('progress').classList.add('show');
    updateProgress(10, 'Citire fișier...');

    try {
        // Read file
        const text = await file.text();
        updateProgress(30, 'Parsare CSV...');

        // Parse CSV
        const { header, itemColumns, rows } = parseCSV(text);
        updateProgress(50, 'Procesare respondenți...');

        // Score all respondents
        const scores = [];
        for (let i = 0; i < rows.length; i++) {
            const score = scoreRespondent(rows[i], itemColumns);
            scores.push(score);
            updateProgress(50 + (i / rows.length) * 40, `Respondent ${i+1}/${rows.length}...`);
        }

        updateProgress(95, 'Generare payload GPT...');

        // Generate GPT payload
        processedPayload = generateGPTPayload(scores);

        updateProgress(100, '✓ Completat!');

        // Display results
        setTimeout(() => {
            document.getElementById('progress').classList.remove('show');
            document.getElementById('results').classList.add('show');
            displayStats(scores);
            showSuccess(`Procesare reușită! ${scores.length} respondenți scorați.`);
        }, 500);

    } catch (error) {
        console.error(error);
        showError('Eroare la procesare: ' + error.message);
        document.getElementById('progress').classList.remove('show');
    }
}

// Event listeners
document.getElementById('csvFile').addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        document.getElementById('fileName').textContent = file.name;
        document.getElementById('fileSize').textContent = `Dimensiune: ${(file.size / 1024).toFixed(1)} KB`;
        document.getElementById('fileInfo').classList.add('show');
        document.getElementById('processBtn').disabled = false;
    }
});

document.getElementById('processBtn').addEventListener('click', processCSV);

document.getElementById('downloadJson').addEventListener('click', function() {
    if (processedPayload) {
        const timestamp = new Date().toISOString().split('T')[0];
        downloadJSON(processedPayload, `burnout_gpt_payload_${timestamp}.json`);
        showSuccess('Fișier JSON descărcat! Poți să-l folosești în ChatGPT.');
    }
});
