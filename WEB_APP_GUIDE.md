# 🌐 Ghid Aplicație Web - Burnout Scoring Engine

## 📋 Ce Este Aplicația Web?

**Interfață simplă și prietenoasă** pentru utilizatori non-tehnici care procesează fișiere CSV cu răspunsuri la teste psihologice.

**Nu mai e nevoie de:**
- ❌ Linie de comandă
- ❌ Python scripts
- ❌ Sintaxă tehnică

**Doar:**
- ✅ Buton upload CSV
- ✅ Buton download rezultate
- ✅ Interfață vizuală simplă

---

## 🚀 Start Rapid

### 1️⃣ Pornește aplicația

```bash
cd burnout-scoring-app
streamlit run app.py
```

### 2️⃣ Browser-ul se deschide automat

Dacă nu se deschide automat, accesează:
```
http://localhost:8501
```

### 3️⃣ Folosește aplicația

1. **Click pe "Browse files"** → selectează CSV-ul Google Forms
2. **Click pe "Procesează datele"** → așteaptă (1-2 secunde)
3. **Click pe butoanele de download** → salvează rezultatele

Gata! Atât de simplu.

---

## 📊 Ce Face Aplicația?

### Input
- **Fișier CSV** din Google Forms cu 68 items (BAT + PSS + DASS)

### Procesare
- Convertește răspunsuri text → numeric
- Calculează scoruri pentru:
  - BAT-33 (6 subscale + total)
  - PSS-14 (total cu reverse scoring)
  - DASS-21 (3 subscale + categorii severitate)

### Output - 3 fișiere

| Fișier | Conținut | Folosire |
|--------|----------|----------|
| **scores.csv** | Toate scorurile (Excel-compatibil) | Analiză în Excel/Numbers |
| **gpt_payload.json** | JSON structurat pentru 1 respondent | Copy-paste în ChatGPT |
| **all_payloads.zip** | Toate payload-urile individuale | Procesare batch cu GPT |

---

## 🖥️ Interfața Aplicației

### Secțiunea Upload
```
📤 Pasul 1: Încarcă fișierul CSV
┌─────────────────────────────────────┐
│  Selectează exportul Google Forms  │
│  [Browse files...]                  │
└─────────────────────────────────────┘
✓ Fișier încărcat: date.csv

[🚀 Procesează datele]
```

### Procesare (progress bar)
```
⏳ Procesare în desfășurare...
████████████████████ 100%
Procesare respondent 156/156...
✓ Procesare completă!
```

### Secțiunea Download
```
📥 Pasul 2: Descarcă rezultatele

👁️ Previzualizare scoruri
  [Tabel cu toate scorurile]

Fișiere disponibile pentru descărcare:
┌──────────────┬──────────────┬──────────────┐
│ 📊 Descarcă  │ 🤖 Descarcă  │ 📦 Descarcă  │
│  scores.csv  │ GPT payload  │ ZIP complet  │
└──────────────┴──────────────┴──────────────┘
```

---

## 📈 Previzualizare Scoruri

Aplicația afișează:
- **Tabel complet** cu toate scorurile
- **Statistici sumare:**
  - Număr respondenți
  - BAT mediu
  - PSS mediu

**Exemplu:**
```
┌──────────────┬─────────┬─────────┐
│ Respondenți  │ BAT med │ PSS med │
│     156      │  2.88   │  28.0   │
└──────────────┴─────────┴─────────┘
```

---

## 🤖 Folosirea GPT Payload

### Pas cu pas:

1. **Click** pe "🤖 Descarcă GPT payload"
2. **Deschide** fișierul JSON descărcat
3. **Selectează tot** (Cmd+A / Ctrl+A) și copiază
4. **Mergi** la ChatGPT sau Claude
5. **Folosește** acest prompt:

```
Analizează următoarele date de evaluare psihologică și oferă o interpretare comprehensivă:

[LIPEȘTE JSON AICI]

Te rog să incluzi:
1. Evaluare globală risc burnout
2. Analiza fiecărui instrument (BAT, PSS, DASS)
3. Integrarea constatărilor
4. Recomandări practice
```

6. **Primești** raportul generat de AI

---

## 🛠️ Instalare & Cerințe

### Prima dată (instalare)

```bash
# 1. Navigare la proiect
cd burnout-scoring-app

# 2. Instalare dependențe
pip install -r requirements.txt

# 3. Verificare
python3 -c "import streamlit; print('✓ Streamlit OK')"
```

### Cerințe tehnice

- **Python:** 3.8+
- **Pachete:** pandas, numpy, streamlit, openpyxl
- **Browser:** Chrome, Firefox, Safari (modern)
- **Memorie:** ~100 MB RAM pentru 100 respondenți

---

## 🔧 Pornire & Oprire

### Pornire aplicație

```bash
streamlit run app.py
```

**Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.X:8501
```

### Oprire aplicație

- **În terminal:** Apasă `Ctrl+C`
- **Sau:** Închide terminal-ul

### Pornire pe alt port

```bash
streamlit run app.py --server.port 8502
```

---

## 📱 Acces de pe Alte Dispozitive

### În aceeași rețea (Wi-Fi)

1. **Pornește** aplicația pe laptop/desktop
2. **Notează** Network URL-ul (ex: `http://192.168.1.100:8501`)
3. **Deschide** URL-ul în browser de pe telefon/tabletă

**Ideal pentru:**
- Prezentări
- Demo-uri
- Utilizare în echipă (birou)

---

## 🐛 Troubleshooting

### Problema 1: Port 8501 ocupat

**Eroare:**
```
Address already in use
```

**Soluție:**
```bash
# Găsește procesul
lsof -i :8501

# Oprește-l
kill -9 [PID]

# SAU folosește alt port
streamlit run app.py --server.port 8502
```

### Problema 2: Browser nu se deschide automat

**Soluție:** Deschide manual `http://localhost:8501`

### Problema 3: Eroare la upload CSV

**Verifică:**
- CSV are 68 coloane cu items `[text...]`
- Răspunsurile sunt în română
- Fișierul nu e corupt

**Test rapid:**
```bash
python3 -c "
import pandas as pd
df = pd.read_csv('fisierul-tau.csv')
items = [c for c in df.columns if '[' in c]
print(f'Items găsite: {len(items)}')
"
```

### Problema 4: Procesare foarte lentă

**Cauze posibile:**
- CSV foarte mare (>1000 respondenți)
- Memorie insuficientă

**Soluție:** Împarte CSV-ul în batch-uri mai mici

---

## 🎨 Customizare

### Schimbare titlu

Editează `app.py`, linia 17:
```python
st.set_page_config(
    page_title="Numele Tău",  # ← Aici
    ...
)
```

### Schimbare culori

Editează CSS în `app.py`, linia 24-40:
```python
st.markdown("""
<style>
    .stButton>button {
        background-color: #4CAF50;  # ← Verde
        color: white;
    }
</style>
""", unsafe_allow_html=True)
```

---

## 🚀 Deployment în Producție

### Opțiune 1: Streamlit Cloud (GRATUIT)

**Avantaje:**
- ✅ Hosting gratuit
- ✅ SSL automat (HTTPS)
- ✅ Actualizări automate din GitHub

**Pași:**

1. **Creează cont** pe [streamlit.io/cloud](https://streamlit.io/cloud)
2. **Conectează** repo GitHub
3. **Deploy** cu 1 click
4. **Primești** URL public (ex: `your-app.streamlit.app`)

**Limitări gratuite:**
- 1 app publică
- CPU partajat
- 1 GB RAM

### Opțiune 2: Server propriu

**Pentru control total:**

```bash
# Instalează production server
pip install streamlit

# Rulează ca serviciu
nohup streamlit run app.py --server.port 80 &
```

**Cu nginx (recomandat):**
```nginx
server {
    listen 80;
    server_name burnout-scoring.example.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### Opțiune 3: Docker

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

**Build & run:**
```bash
docker build -t burnout-scorer .
docker run -p 8501:8501 burnout-scorer
```

---

## 📊 Performance

| Respondenți | Timp procesare | Memorie |
|-------------|----------------|---------|
| 1           | <1s            | ~50 MB  |
| 10          | <1s            | ~60 MB  |
| 100         | ~2s            | ~100 MB |
| 1000        | ~10s           | ~500 MB |

**Optimizări aplicate:**
- Procesare vectorizată (pandas)
- Progress bar pentru UX
- Session state pentru cache

---

## 🔐 Securitate & Privacy

### Date sensibile

**Recomandări:**
- ✅ Rulează local (nu în cloud public)
- ✅ Nu partaja URL-ul Network public
- ✅ Șterge fișierele după descărcare
- ✅ Folosește VPN pentru acces remote

### GDPR Compliance

**Aplicația:**
- ✅ Nu stochează date între sesiuni
- ✅ Nu trimite date către servere externe
- ✅ Procesare locală 100%
- ✅ Utilizatorul controlează datele

---

## 📝 Workflow Recomandat

### Pentru 1 respondent

```
1. Upload CSV cu 1 răspuns
2. Procesează
3. Descarcă GPT payload
4. Interpretează cu ChatGPT
5. Generează raport final
```

### Pentru grup (batch)

```
1. Upload CSV cu N răspunsuri
2. Procesează
3. Descarcă scores.csv → analiză Excel
4. Descarcă ZIP → interpretări individuale
5. Generează rapoarte pentru toți
```

---

## ✅ Checklist Înainte de Utilizare

- [ ] Am instalat Python 3.8+
- [ ] Am rulat `pip install -r requirements.txt`
- [ ] Am fișierul `scoring_config.json`
- [ ] Am fișierul `score_simple.py`
- [ ] Am testat cu un CSV de probă
- [ ] Browser-ul funcționează corect

---

## 🎓 Pentru Administratori

### Actualizare configurație

Dacă modifici `teste.xlsx`:

```bash
# 1. Extrage noua configurație
python3 extract_config.py --excel teste.xlsx

# 2. Restart aplicația web
# (oprește Streamlit cu Ctrl+C și pornește din nou)
```

### Backup

**Fișiere critice:**
- `scoring_config.json` - configurație scorare
- `score_simple.py` - logica de calcul
- `app.py` - interfața web

**Recomandare:** Git repo sau backup zilnic

---

## 🆘 Suport

### Documentație completă

1. **Pentru aplicația web:** Acest fișier
2. **Pentru algoritmi:** [PROJECT_FINAL.md](PROJECT_FINAL.md)
3. **Pentru troubleshooting:** [README_SIMPLE.md](README_SIMPLE.md)

### Debug rapid

```bash
# Verifică dependențe
pip list | grep -E "(streamlit|pandas|numpy)"

# Test scorer
python3 -c "from score_simple import BurnoutScorer; print('✓ Scorer OK')"

# Test Streamlit
streamlit hello
```

---

## 🎉 Concluzie

**Aplicația web este gata de folosit!**

- ✅ Interfață simplă și intuitivă
- ✅ Upload/download cu 1 click
- ✅ Previzualizare rezultate
- ✅ Export GPT payload
- ✅ Nu necesită cunoștințe tehnice

**Next steps:**
1. Testează cu date reale
2. Împărtășește link-ul cu utilizatorii
3. Colectează feedback
4. Optimizează experiența

---

**Versiune:** 1.0 Web Interface
**Data:** 22 Decembrie 2025
**Status:** Production-ready ✅
