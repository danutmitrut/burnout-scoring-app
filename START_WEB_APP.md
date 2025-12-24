# 🌐 Start Aplicație Web - 3 Pași Simpli

## Pentru Utilizatori Non-Tehnici

### 1️⃣ Instalare (doar prima dată)

Deschide **Terminal** și scrie:

```bash
cd burnout-scoring-app
pip install -r requirements.txt
```

Așteaptă 1-2 minute până se termină instalarea.

---

### 2️⃣ Pornire Aplicație

În **Terminal**, scrie:

```bash
streamlit run app.py
```

Se va deschide automat în **browser** la adresa:
```
http://localhost:8501
```

---

### 3️⃣ Folosire

În browser vei vedea interfața aplicației:

#### A. Încarcă fișierul
1. Click pe **"Browse files"**
2. Selectează CSV-ul cu răspunsuri (din Google Forms)
3. Așteaptă confirmarea: "✓ Fișier încărcat"

#### B. Procesează
1. Click pe butonul mare **"🚀 Procesează datele"**
2. Așteaptă 2-3 secunde (vezi bara de progres)
3. Apare mesajul: "✅ Procesare reușită!"

#### C. Descarcă rezultatele
Apar 3 butoane de download:

| Buton | Ce conține | Pentru ce |
|-------|------------|-----------|
| **📊 Descarcă scores.csv** | Toate scorurile | Deschide în Excel/Numbers |
| **🤖 Descarcă GPT payload** | JSON pentru 1 persoană | Copy-paste în ChatGPT |
| **📦 Descarcă ZIP complet** | JSON-uri pentru toți | Procesare individuală |

---

## ✅ Gata!

Atât de simplu. Nu mai trebuie să știi cod sau sintaxă Python.

---

## 🛑 Oprire Aplicație

Când ai terminat:
1. Mergi în **Terminal**
2. Apasă **Ctrl+C**
3. Sau închide Terminal-ul

---

## 🆘 Ajutor Rapid

### Aplicația nu pornește?

**Verifică că ai instalat corect:**
```bash
pip list | grep streamlit
```

Ar trebui să vezi: `streamlit  1.28.0` (sau mai nou)

**Dacă nu apare, reinstalează:**
```bash
pip install streamlit
```

### Browser-ul nu se deschide automat?

Deschide manual în browser:
```
http://localhost:8501
```

### Eroare la upload CSV?

Verifică că fișierul CSV:
- ✅ Are 68 coloane cu items (între paranteze pătrate `[...]`)
- ✅ Răspunsurile sunt în română
- ✅ E exportat corect din Google Forms

---

## 📖 Documentație Completă

Pentru detalii tehnice, vezi:
- **[WEB_APP_GUIDE.md](WEB_APP_GUIDE.md)** - Ghid complet aplicație web
- **[README.md](README.md)** - Documentație generală proiect

---

**Versiune:** 1.0 Web
**Data:** Decembrie 2025
**Status:** Gata de folosit ✅
