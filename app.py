#!/usr/bin/env python3
"""
Frontend Web pentru Burnout Scoring Engine
Aplicație Streamlit simplă pentru utilizatori non-tehnici
"""

import streamlit as st
import pandas as pd
import json
import sys
from pathlib import Path
from io import BytesIO
import zipfile

# Import scorer
sys.path.insert(0, str(Path(__file__).parent))
from score_simple import BurnoutScorer

# Configurare pagină
st.set_page_config(
    page_title="Burnout Scoring Engine",
    page_icon="📊",
    layout="wide"
)

# CSS custom pentru butoane mari și prietenoase
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        height: 60px;
        font-size: 18px;
        font-weight: bold;
        margin: 10px 0;
    }
    .upload-section {
        background-color: #f0f2f6;
        padding: 30px;
        border-radius: 10px;
        margin: 20px 0;
    }
    .success-section {
        background-color: #d4edda;
        padding: 20px;
        border-radius: 10px;
        margin: 20px 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📊 Burnout Scoring Engine")
st.markdown("### Procesare automată a testelor psihologice BAT-33, PSS-14, DASS-21")
st.markdown("---")

# Sidebar cu informații
with st.sidebar:
    st.header("ℹ️ Informații")
    st.markdown("""
    **Ce face aplicația?**
    - Procesează exporturi Google Forms
    - Calculează scoruri BAT, PSS, DASS
    - Generează fișiere pentru interpretare GPT

    **Cum funcționează?**
    1. Încarcă CSV-ul cu răspunsuri
    2. Așteaptă procesarea automată
    3. Descarcă rezultatele

    **Fișiere generate:**
    - `scores.csv` - Toate scorurile
    - `gpt_payload.json` - Pentru GPT
    - ZIP cu date individuale
    """)

    st.markdown("---")
    st.markdown("**Versiune:** 1.0 Simplificată")
    st.markdown("**Status:** Production-ready ✅")

# Inițializare session state
if 'processed' not in st.session_state:
    st.session_state.processed = False
    st.session_state.scores_df = None
    st.session_state.gpt_payload = None
    st.session_state.all_payloads = None
    st.session_state.filename = None

# Secțiune upload
st.markdown('<div class="upload-section">', unsafe_allow_html=True)
st.subheader("📤 Pasul 1: Încarcă fișierul CSV")

uploaded_file = st.file_uploader(
    "Selectează exportul Google Forms (.csv)",
    type=['csv'],
    help="Fișierul trebuie să conțină 68 items (BAT + PSS + DASS)"
)

if uploaded_file is not None:
    st.success(f"✓ Fișier încărcat: {uploaded_file.name}")

    # Buton procesare
    if st.button("🚀 Procesează datele", type="primary"):
        with st.spinner("⏳ Procesare în desfășurare..."):
            try:
                # Salvare temporară
                temp_csv = Path("/tmp/temp_upload.csv")
                temp_csv.write_bytes(uploaded_file.getvalue())

                # Inițializare scorer
                scorer = BurnoutScorer()
                scorer.load_csv(str(temp_csv))

                # Progress bar
                progress_bar = st.progress(0)
                status_text = st.empty()

                # Procesare respondenți
                all_scores = []
                all_payloads = []
                total_respondents = len(scorer.df)

                for idx in range(total_respondents):
                    # Update progress
                    progress = (idx + 1) / total_respondents
                    progress_bar.progress(progress)
                    status_text.text(f"Procesare respondent {idx + 1}/{total_respondents}...")

                    # Scorare
                    result = scorer.score_respondent(idx)

                    # Pentru scores.csv
                    flat_result = {
                        'respondent_index': result['respondent_index'],
                        **{f'BAT_{k}': v for k, v in result['bat_scores'].items()},
                        'BAT_total': result['bat_total'],
                        'PSS_total': result['pss_score'],
                        'DASS_depression': result['dass_scores']['d'],
                        'DASS_depression_severity': result['dass_severities']['d'],
                        'DASS_anxiety': result['dass_scores']['a'],
                        'DASS_anxiety_severity': result['dass_severities']['a'],
                        'DASS_stress': result['dass_scores']['s'],
                        'DASS_stress_severity': result['dass_severities']['s'],
                        'missing_BAT': result['quality']['missing_bat'],
                        'missing_PSS': result['quality']['missing_pss'],
                        'missing_DASS': result['quality']['missing_dass'],
                        'invalid_responses': result['quality']['invalid_responses']
                    }
                    all_scores.append(flat_result)

                    # Pentru GPT payload
                    gpt_payload = {
                        'respondent_index': result['respondent_index'],
                        'metadata': result['metadata'],
                        'scores': {
                            'BAT': {
                                'subscales': result['bat_scores'],
                                'total': result['bat_total']
                            },
                            'PSS': {
                                'total': result['pss_score'],
                                'interpretation': scorer.interpret_pss(result['pss_score'])
                            },
                            'DASS': {
                                'depression': {
                                    'score': result['dass_scores']['d'],
                                    'severity': result['dass_severities']['d']
                                },
                                'anxiety': {
                                    'score': result['dass_scores']['a'],
                                    'severity': result['dass_severities']['a']
                                },
                                'stress': {
                                    'score': result['dass_scores']['s'],
                                    'severity': result['dass_severities']['s']
                                }
                            }
                        },
                        'quality': {
                            'completion_rate': f"{result['quality']['completion_rate']:.1f}%",
                            'data_quality': result['quality']['data_quality']
                        }
                    }
                    all_payloads.append(gpt_payload)

                progress_bar.progress(1.0)
                status_text.text("✓ Procesare completă!")

                # Salvare în session state
                st.session_state.scores_df = pd.DataFrame(all_scores)
                st.session_state.gpt_payload = all_payloads[0] if len(all_payloads) == 1 else all_payloads
                st.session_state.all_payloads = all_payloads
                st.session_state.processed = True
                st.session_state.filename = uploaded_file.name.replace('.csv', '')

                st.success(f"✅ Procesare reușită! {total_respondents} respondenți scorați.")
                st.balloons()

            except Exception as e:
                st.error(f"❌ Eroare la procesare: {str(e)}")
                st.exception(e)

st.markdown('</div>', unsafe_allow_html=True)

# Secțiune descărcare
if st.session_state.processed:
    st.markdown('<div class="success-section">', unsafe_allow_html=True)
    st.subheader("📥 Pasul 2: Descarcă rezultatele")

    # Preview scoruri
    with st.expander("👁️ Previzualizare scoruri", expanded=False):
        st.dataframe(st.session_state.scores_df, use_container_width=True)

        # Statistici sumare
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Respondenți", len(st.session_state.scores_df))
        with col2:
            avg_bat = st.session_state.scores_df['BAT_total'].mean()
            st.metric("BAT mediu", f"{avg_bat:.2f}")
        with col3:
            avg_pss = st.session_state.scores_df['PSS_total'].mean()
            st.metric("PSS mediu", f"{avg_pss:.1f}")

    # Butoane download
    st.markdown("### Fișiere disponibile pentru descărcare:")

    col1, col2, col3 = st.columns(3)

    # 1. scores.csv
    with col1:
        csv_buffer = BytesIO()
        st.session_state.scores_df.to_csv(csv_buffer, index=False, encoding='utf-8-sig')
        csv_buffer.seek(0)

        st.download_button(
            label="📊 Descarcă scores.csv",
            data=csv_buffer,
            file_name=f"{st.session_state.filename}_scores.csv",
            mime="text/csv",
            help="Toate scorurile în format Excel-compatibil"
        )

    # 2. gpt_payload.json
    with col2:
        json_str = json.dumps(st.session_state.gpt_payload, indent=2, ensure_ascii=False)

        st.download_button(
            label="🤖 Descarcă GPT payload",
            data=json_str,
            file_name=f"{st.session_state.filename}_gpt_payload.json",
            mime="application/json",
            help="JSON structurat pentru interpretare GPT"
        )

    # 3. ZIP cu toate payload-urile individuale
    with col3:
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for idx, payload in enumerate(st.session_state.all_payloads):
                json_str = json.dumps(payload, indent=2, ensure_ascii=False)
                zipf.writestr(f"respondent_{idx}_payload.json", json_str)

        zip_buffer.seek(0)

        st.download_button(
            label="📦 Descarcă ZIP complet",
            data=zip_buffer,
            file_name=f"{st.session_state.filename}_all_payloads.zip",
            mime="application/zip",
            help="Toate payload-urile individuale într-un arhivă ZIP"
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # Instrucțiuni pentru GPT
    with st.expander("📖 Cum folosesc GPT payload?"):
        st.markdown("""
        ### Pași pentru interpretare cu GPT:

        1. **Descarcă** `gpt_payload.json`
        2. **Deschide** fișierul și copiază conținutul
        3. **Mergi** la ChatGPT sau Claude
        4. **Folosește** acest prompt:

        ```
        Analizează următoarele date de evaluare psihologică și oferă o interpretare comprehensivă:

        [LIPEȘTE JSON AICI]

        Te rog să incluzi:
        1. Evaluare globală risc burnout
        2. Analiza fiecărui instrument (BAT, PSS, DASS)
        3. Integrarea constatărilor
        4. Recomandări practice
        ```

        5. **Primești** raportul generat de AI
        """)

    # Buton reset
    st.markdown("---")
    if st.button("🔄 Procesează alt fișier"):
        st.session_state.processed = False
        st.session_state.scores_df = None
        st.session_state.gpt_payload = None
        st.session_state.all_payloads = None
        st.session_state.filename = None
        st.rerun()

else:
    # Mesaj când nu există date procesate
    st.info("👆 Încarcă un fișier CSV pentru a începe procesarea")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <small>
    Burnout Scoring Engine v1.0 |
    Scorare deterministă 100% reproductibilă |
    BAT-33 • PSS-14 • DASS-21
    </small>
</div>
""", unsafe_allow_html=True)
