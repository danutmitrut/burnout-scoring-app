# Burnout Scoring Engine

Motor de scorare **rapid și precis** pentru evaluări psihologice de burnout.

## 🎯 Ce Face

Procesează exporturi Google Forms și calculează scoruri validate pentru:
- **BAT-33** (Burnout Assessment Tool) - 6 subscale + total
- **PSS-14** (Perceived Stress Scale) - scor total cu reverse
- **DASS-21** (Depression Anxiety Stress) - 3 subscale + categorii severitate

**Output:**
- ✅ `scores.csv` - scoruri calculate pentru toți respondenții
- ✅ `gpt_payload.json` - payload structurat pentru interpretare GPT

## ⚡ Quick Start

### 🌐 Interfață Web (Recomandat pentru utilizatori non-tehnici)

```bash
# 1. Instalează
pip install -r requirements.txt

# 2. Pornește aplicația web
streamlit run app.py

# 3. Folosește interfața din browser
#    - Upload CSV
#    - Click "Procesează datele"
#    - Download rezultate
```

**Ghid complet:** [WEB_APP_GUIDE.md](WEB_APP_GUIDE.md)

### 💻 Linie de comandă (Pentru utilizatori tehnici)

```bash
# 1. Instalează
pip install pandas numpy

# 2. Scorează
python3 score_simple.py --input "date.csv" --output results/

# 3. Vezi rezultate
open results/scores.csv
```

**Timpul de procesare:** <1 secundă pentru 100 respondenți

## 📊 Exemplu Output

### scores.csv
```csv
respondent_index,BAT_total,PSS_total,DASS_depression_severity,...
0,2.88,28.0,Mild,...
1,3.45,42.0,Moderate,...
```

### gpt_payload.json
```json
{
  "scores": {
    "BAT": {"total": 2.88, "subscales": {...}},
    "PSS": {"total": 28.0, "interpretation": "High stress"},
    "DASS": {"depression": {"score": 12.0, "severity": "Mild"}, ...}
  },
  "quality": {"completion_rate": "100.0%", "data_quality": "high"}
}
```

## 📚 Documentație

| Document | Scop | Timp citire |
|----------|------|-------------|
| **[WEB_APP_GUIDE.md](WEB_APP_GUIDE.md)** | 🌐 Ghid aplicație web | 10 min |
| **[INDEX.md](INDEX.md)** | Navigator documentație | 2 min |
| **[QUICK_START_RO.md](QUICK_START_RO.md)** | Ghid rapid CLI | 5 min |
| **[README_SIMPLE.md](README_SIMPLE.md)** | Manual complet | 15 min |
| **[PROJECT_FINAL.md](PROJECT_FINAL.md)** | Rezumat tehnic | 10 min |

**Recomandat pentru:**
- **Utilizatori non-tehnici:** [WEB_APP_GUIDE.md](WEB_APP_GUIDE.md)
- **Utilizatori tehnici:** [QUICK_START_RO.md](QUICK_START_RO.md)

## 🔧 Cerințe

- Python 3.8+
- pandas, numpy
- CSV export din Google Forms (68 items)
- `scoring_config.json` (furnizat)

## 🚀 Caracteristici

- ✅ **Rapid** - 3x mai rapid decât versiunea complexă
- ✅ **Precis** - scorare deterministă 100% reproductibilă
- ✅ **Simplu** - 460 linii cod vs 1,558
- ✅ **Robust** - zero risc erori mapping
- ✅ **Complet** - include metrici calitate date
- ✅ **Interfață Web** - UI prietenoasă pentru utilizatori non-tehnici

## 📈 Performance

| Respondenți | Timp procesare |
|-------------|---------------|
| 1 | <1 secundă |
| 100 | ~1 secundă |
| 1000 | ~5 secunde |

## 🎓 Pentru Cursanți

Cod educațional cu:
- Type hints complete
- Comentarii extinse
- Algoritmi clari
- Arhitectură simplă

Vezi [PROJECT_FINAL.md](PROJECT_FINAL.md) - secțiunea "Pentru Cursanți"

## 📝 Licență

Uz intern. Nu pentru distribuție publică.

---

**Versiune:** 1.0 Simplificată
**Status:** Production-ready ✅
**Data:** Decembrie 2025
