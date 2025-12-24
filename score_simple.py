#!/usr/bin/env python3
"""
Burnout Scoring Engine - Versiune Simplificată
Scorare directă BAT-33, PSS-14, DASS-21 din Google Forms CSV
Fără fuzzy matching - folosește poziții fixe și configurație din JSON
"""

import pandas as pd
import numpy as np
import json
import sys
import argparse
from pathlib import Path
from datetime import datetime


class BurnoutScorer:
    """Motor de scorare simplificat pentru evaluări burnout"""

    def __init__(self, config_path='scoring_config.json'):
        """Încarcă configurația de scorare"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)

        print("✓ Configurație scorare încărcată:")
        print(f"  - BAT: {self.config['BAT']['total_items']} items, {len(self.config['BAT']['subscales'])} subscale")
        print(f"  - PSS: {self.config['PSS']['total_items']} items, {len(self.config['PSS']['reverse_items'])} reverse")
        print(f"  - DASS: {self.config['DASS']['total_items']} items")

    def load_csv(self, filepath):
        """Încarcă CSV-ul de la Google Forms"""
        try:
            self.df = pd.read_csv(filepath, encoding='utf-8')
        except UnicodeDecodeError:
            self.df = pd.read_csv(filepath, encoding='latin-1')

        print(f"\n✓ CSV încărcat: {len(self.df)} respondent(i), {len(self.df.columns)} coloane")

        # Identificăm coloanele cu items (cele cu paranteze pătrate)
        self.item_columns = []
        for i, col in enumerate(self.df.columns):
            if '[' in col and ']' in col:
                self.item_columns.append(i)

        print(f"  - Coloane items găsite: {len(self.item_columns)}")

        if len(self.item_columns) != 68:
            print(f"  ⚠️ ATENȚIE: Așteptam 68 coloane items, am găsit {len(self.item_columns)}")

        # Definim structura fixă
        self.bat_columns = self.item_columns[0:33]   # Primele 33
        self.pss_columns = self.item_columns[33:47]  # Următoarele 14
        self.dass_columns = self.item_columns[47:68] # Ultimele 21

        print(f"  - BAT: coloane {self.bat_columns[0]}-{self.bat_columns[-1]}")
        print(f"  - PSS: coloane {self.pss_columns[0]}-{self.pss_columns[-1]}")
        print(f"  - DASS: coloane {self.dass_columns[0]}-{self.dass_columns[-1]}")

    def convert_response(self, value, test_type):
        """Convertește răspunsul text în numeric"""
        if pd.isna(value) or str(value).strip() == '':
            return None, True  # Missing = valid

        text = str(value).strip().lower()

        # BAT: 1-5
        if test_type == 'BAT':
            bat_scale = {
                'niciodată': 1, 'niciodata': 1,
                'rar': 2,
                'uneori': 3,
                'des': 4,
                'întotdeauna': 5, 'intotdeauna': 5
            }
            for key, val in bat_scale.items():
                if key in text:
                    return float(val), True
            return None, False  # Invalid

        # PSS: 0-4
        elif test_type == 'PSS':
            pss_scale = {
                'niciodată': 0, 'niciodata': 0,
                'rareori': 1,
                'uneori': 2,
                'adesea': 3,
                'foarte des': 4
            }
            for key, val in pss_scale.items():
                if key in text:
                    return float(val), True
            return None, False

        # DASS: 0-3
        elif test_type == 'DASS':
            dass_prefixes = [
                ('nu mi se potrivește deloc', 0),
                ('nu mi se potriveste deloc', 0),
                ('mi se potrivește doar', 1),
                ('mi se potriveste doar', 1),
                ('mi se potrivește destul de mult', 2),
                ('mi se potriveste destul de mult', 2),
                ('mi se potrivește foarte mult', 3),
                ('mi se potriveste foarte mult', 3)
            ]
            for prefix, val in dass_prefixes:
                if text.startswith(prefix):
                    return float(val), True
            return None, False

        return None, False

    def reverse_score(self, value):
        """Aplică reverse scoring pentru PSS (0-4 -> 4-0)"""
        if value is None:
            return None
        return 4.0 - value

    def score_respondent(self, row_idx):
        """Scorează un singur respondent"""
        row = self.df.iloc[row_idx]

        result = {
            'respondent_index': row_idx,
            'bat_scores': {},
            'pss_score': None,
            'dass_scores': {},
            'quality': {
                'missing_bat': 0,
                'missing_pss': 0,
                'missing_dass': 0,
                'invalid_total': 0
            }
        }

        # === SCORARE BAT ===
        bat_values = []
        for col_idx in self.bat_columns:
            value, is_valid = self.convert_response(row.iloc[col_idx], 'BAT')
            bat_values.append(value)
            if value is None:
                if is_valid:
                    result['quality']['missing_bat'] += 1
                else:
                    result['quality']['invalid_total'] += 1

        # Calculăm subscalele BAT
        for subscale, positions in self.config['BAT']['subscales'].items():
            subscale_values = [bat_values[pos] for pos in positions if bat_values[pos] is not None]
            if subscale_values:
                result['bat_scores'][subscale] = round(np.mean(subscale_values), 2)
            else:
                result['bat_scores'][subscale] = None

        # BAT total
        all_bat_values = [v for v in bat_values if v is not None]
        if all_bat_values:
            result['bat_scores']['total'] = round(np.mean(all_bat_values), 2)
        else:
            result['bat_scores']['total'] = None

        # === SCORARE PSS ===
        pss_values = []
        for i, col_idx in enumerate(self.pss_columns):
            value, is_valid = self.convert_response(row.iloc[col_idx], 'PSS')

            # Aplicăm reverse dacă e cazul
            if value is not None and i in self.config['PSS']['reverse_items']:
                value = self.reverse_score(value)

            pss_values.append(value)

            if value is None:
                if is_valid:
                    result['quality']['missing_pss'] += 1
                else:
                    result['quality']['invalid_total'] += 1

        # PSS total (sumă)
        valid_pss = [v for v in pss_values if v is not None]
        if valid_pss:
            result['pss_score'] = round(sum(valid_pss), 0)
        else:
            result['pss_score'] = None

        # === SCORARE DASS ===
        dass_values = []
        for col_idx in self.dass_columns:
            value, is_valid = self.convert_response(row.iloc[col_idx], 'DASS')
            dass_values.append(value)
            if value is None:
                if is_valid:
                    result['quality']['missing_dass'] += 1
                else:
                    result['quality']['invalid_total'] += 1

        # Calculăm subscalele DASS (x2 pentru normare DASS-21)
        for subscale, positions in self.config['DASS']['subscales'].items():
            subscale_values = [dass_values[pos] for pos in positions if dass_values[pos] is not None]
            if subscale_values:
                score = sum(subscale_values) * 2  # Dublăm pentru normare DASS-21
                result['dass_scores'][subscale] = round(score, 0)

                # Adăugăm și severity
                severity = self.get_dass_severity(score, subscale)
                result['dass_scores'][f'{subscale}_severity'] = severity
            else:
                result['dass_scores'][subscale] = None
                result['dass_scores'][f'{subscale}_severity'] = None

        return result

    def get_dass_severity(self, score, subscale):
        """Determină categoria de severitate DASS"""
        if subscale == 'd':  # Depression
            if score <= 9: return 'Normal'
            elif score <= 13: return 'Mild'
            elif score <= 20: return 'Moderate'
            elif score <= 27: return 'Severe'
            else: return 'Extremely Severe'

        elif subscale == 'a':  # Anxiety
            if score <= 7: return 'Normal'
            elif score <= 9: return 'Mild'
            elif score <= 14: return 'Moderate'
            elif score <= 19: return 'Severe'
            else: return 'Extremely Severe'

        elif subscale == 's':  # Stress
            if score <= 14: return 'Normal'
            elif score <= 18: return 'Mild'
            elif score <= 25: return 'Moderate'
            elif score <= 33: return 'Severe'
            else: return 'Extremely Severe'

        return 'Unknown'

    def score_all(self):
        """Scorează toți respondenții"""
        results = []

        print(f"\n🔢 Scorare în curs...")
        for idx in range(len(self.df)):
            result = self.score_respondent(idx)
            results.append(result)
            if (idx + 1) % 10 == 0:
                print(f"  Procesat: {idx + 1}/{len(self.df)}")

        print(f"✓ Scorare completă: {len(results)} respondenți")

        return results

    def results_to_dataframe(self, results):
        """Convertește rezultatele în DataFrame pentru export"""
        rows = []

        for r in results:
            row = {
                'respondent_index': r['respondent_index'],
                # BAT
                'BAT_epz': r['bat_scores'].get('epz'),
                'BAT_dm': r['bat_scores'].get('dm'),
                'BAT_acc': r['bat_scores'].get('acc'),
                'BAT_ace': r['bat_scores'].get('ace'),
                'BAT_ss_dp': r['bat_scores'].get('ss_dp'),
                'BAT_ss_sp': r['bat_scores'].get('ss_sp'),
                'BAT_total': r['bat_scores'].get('total'),
                # PSS
                'PSS_total': r['pss_score'],
                # DASS
                'DASS_depression': r['dass_scores'].get('d'),
                'DASS_depression_severity': r['dass_scores'].get('d_severity'),
                'DASS_anxiety': r['dass_scores'].get('a'),
                'DASS_anxiety_severity': r['dass_scores'].get('a_severity'),
                'DASS_stress': r['dass_scores'].get('s'),
                'DASS_stress_severity': r['dass_scores'].get('s_severity'),
                # Quality
                'missing_BAT': r['quality']['missing_bat'],
                'missing_PSS': r['quality']['missing_pss'],
                'missing_DASS': r['quality']['missing_dass'],
                'invalid_responses': r['quality']['invalid_total']
            }
            rows.append(row)

        return pd.DataFrame(rows)

    def generate_gpt_payload(self, results, output_path='gpt_payload.json'):
        """Generează payload pentru GPT"""
        payloads = []

        for result in results:
            idx = result['respondent_index']
            row = self.df.iloc[idx]

            # Extragem metadata
            metadata = {}
            for i, col in enumerate(self.df.columns):
                if i not in self.item_columns:  # Nu e item column
                    metadata[col] = row.iloc[i] if not pd.isna(row.iloc[i]) else None

            # Construim payload
            payload = {
                'respondent_index': idx,
                'metadata': metadata,
                'scores': {
                    'BAT': {
                        'subscales': {
                            'epz_exhaustion': result['bat_scores'].get('epz'),
                            'dm_mental_distance': result['bat_scores'].get('dm'),
                            'acc_cognitive_impairment': result['bat_scores'].get('acc'),
                            'ace_emotional_impairment': result['bat_scores'].get('ace'),
                            'ss_dp_psychological_distress': result['bat_scores'].get('ss_dp'),
                            'ss_sp_psychosomatic_complaints': result['bat_scores'].get('ss_sp')
                        },
                        'total': result['bat_scores'].get('total'),
                        'scale': '1.0-5.0 (mean scores)'
                    },
                    'PSS': {
                        'total': result['pss_score'],
                        'scale': '0-56 (sum with reversal)',
                        'interpretation': self.interpret_pss(result['pss_score'])
                    },
                    'DASS': {
                        'depression': {
                            'score': result['dass_scores'].get('d'),
                            'severity': result['dass_scores'].get('d_severity')
                        },
                        'anxiety': {
                            'score': result['dass_scores'].get('a'),
                            'severity': result['dass_scores'].get('a_severity')
                        },
                        'stress': {
                            'score': result['dass_scores'].get('s'),
                            'severity': result['dass_scores'].get('s_severity')
                        },
                        'note': 'DASS-21 scores doubled to match DASS-42 norms'
                    }
                },
                'quality': {
                    'missing_items': result['quality'],
                    'completion_rate': self.calculate_completion(result),
                    'data_quality': self.assess_quality(result)
                },
                'generated_at': datetime.now().isoformat()
            }

            payloads.append(payload)

        # Salvăm (convertim numpy types în Python native)
        def convert_types(obj):
            if isinstance(obj, (np.integer, np.int64)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64)):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert_types(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_types(item) for item in obj]
            return obj

        payloads_clean = convert_types(payloads)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(payloads_clean, f, indent=2, ensure_ascii=False)

        print(f"✓ GPT payload generat: {output_path}")
        return payloads

    def interpret_pss(self, score):
        """Interpretare PSS"""
        if score is None:
            return None
        if score <= 13:
            return 'Low stress'
        elif score <= 26:
            return 'Moderate stress'
        elif score <= 40:
            return 'High stress'
        else:
            return 'Very high stress'

    def calculate_completion(self, result):
        """Calculează rata de completare"""
        total_items = 68
        missing = (result['quality']['missing_bat'] +
                  result['quality']['missing_pss'] +
                  result['quality']['missing_dass'])
        invalid = result['quality']['invalid_total']

        completed = total_items - missing - invalid
        return f"{(completed/total_items)*100:.1f}%"

    def assess_quality(self, result):
        """Evaluează calitatea datelor"""
        missing_total = (result['quality']['missing_bat'] +
                        result['quality']['missing_pss'] +
                        result['quality']['missing_dass'])
        invalid = result['quality']['invalid_total']

        if missing_total == 0 and invalid == 0:
            return 'high'
        elif missing_total <= 5 and invalid <= 2:
            return 'medium'
        else:
            return 'low'


def main():
    parser = argparse.ArgumentParser(
        description='Burnout Scoring Engine - Versiune Simplificată',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--input', '-i', required=True, help='CSV de la Google Forms')
    parser.add_argument('--config', '-c', default='scoring_config.json', help='Fișier configurație scorare')
    parser.add_argument('--output', '-o', default='.', help='Director output')

    args = parser.parse_args()

    print("=" * 70)
    print("🔥 BURNOUT SCORING ENGINE - Versiune Simplificată")
    print("=" * 70)
    print(f"\nInput: {args.input}")
    print(f"Config: {args.config}")
    print(f"Output: {args.output}/\n")

    # Verificări
    if not Path(args.input).exists():
        print(f"❌ Fișier input nu există: {args.input}")
        sys.exit(1)

    if not Path(args.config).exists():
        print(f"❌ Fișier config nu există: {args.config}")
        sys.exit(1)

    # Creăm scorer
    scorer = BurnoutScorer(args.config)

    # Încărcăm CSV
    scorer.load_csv(args.input)

    # Scorăm
    results = scorer.score_all()

    # Exportăm CSV cu scoruri
    scores_df = scorer.results_to_dataframe(results)
    scores_path = Path(args.output) / 'scores.csv'
    scores_df.to_csv(scores_path, index=False, encoding='utf-8')
    print(f"\n✓ Scoruri exportate: {scores_path}")

    # Generăm payload GPT
    payload_path = Path(args.output) / 'gpt_payload.json'
    scorer.generate_gpt_payload(results, payload_path)

    # Statistici finale
    print("\n" + "=" * 70)
    print("✅ SCORARE COMPLETĂ")
    print("=" * 70)
    print(f"\nFișiere generate:")
    print(f"  1. {scores_path}")
    print(f"  2. {payload_path}")
    print(f"\n📊 Respondenți procesați: {len(results)}")
    print()


if __name__ == '__main__':
    main()
