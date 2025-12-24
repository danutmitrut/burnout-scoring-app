# 📊 Burnout Scoring Engine - Ghid Utilizator

## 🎯 Ce Este?

O aplicație web simplă pentru procesarea automată a testelor psihologice de burnout (BAT-33, PSS-14, DASS-21).

**Pentru tine înseamnă:**
- ✅ Deschizi link-ul în browser
- ✅ Încarci CSV-ul cu răspunsuri
- ✅ Descarci rezultatele pentru GPT
- ✅ Primești interpretare AI completă

**Zero instalări. Zero cod. Doar click-uri.**

---

## 🚀 Cum folosești aplicația

### Pasul 1: Deschide aplicația

Accesează link-ul (primit de la administrator):
```
https://[link-ul-aplicației]
```

### Pasul 2: Încarcă CSV-ul

1. Click pe **"Selectează fișierul Google Forms"**
2. Alege fișierul CSV exportat din Google Forms
3. Vezi confirmarea: "✓ Fișier încărcat"

### Pasul 3: Procesează datele

1. Click pe **"🚀 Procesează datele"**
2. Așteaptă 2-3 secunde (vezi bara de progres)
3. Apare: "✅ Procesare reușită!"

### Pasul 4: Descarcă rezultatele

Click pe **"🤖 Descarcă GPT Payload (JSON)"**

Salvează fișierul (ex: `burnout_gpt_payload_2025-12-24.json`)

### Pasul 5: Interpretează cu GPT

1. **Deschide** fișierul JSON descărcat (cu orice editor text)
2. **Selectează tot** conținutul (Cmd+A / Ctrl+A)
3. **Copiază** (Cmd+C / Ctrl+C)
4. **Mergi** la ChatGPT sau Claude
5. **Lipește** acest prompt:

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

## 📊 Ce conține JSON-ul?

Fișierul JSON include pentru fiecare respondent:

### Scoruri BAT-33
- **6 subscale:** Epuizare, Distanță mentală, Control cognitiv, Control emoțional, Deteriorare psihică, Deteriorare psihosomatică
- **Scor total:** Media tuturor subscalelor

### Scoruri PSS-14
- **Scor total:** 0-56 (Low/Moderate/High stress)
- **Interpretare:** Nivel de stres perceput

### Scoruri DASS-21
- **Depresie:** Scor + categorie severitate (Normal/Mild/Moderate/Severe)
- **Anxietate:** Scor + categorie severitate
- **Stres:** Scor + categorie severitate

### Metrici calitate
- **Completion rate:** Procent răspunsuri valide
- **Data quality:** high/medium/low

---

## 🔒 Securitate & Privacy

### Datele tale sunt sigure

**Aplicația procesează totul LOCAL în browser-ul tău:**

- ✅ CSV-ul nu e trimis pe niciun server
- ✅ Procesarea se face pe computerul tău
- ✅ Rezultatele sunt descărcate direct
- ✅ Zero tracking/analytics
- ✅ GDPR compliant

**Fluxul datelor:**
```
CSV pe computerul tău
    ↓
Procesare în browser (local)
    ↓
JSON descărcat pe computerul tău
    ↓
Tu decizi dacă îl trimiți în GPT
```

---

## 📱 Compatibilitate

Funcționează pe:
- ✅ **Desktop:** Windows, Mac, Linux
- ✅ **Tablet:** iPad, Android
- ✅ **Telefon:** iPhone, Android
- ✅ **Browsere:** Chrome, Firefox, Safari, Edge (moderne)

---

## ❓ Întrebări Frecvente

### 1. Ce fișier trebuie să încarc?

**CSV exportat din Google Forms** cu răspunsurile la cele 68 de întrebări (BAT + PSS + DASS).

### 2. Pot procesa mai mulți respondenți deodată?

**Da!** Încarcă CSV-ul cu toți respondenții. JSON-ul va conține array cu datele tuturor.

### 3. Cât durează procesarea?

**~2 secunde** pentru 100 de respondenți. Foarte rapid!

### 4. Datele mele sunt sigure?

**Da, 100%!** Totul se procesează local în browser-ul tău. Nimic nu e trimis pe server.

### 5. Trebuie să instalez ceva?

**Nu!** Doar deschizi link-ul în browser. Zero instalări.

### 6. Ce browser să folosesc?

Orice browser modern (Chrome, Firefox, Safari, Edge). Recomandare: Chrome sau Firefox.

### 7. Funcționează offline?

**Nu.** Trebuie internet pentru a accesa pagina prima dată. După, poți salva pagina local.

### 8. Ce fac dacă primesc eroare?

Verifică:
- CSV-ul are 68 coloane cu items `[text în paranteze pătrate]`
- Răspunsurile sunt în română
- Fișierul nu e corupt

Dacă problema persistă, contactează administratorul.

---

## 💡 Tips & Tricks

### Tip 1: Backup CSV
Păstrează întotdeauna backup-ul CSV-ului original înainte de procesare.

### Tip 2: JSON pentru fiecare cohortă
Când procesezi grupuri diferite, salvează JSON-urile cu nume descriptive:
- `burnout_cohort_A_2025-01.json`
- `burnout_cohort_B_2025-01.json`

### Tip 3: GPT Prompt templates
Salvează template-ul de prompt pentru a-l refolosi rapid.

### Tip 4: Interpretări batch
Pentru multe CSV-uri, procesează-le pe toate, descarcă JSON-urile, apoi trimite-le batch în GPT.

---

## 🎓 Exemplu complet

### Scenariul: Ai 50 de respondenți

1. **Export din Google Forms**
   - Mergi la Google Forms
   - Responses → Download responses (.csv)
   - Salvează `Raspunsuri_2025-12-24.csv`

2. **Upload în aplicație**
   - Deschide link-ul aplicației
   - Click "Selectează fișierul"
   - Alege `Raspunsuri_2025-12-24.csv`

3. **Procesează**
   - Click "Procesează datele"
   - Vezi: "50/50 respondenți... ✓ Completat!"

4. **Statistici**
   - Vezi automat:
     - Respondenți: 50
     - BAT mediu: 2.85
     - PSS mediu: 27.3

5. **Download**
   - Click "Descarcă GPT Payload"
   - Salvează `burnout_gpt_payload_2025-12-24.json`

6. **Interpretare GPT**
   - Deschide JSON în editor
   - Copiază tot
   - Lipește în ChatGPT cu promptul
   - Primești raport complet pentru toți 50

7. **Salvează raportul**
   - Copy raportul generat de GPT
   - Salvează în document Word/Google Docs
   - Distribuie către stakeholderi

---

## 📞 Suport

### Probleme tehnice
Contactează administratorul aplicației.

### Întrebări despre interpretări
Consultă un psiholog/expert în burnout.

### Feedback
Trimite sugestii pentru îmbunătățiri către administrator.

---

## 🎉 Succes!

**Aplicația simplifică dramatic procesul de scorare!**

**Înainte:**
- ❌ Scorare manuală (ore de muncă)
- ❌ Risc de erori de calcul
- ❌ Formatare rezultate

**Acum:**
- ✅ Upload CSV (5 secunde)
- ✅ Procesare automată (2 secunde)
- ✅ Download JSON (1 secundă)
- ✅ Interpretare GPT (30 secunde)

**Total: <1 minut vs ore de muncă manuală!**

---

**Versiune:** 1.0 Browser-Based
**Data:** Decembrie 2025
**Status:** Production-ready ✅

**Enjoy! 🎉**
