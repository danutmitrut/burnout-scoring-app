# 🤖 Ghid Setup GPT Custom - Burnout Assessment Interpreter

## 📋 Ce ai nevoie

1. ✅ **GPT_INSTRUCTIONS_SHORT.md** (5,865 caractere) - Instrucțiuni principale
2. ✅ **GPT_CUSTOM_INSTRUCTIONS.md** (23,852 caractere) - Protocol detaliat (Knowledge Base)
3. ✅ Cont ChatGPT Plus sau Team

---

## 🚀 Pași Setup (5 minute)

### Pas 1: Creează GPT Custom

1. Mergi pe [ChatGPT](https://chat.openai.com)
2. Click **"Explore GPTs"** (sidebar stânga)
3. Click **"Create a GPT"** (buton dreapta sus)

### Pas 2: Configurare Bază

**În tab "Create":**

1. **Name:**
   ```
   Burnout Assessment Interpreter
   ```

2. **Description:**
   ```
   Expert interpreter for BAT-33, PSS-14, DASS-21 psychological assessments. Generates comprehensive burnout risk reports from JSON data with evidence-based recommendations.
   ```

3. **Profile Picture:** (opțional)
   - Sugerare: Iconița cu stethoscope sau clipboard medical

### Pas 3: Instructions (IMPORTANT!)

Click tab **"Configure"**

În câmpul **"Instructions"**, copiază **TOT** conținutul din:
```
GPT_INSTRUCTIONS_SHORT.md
```

**Cum copiezi:**
```bash
# Opțiunea 1 - Deschide fișierul
open /Users/danmitrut/burnout-scoring-app/GPT_INSTRUCTIONS_SHORT.md

# Opțiunea 2 - Afișează în terminal
cat /Users/danmitrut/burnout-scoring-app/GPT_INSTRUCTIONS_SHORT.md
```

Apoi **Cmd+A** (Select All) → **Cmd+C** (Copy) → Paste în Instructions

**Verifică:** Trebuie să vezi exact 5,865 caractere (ChatGPT îți arată counter-ul)

### Pas 4: Knowledge Base (ESENȚIAL!)

Tot în tab **"Configure"**, scroll down la secțiunea **"Knowledge"**

1. Click **"Upload files"**
2. Navighează la:
   ```
   /Users/danmitrut/burnout-scoring-app/GPT_CUSTOM_INSTRUCTIONS.md
   ```
3. Upload fișierul
4. Așteaptă confirmarea (verde check ✓)

**IMPORTANT:** GPT-ul va citi acest fișier pentru algoritmii detaliați!

### Pas 5: Capabilities

În secțiunea **"Capabilities"**, activează:

- ✅ **Code Interpreter** - Pentru parsare JSON
- ❌ **Web Browsing** - Nu e necesar
- ❌ **DALL·E Image Generation** - Nu e necesar

### Pas 6: Conversation Starters (Opțional)

Adaugă prompts pre-configurate pentru utilizatori:

```
1. "Am un fișier JSON cu scoruri burnout. Poți să-l analizezi?"

2. "Generează raport pentru evaluarea de burnout"

3. "Interpretează aceste date psihologice"

4. "Analizează risc burnout și oferă recomandări"
```

### Pas 7: Publish

1. Click **"Save"** (dreapta sus)
2. Alege vizibilitate:
   - **Only me** - Doar pentru tine (recomandat inițial pentru testare)
   - **Anyone with a link** - Oricine cu link-ul
   - **Public** - Listare în GPT Store (nu recomandat pentru date medicale)

3. Click **"Confirm"**

**Link-ul tău GPT Custom va fi ceva de genul:**
```
https://chat.openai.com/g/g-XXXXXXXX-burnout-assessment-interpreter
```

---

## ✅ Testare

### Test 1: Verifică Knowledge Base

În GPT-ul tău nou, scrie:
```
Ai acces la fișierul GPT_CUSTOM_INSTRUCTIONS.md? Poți să-mi confirmi că îl vezi în knowledge base?
```

**Răspuns așteptat:** "Da, am acces la fișierul GPT_CUSTOM_INSTRUCTIONS.md..."

### Test 2: Upload JSON Real

1. Procesează un CSV în aplicația web
2. Descarcă JSON payload
3. Upload în GPT Custom
4. Verifică că generează raport cu:
   - ✅ Executive Summary
   - ✅ Analiza BAT detaliată (6 subscale)
   - ✅ Analiza PSS
   - ✅ Analiza DASS (3 subscale)
   - ✅ Integrare constatări
   - ✅ Recomandări concrete
   - ✅ Action checklist

---

## 🔧 Troubleshooting

### Problema 1: "Cannot read file from knowledge base"

**Cauză:** Fișierul nu a fost uplodat corect

**Soluție:**
1. Șterge fișierul din Knowledge
2. Re-upload `GPT_CUSTOM_INSTRUCTIONS.md`
3. Așteaptă procesare completă (✓ verde)

### Problema 2: "Instructions too long"

**Cauză:** Ai copiat fișierul greșit (cel de 24K în loc de 5.8K)

**Soluție:**
Copiază din `GPT_INSTRUCTIONS_SHORT.md` (nu `GPT_CUSTOM_INSTRUCTIONS.md`)

### Problema 3: Raportul nu urmează template-ul

**Cauză:** GPT-ul nu citește knowledge base

**Soluție:**
Adaugă explicit în primul mesaj:
```
Te rog să citești mai întâi fișierul GPT_CUSTOM_INSTRUCTIONS.md
din knowledge base, apoi analizează acest JSON.
```

### Problema 4: Pragurile de interpretare sunt greșite

**Cauză:** GPT inventează praguri în loc să citească din protocol

**Soluție:**
Re-emphasize în instructions:
Adaugă la final în GPT_INSTRUCTIONS_SHORT.md:
```
CRITICAL: Use ONLY the thresholds specified in GPT_CUSTOM_INSTRUCTIONS.md
Do NOT use your general knowledge. ALL numbers must come from the protocol.
```

---

## 📊 Workflow Complet Utilizator → GPT

```
┌─────────────────────────────────────┐
│  1. Google Forms Export             │
│     ↓ CSV cu răspunsuri             │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  2. Aplicație Web                   │
│     - Upload CSV                    │
│     - Procesare locală              │
│     - Download JSON                 │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  3. GPT Custom                      │
│     - Upload JSON                   │
│     - Citește protocol KB           │
│     - Generează raport              │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│  4. Raport Complet                  │
│     - Interpretare profesională     │
│     - Recomandări acționabile       │
│     - Ready to use                  │
└─────────────────────────────────────┘
```

---

## 🎨 Customizări Opționale

### Schimbă tonul raportului

În `GPT_INSTRUCTIONS_SHORT.md`, modifică secțiunea "Report Tone & Style":
```
- Mai tehnic: Adaugă "Use clinical terminology"
- Mai accesibil: Adaugă "Explain all concepts in layman terms"
- Mai scurt: Adaugă "Limit each section to 2-3 paragraphs"
```

### Adaugă limbaje suplimentare

În instructions, adaugă:
```
Generate reports in Romanian by default.
If user requests, can also generate in English, French, etc.
```

### Integrează cu alte teste

Upload mai multe protocoale în Knowledge Base:
- `protocol_BAT.md`
- `protocol_PSS.md`
- `protocol_DASS.md`
- `protocol_OTHER_TEST.md`

---

## 📱 Acces Rapid

### Desktop
```
https://chat.openai.com/g/g-XXXXXXXX-burnout-assessment-interpreter
```

### Mobile
- Deschide ChatGPT app
- Tab "Explore"
- Caută "Burnout Assessment Interpreter"
- SAU deschide link-ul direct în browser mobil

### Sharing cu echipa

**Dacă ai ChatGPT Team:**
1. Publish ca "Team only"
2. Toți membrii echipei au acces
3. Link partajabil în organizație

**Dacă ai ChatGPT Plus individual:**
1. Publish ca "Anyone with link"
2. Share link-ul cu clinicienii
3. Ei nu pot edita, doar folosi

---

## 🔐 Securitate & Privacy

### Date Sensibile

**IMPORTANT:** JSON-urile conțin date medicale!

**Best practices:**
1. ✅ Publish GPT ca **"Only me"** pentru testare
2. ✅ Pentru producție: **"Anyone with link"** (nu public în store)
3. ✅ Instruiește utilizatorii să **anonimizeze** înainte de upload
4. ✅ ChatGPT Plus/Team respectă GDPR - datele nu sunt folosite pentru training

**Anonimizare JSON:**
Înainte de upload în GPT, înlocuiește:
```json
"metadata": {
  "assessment_date": "2025-12-24",
  "participant_id": "ANON_001"  // Nu nume real!
}
```

---

## 📈 Monitorizare Utilizare

ChatGPT îți arată:
- Număr conversații cu GPT-ul tău
- Feedback utilizatori (👍/👎)
- Erori frecvente

**Acces:** GPT dashboard → Stats

---

## ✅ Checklist Final Setup

- [ ] GPT Custom creat
- [ ] Name & Description setate
- [ ] Instructions copiate din `GPT_INSTRUCTIONS_SHORT.md`
- [ ] Knowledge Base: `GPT_CUSTOM_INSTRUCTIONS.md` uplodat
- [ ] Code Interpreter activat
- [ ] Conversation starters adăugate
- [ ] Testat cu JSON real
- [ ] Raportul generat corect
- [ ] Link GPT salvat și partajat
- [ ] Instrucțiuni utilizatori create

---

## 🎉 Success!

**GPT Custom e gata!**

**Link-ul va fi adăugat în aplicația web** la linia 332 din `index.html`:
```html
2. Accesează <a href="LINK-UL-GPT-CUSTOM" target="_blank">GPT Custom</a>
```

**Next:** Testează cu date reale și colectează feedback!

---

**Versiune:** 1.0 GPT Custom Setup
**Data:** Decembrie 2025
**Status:** Ready to Deploy ✅
