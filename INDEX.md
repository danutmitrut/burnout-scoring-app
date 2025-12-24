# 📚 Index Documentație - Burnout Scoring Engine

## 🚀 Start Rapid

**Nou aici?** Citește în această ordine:

1. **[QUICK_START_RO.md](QUICK_START_RO.md)** ⚡ Start în 5 minute
2. **[README_SIMPLE.md](README_SIMPLE.md)** 📖 Manual complet
3. **[PROJECT_FINAL.md](PROJECT_FINAL.md)** 🎯 Rezumat proiect

---

## 📄 Toate Fișierele

### 🔧 Scripturi Executabile

| Fișier | Scop | Cum se folosește |
|--------|------|------------------|
| **score_simple.py** | Motor de scorare principal | `python3 score_simple.py --input data.csv --output results/` |
| **extract_config.py** | Extrage config din Excel | `python3 extract_config.py --excel teste.xlsx` |

### ⚙️ Configurație

| Fișier | Scop | Când se modifică |
|--------|------|------------------|
| **scoring_config.json** | Config scorare (subscale, reverse) | După modificări în `teste.xlsx` |
| **requirements.txt** | Dependențe Python | Când instalezi prima dată |

### 📚 Documentație

| Fișier | Scop | Pentru cine |
|--------|------|-------------|
| **[QUICK_START_RO.md](QUICK_START_RO.md)** | Ghid rapid (3 pag) | Utilizatori noi |
| **[README_SIMPLE.md](README_SIMPLE.md)** | Manual complet (15+ pag) | Toți utilizatorii |
| **[PROJECT_FINAL.md](PROJECT_FINAL.md)** | Rezumat proiect | Project managers |
| **[INDEX.md](INDEX.md)** | Acest fișier | Navigare |

### 📊 Date (nu în repo)

| Fișier | Unde e | Scop |
|--------|--------|------|
| `teste.xlsx` | Desktop | Etalon golden standard |
| `*.csv` | Desktop/Google Forms | Exporturi răspunsuri |

### 📁 Output (generat)

| Fișier | Unde e | Ce conține |
|--------|--------|------------|
| `results/scores.csv` | După rulare | Scoruri calculate |
| `results/gpt_payload.json` | După rulare | Payload pentru GPT |

---

## 🎯 Ghiduri pe Scenarii

### Scenariul 1: Scorez pentru prima dată

**Pași:**
1. Instalează: `pip install pandas numpy`
2. Rulează: `python3 score_simple.py --input "CSV-ul-tau.csv" --output results/`
3. Vezi: `results/scores.csv`

**Documente utile:**
- [QUICK_START_RO.md](QUICK_START_RO.md) - Start rapid
- [README_SIMPLE.md](README_SIMPLE.md) - Secțiunea "Utilizare"

### Scenariul 2: Am modificat teste.xlsx

**Pași:**
1. Actualizează config: `python3 extract_config.py`
2. Scorează din nou: `python3 score_simple.py --input data.csv`

**Documente utile:**
- [README_SIMPLE.md](README_SIMPLE.md) - Secțiunea "Actualizare Configurație"
- [QUICK_START_RO.md](QUICK_START_RO.md) - Secțiunea "Actualizare Configurație"

### Scenariul 3: Ceva nu merge

**Unde verific:**
1. [QUICK_START_RO.md](QUICK_START_RO.md) - Secțiunea "Troubleshooting Rapid"
2. [README_SIMPLE.md](README_SIMPLE.md) - Secțiunea "Troubleshooting"
3. [PROJECT_FINAL.md](PROJECT_FINAL.md) - Secțiunea "Troubleshooting"

**Checklist rapid:**
- [ ] Am instalat pandas și numpy?
- [ ] CSV-ul are 68 coloane items?
- [ ] Răspunsurile sunt în română?
- [ ] Am fișierul `scoring_config.json`?

### Scenariul 4: Vreau să înțeleg cum funcționează

**Documente utile:**
1. [PROJECT_FINAL.md](PROJECT_FINAL.md) - Secțiunea "Algoritmi de Scorare"
2. [README_SIMPLE.md](README_SIMPLE.md) - Secțiunea "Cum funcționează"
3. `score_simple.py` - Cod sursă (460 linii, comentat)

### Scenariul 5: Trebuie să explic cursanților

**Documente utile:**
1. [PROJECT_FINAL.md](PROJECT_FINAL.md) - Secțiunea "Pentru Cursanți"
2. [README_SIMPLE.md](README_SIMPLE.md) - Tot (exemplu de cod profesionist)

---

## 🔍 Căutare Rapidă

### Concepte Cheie

| Concept | Unde e explicat |
|---------|-----------------|
| **BAT subscale** | [PROJECT_FINAL.md](PROJECT_FINAL.md) - "Algoritmi de Scorare" |
| **PSS reverse scoring** | [README_SIMPLE.md](README_SIMPLE.md) - "Conversie răspunsuri" |
| **DASS severity** | [QUICK_START_RO.md](QUICK_START_RO.md) - "Interpretare Rapidă" |
| **Configurație JSON** | [PROJECT_FINAL.md](PROJECT_FINAL.md) - "Configurația de Scorare" |
| **CSV structură** | [README_SIMPLE.md](README_SIMPLE.md) - "Structura CSV" |
| **Performance** | [PROJECT_FINAL.md](PROJECT_FINAL.md) - "Performance" |

### Întrebări Frecvente

| Întrebare | Răspuns în |
|-----------|-----------|
| Cum instalez? | [QUICK_START_RO.md](QUICK_START_RO.md) - Pas 1 |
| Cum interpretez scorurile? | [QUICK_START_RO.md](QUICK_START_RO.md) - "Interpretare Rapidă" |
| De ce PSS are reverse? | [README_SIMPLE.md](README_SIMPLE.md) - Nota la PSS |
| Cum actualizez config? | [QUICK_START_RO.md](QUICK_START_RO.md) - Secțiunea dedicată |
| Scorurile par greșite? | [README_SIMPLE.md](README_SIMPLE.md) - "Validare Rezultate" |
| Cum merg mai rapid? | Deja rapid! (<1s pentru 100 respondents) |

---

## 📊 Structura Proiectului

```
burnout-scoring-app/
│
├── 📘 INDEX.md                  ← TU EȘTI AICI
│
├── 🚀 START RAPID
│   ├── QUICK_START_RO.md        ← Citește primul!
│   └── requirements.txt
│
├── 📖 DOCUMENTAȚIE DETALIATĂ
│   ├── README_SIMPLE.md         ← Manual complet
│   └── PROJECT_FINAL.md         ← Rezumat final
│
├── 🔧 COD EXECUTABIL
│   ├── score_simple.py          ← Script principal
│   └── extract_config.py        ← Actualizare config
│
├── ⚙️ CONFIGURAȚIE
│   └── scoring_config.json      ← Config scorare
│
└── 📊 OUTPUT (generat)
    └── results/
        ├── scores.csv
        └── gpt_payload.json
```

---

## 🎓 Flux de Lucru Recomandat

### Pentru Utilizatori Noi

```
1. Citește QUICK_START_RO.md (5 min)
   ↓
2. Instalează dependențe (1 min)
   ↓
3. Rulează primul test (30 sec)
   ↓
4. Verifică results/scores.csv
   ↓
5. Dacă totul OK → folosește în producție
   ↓
6. Dacă ceva nu merge → README_SIMPLE.md "Troubleshooting"
```

### Pentru Utilizatori Avansați

```
1. Modifică teste.xlsx (dacă e cazul)
   ↓
2. python3 extract_config.py
   ↓
3. python3 score_simple.py --input batch/*.csv
   ↓
4. Automatizează (cron/script)
```

### Pentru Cursanți

```
1. Citește PROJECT_FINAL.md - "Pentru Cursanți"
   ↓
2. Studiază score_simple.py (460 linii, comentate)
   ↓
3. Testează modificări mici
   ↓
4. Extinde funcționalitatea
```

---

## ✅ Checklist Calitate

Înainte de a folosi în producție:

- [ ] Am citit cel puțin QUICK_START_RO.md
- [ ] Am instalat dependențele
- [ ] Am rulat un test cu date reale
- [ ] Am validat 2-3 scoruri manual
- [ ] Scorurile par corecte
- [ ] `data_quality = "high"` în output
- [ ] Am înțeles interpretarea scorurilor

---

## 🆘 Suport

### Ordine de consultare:

1. **[QUICK_START_RO.md](QUICK_START_RO.md)** - Probleme frecvente
2. **[README_SIMPLE.md](README_SIMPLE.md)** - Troubleshooting detaliat
3. **[PROJECT_FINAL.md](PROJECT_FINAL.md)** - Detalii tehnice
4. Codul sursă - Comentat extensiv

### Debug rapid:

```bash
# Verifică structura CSV
python3 -c "
import pandas as pd
df = pd.read_csv('data.csv')
print(f'Coloane: {len(df.columns)}')
items = [i for i,c in enumerate(df.columns) if '[' in c]
print(f'Items: {len(items)} (poziții {items[0]}-{items[-1]})')
"

# Test conversie răspuns
python3 -c "
from score_simple import BurnoutScorer
scorer = BurnoutScorer()
print(scorer.convert_response('Uneori', 'BAT'))  # Ar trebui (3.0, True)
"
```

---

## 🎯 În Rezumat

| Dacă vrei... | Citește... |
|-------------|-----------|
| **Start rapid** | [QUICK_START_RO.md](QUICK_START_RO.md) |
| **Tot ce trebuie să știi** | [README_SIMPLE.md](README_SIMPLE.md) |
| **Înțelegere profundă** | [PROJECT_FINAL.md](PROJECT_FINAL.md) |
| **Fix rapid pentru erori** | [QUICK_START_RO.md](QUICK_START_RO.md) → Troubleshooting |
| **Să predai altora** | [PROJECT_FINAL.md](PROJECT_FINAL.md) → Pentru Cursanți |

---

**Versiune documentație:** 1.0 Final
**Ultima actualizare:** 22 Decembrie 2025
**Status:** Complete ✅
