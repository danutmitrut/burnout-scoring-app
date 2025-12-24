"""
Payload Generator - Create JSON payloads for GPT analysis
Generates structured data ready to paste into GPT for interpretation
"""

import json
from typing import Dict, List
import pandas as pd
from datetime import datetime


class PayloadGenerator:
    """Generate GPT-ready JSON payloads from scored data"""

    def __init__(self, input_df: pd.DataFrame, scores_df: pd.DataFrame,
                 column_mapping: Dict[str, str], etalon_items: Dict,
                 meta_columns: List[str]):
        """
        Initialize payload generator

        Args:
            input_df: Original input DataFrame with responses
            scores_df: Calculated scores DataFrame
            column_mapping: Dict mapping column names to item codes
            etalon_items: Dict of {item_code: EtalonItem}
            meta_columns: List of metadata column names
        """
        self.input_df = input_df
        self.scores_df = scores_df
        self.column_mapping = column_mapping
        self.etalon_items = etalon_items
        self.meta_columns = meta_columns

    def generate_all(self) -> List[Dict]:
        """Generate payloads for all respondents"""
        payloads = []

        for idx in range(len(self.input_df)):
            payload = self.generate_single(idx)
            payloads.append(payload)

        return payloads

    def generate_single(self, respondent_idx: int) -> Dict:
        """
        Generate payload for single respondent

        Returns:
            Dict ready for JSON serialization and GPT input
        """
        # Get input row and score row
        input_row = self.input_df.iloc[respondent_idx]
        score_row = self.scores_df[self.scores_df['respondent_index'] == respondent_idx].iloc[0]

        # Extract metadata
        metadata = {}
        for col in self.meta_columns:
            value = input_row.get(col)
            # Clean up pandas NaN
            if pd.isna(value):
                value = None
            metadata[col] = value

        # Extract respondent ID (from unique code or username)
        respondent_id = self._extract_respondent_id(metadata)

        # Build scores section
        scores = {
            'BAT': {
                'subscales': {
                    'epz_exhaustion': self._format_score(score_row['BAT_epz']),
                    'dm_mental_distance': self._format_score(score_row['BAT_dm']),
                    'acc_cognitive_impairment': self._format_score(score_row['BAT_acc']),
                    'ace_emotional_impairment': self._format_score(score_row['BAT_ace']),
                    'pd_psychological_distress': self._format_score(score_row['BAT_pd']),
                    'ps_psychosomatic_complaints': self._format_score(score_row['BAT_ps'])
                },
                'total': self._format_score(score_row['BAT_total']),
                'scale_range': '1.0 - 5.0 (mean scores)',
                'interpretation_guide': 'Higher scores indicate greater burnout risk'
            },
            'PSS': {
                'total': self._format_score(score_row['PSS_total']),
                'scale_range': '0 - 56 (sum)',
                'interpretation_guide': {
                    '0-13': 'Low perceived stress',
                    '14-26': 'Moderate perceived stress',
                    '27-40': 'High perceived stress',
                    '41-56': 'Very high perceived stress'
                }
            },
            'DASS': {
                'subscales': {
                    'depression': {
                        'score': self._format_score(score_row['DASS_depression']),
                        'severity': score_row['DASS_depression_severity']
                    },
                    'anxiety': {
                        'score': self._format_score(score_row['DASS_anxiety']),
                        'severity': score_row['DASS_anxiety_severity']
                    },
                    'stress': {
                        'score': self._format_score(score_row['DASS_stress']),
                        'severity': score_row['DASS_stress_severity']
                    }
                },
                'scale_note': 'DASS-21 scores doubled to match DASS-42 norms',
                'interpretation_guide': {
                    'depression': 'Normal: 0-9, Mild: 10-13, Moderate: 14-20, Severe: 21-27, Extremely Severe: 28+',
                    'anxiety': 'Normal: 0-7, Mild: 8-9, Moderate: 10-14, Severe: 15-19, Extremely Severe: 20+',
                    'stress': 'Normal: 0-14, Mild: 15-18, Moderate: 19-25, Severe: 26-33, Extremely Severe: 34+'
                }
            }
        }

        # Build raw responses section (organized by test)
        raw_responses = self._build_raw_responses(input_row)

        # Build quality flags
        quality_flags = {
            'missing_items': {
                'BAT': int(score_row['missing_BAT']),
                'PSS': int(score_row['missing_PSS']),
                'DASS': int(score_row['missing_DASS']),
                'total': int(score_row['missing_BAT'] + score_row['missing_PSS'] + score_row['missing_DASS'])
            },
            'invalid_responses': int(score_row['invalid_responses']),
            'completion_rate': self._calculate_completion_rate(score_row),
            'data_quality': self._assess_data_quality(score_row)
        }

        # Build complete payload
        payload = {
            'respondent_id': respondent_id,
            'assessment_date': metadata.get('Timestamp'),
            'metadata': metadata,
            'scores': scores,
            'raw_responses': raw_responses,
            'quality_flags': quality_flags,
            'generation_info': {
                'engine_version': '1.0',
                'generated_at': datetime.now().isoformat(),
                'scoring_method': 'deterministic'
            },
            'gpt_instructions': {
                'task': 'Provide a comprehensive psychological assessment interpretation',
                'focus_areas': [
                    'Burnout risk level and primary dimensions (BAT)',
                    'Perceived stress and coping capacity (PSS)',
                    'Emotional distress profile (DASS)',
                    'Integration of findings across instruments',
                    'Practical recommendations for intervention'
                ],
                'constraints': [
                    'This is NOT a clinical diagnosis',
                    'Consider cultural and occupational context',
                    'Acknowledge any data quality limitations',
                    'Use person-first, non-stigmatizing language'
                ]
            }
        }

        return payload

    def _extract_respondent_id(self, metadata: Dict) -> str:
        """Extract unique respondent identifier"""
        # Try COD UNIC first
        for key in metadata:
            if 'cod' in key.lower() and 'unic' in key.lower():
                value = metadata[key]
                if value and not pd.isna(value):
                    return str(value)

        # Fallback to username
        if 'Username' in metadata:
            return str(metadata['Username'])

        # Fallback to timestamp
        if 'Timestamp' in metadata:
            return f"resp_{metadata['Timestamp']}"

        return "unknown"

    def _format_score(self, score) -> any:
        """Format score for JSON (handle None, round floats)"""
        if pd.isna(score) or score is None:
            return None
        return round(float(score), 2)

    def _build_raw_responses(self, input_row: pd.Series) -> Dict:
        """Build organized raw responses by test and subscale"""
        responses = {
            'BAT': {},
            'PSS': {},
            'DASS': {}
        }

        for column, item_code in self.column_mapping.items():
            item = self.etalon_items.get(item_code)
            if not item:
                continue

            response_value = input_row.get(column)

            # Organize by test and subscale
            test_type = item.test_type
            if test_type == 'BAT':
                subscale = item.subscale
                if subscale not in responses['BAT']:
                    responses['BAT'][subscale] = []
                responses['BAT'][subscale].append({
                    'code': item_code,
                    'text': item.item_text,
                    'response': response_value
                })

            elif test_type == 'PSS':
                if 'items' not in responses['PSS']:
                    responses['PSS']['items'] = []
                responses['PSS']['items'].append({
                    'code': item_code,
                    'text': item.item_text,
                    'response': response_value,
                    'reversed': item.reverse_flag
                })

            elif test_type == 'DASS':
                subscale = item.subscale
                if subscale not in responses['DASS']:
                    responses['DASS'][subscale] = []
                responses['DASS'][subscale].append({
                    'code': item_code,
                    'text': item.item_text,
                    'response': response_value
                })

        return responses

    def _calculate_completion_rate(self, score_row: pd.Series) -> str:
        """Calculate overall completion rate"""
        total_items = 68  # 33 BAT + 14 PSS + 21 DASS
        missing = score_row['missing_BAT'] + score_row['missing_PSS'] + score_row['missing_DASS']
        invalid = score_row['invalid_responses']

        completed = total_items - missing - invalid
        rate = (completed / total_items) * 100

        return f"{rate:.1f}%"

    def _assess_data_quality(self, score_row: pd.Series) -> str:
        """Assess overall data quality flag"""
        missing_total = score_row['missing_BAT'] + score_row['missing_PSS'] + score_row['missing_DASS']
        invalid = score_row['invalid_responses']

        if missing_total == 0 and invalid == 0:
            return 'high'
        elif missing_total <= 5 and invalid <= 2:
            return 'medium'
        else:
            return 'low'

    def export_json(self, output_path: str = "gpt_payload.json"):
        """Export all payloads to JSON file"""
        payloads = self.generate_all()

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(payloads, f, indent=2, ensure_ascii=False)

        print(f"\n✓ GPT payload exported to: {output_path}")
        print(f"  {len(payloads)} respondent(s) ready for analysis")

    def export_single_payloads(self, output_dir: str = "payloads"):
        """Export individual JSON files for each respondent"""
        import os
        os.makedirs(output_dir, exist_ok=True)

        payloads = self.generate_all()

        for payload in payloads:
            respondent_id = payload['respondent_id']
            # Sanitize filename
            filename = f"{respondent_id}.json".replace('/', '_').replace('\\', '_')
            filepath = os.path.join(output_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Individual payloads exported to: {output_dir}/")
        print(f"  {len(payloads)} JSON file(s) created")
