"""
Scorer - Calculate test scores with deterministic algorithms
Implements scoring for BAT-33, PSS-14, and DASS-21
"""

from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from dataclasses import dataclass


@dataclass
class ScoreResult:
    """Represents calculated scores for one respondent"""
    # BAT scores (means on 1-5 scale)
    bat_epz: Optional[float] = None
    bat_dm: Optional[float] = None
    bat_acc: Optional[float] = None
    bat_ace: Optional[float] = None
    bat_pd: Optional[float] = None
    bat_ps: Optional[float] = None
    bat_total: Optional[float] = None

    # PSS score (sum on 0-56 scale)
    pss_total: Optional[float] = None

    # DASS scores (sums × 2 for DASS-21 to match DASS-42 norms)
    dass_depression: Optional[float] = None
    dass_anxiety: Optional[float] = None
    dass_stress: Optional[float] = None

    # DASS severity categories
    dass_depression_severity: Optional[str] = None
    dass_anxiety_severity: Optional[str] = None
    dass_stress_severity: Optional[str] = None

    # Quality metrics
    missing_bat: int = 0
    missing_pss: int = 0
    missing_dass: int = 0
    invalid_responses: int = 0


class Scorer:
    """Calculate psychological test scores"""

    # DASS-21 severity cutoffs (for doubled scores)
    DASS_DEPRESSION_CUTOFFS = [(0, 9, 'Normal'), (10, 13, 'Mild'), (14, 20, 'Moderate'),
                                 (21, 27, 'Severe'), (28, float('inf'), 'Extremely Severe')]
    DASS_ANXIETY_CUTOFFS = [(0, 7, 'Normal'), (8, 9, 'Mild'), (10, 14, 'Moderate'),
                             (15, 19, 'Severe'), (20, float('inf'), 'Extremely Severe')]
    DASS_STRESS_CUTOFFS = [(0, 14, 'Normal'), (15, 18, 'Mild'), (19, 25, 'Moderate'),
                            (26, 33, 'Severe'), (34, float('inf'), 'Extremely Severe')]

    def __init__(self, etalon_items: Dict):
        """
        Initialize scorer with etalon item registry

        Args:
            etalon_items: Dict of {item_code: EtalonItem}
        """
        self.etalon_items = etalon_items
        self._build_item_groups()

    def _build_item_groups(self):
        """Group items by test and subscale for scoring"""
        self.bat_subscales = {
            'epz': [],
            'dm': [],
            'acc': [],
            'ace': [],
            'pd': [],
            'ps': []
        }

        self.pss_items = []

        self.dass_subscales = {
            'd': [],  # depression
            'a': [],  # anxiety
            's': []   # stress
        }

        for code, item in self.etalon_items.items():
            if item.test_type == 'BAT':
                if item.subscale in self.bat_subscales:
                    self.bat_subscales[item.subscale].append(code)

            elif item.test_type == 'PSS':
                self.pss_items.append(code)

            elif item.test_type == 'DASS':
                if item.subscale in self.dass_subscales:
                    self.dass_subscales[item.subscale].append(code)

        print(f"\n📊 Scoring groups initialized:")
        print(f"  BAT subscales: {', '.join(f'{k}={len(v)}' for k, v in self.bat_subscales.items())}")
        print(f"  PSS items: {len(self.pss_items)}")
        print(f"  DASS subscales: {', '.join(f'{k}={len(v)}' for k, v in self.dass_subscales.items())}")

    def score_respondent(self, converted_values: Dict[str, Optional[float]],
                         invalid_count: int) -> ScoreResult:
        """
        Calculate all scores for one respondent

        Args:
            converted_values: Dict of {item_code: numeric_value}
            invalid_count: Number of invalid responses detected

        Returns:
            ScoreResult with all calculated scores and quality metrics
        """
        result = ScoreResult()
        result.invalid_responses = invalid_count

        # Score BAT subscales
        for subscale, item_codes in self.bat_subscales.items():
            values = [converted_values.get(code) for code in item_codes]
            mean_score, missing = self._calculate_mean(values)

            setattr(result, f'bat_{subscale}', mean_score)
            result.missing_bat += missing

        # BAT total (mean of all 33 items)
        all_bat_items = [code for items in self.bat_subscales.values() for code in items]
        all_bat_values = [converted_values.get(code) for code in all_bat_items]
        result.bat_total, _ = self._calculate_mean(all_bat_values)

        # Score PSS (sum of all items)
        pss_values = [converted_values.get(code) for code in self.pss_items]
        result.pss_total, result.missing_pss = self._calculate_sum(pss_values)

        # Score DASS subscales (sum × 2)
        dass_subscale_names = {
            'd': 'depression',
            'a': 'anxiety',
            's': 'stress'
        }

        for subscale_code, subscale_name in dass_subscale_names.items():
            item_codes = self.dass_subscales[subscale_code]
            values = [converted_values.get(code) for code in item_codes]
            sum_score, missing = self._calculate_sum(values)

            result.missing_dass += missing

            # DASS-21: Multiply by 2 to align with DASS-42 norms
            if sum_score is not None:
                doubled_score = sum_score * 2
                setattr(result, f'dass_{subscale_name}', doubled_score)

                # Assign severity category
                severity = self._get_dass_severity(doubled_score, subscale_name)
                setattr(result, f'dass_{subscale_name}_severity', severity)

        return result

    def _calculate_mean(self, values: List[Optional[float]]) -> tuple[Optional[float], int]:
        """
        Calculate mean of non-missing values

        Returns:
            (mean, missing_count)
        """
        valid_values = [v for v in values if v is not None]
        missing_count = len(values) - len(valid_values)

        if not valid_values:
            return None, missing_count

        return np.mean(valid_values), missing_count

    def _calculate_sum(self, values: List[Optional[float]]) -> tuple[Optional[float], int]:
        """
        Calculate sum of non-missing values

        Returns:
            (sum, missing_count)
        """
        valid_values = [v for v in values if v is not None]
        missing_count = len(values) - len(valid_values)

        if not valid_values:
            return None, missing_count

        return np.sum(valid_values), missing_count

    def _get_dass_severity(self, score: float, subscale: str) -> str:
        """Determine DASS severity category based on score"""
        if subscale == 'depression':
            cutoffs = self.DASS_DEPRESSION_CUTOFFS
        elif subscale == 'anxiety':
            cutoffs = self.DASS_ANXIETY_CUTOFFS
        elif subscale == 'stress':
            cutoffs = self.DASS_STRESS_CUTOFFS
        else:
            return 'Unknown'

        for min_val, max_val, category in cutoffs:
            if min_val <= score <= max_val:
                return category

        return 'Unknown'

    def score_all_respondents(self, df: pd.DataFrame, column_mapping: Dict[str, str],
                              converter) -> pd.DataFrame:
        """
        Score all respondents in dataset

        Args:
            df: Input DataFrame with responses
            column_mapping: Dict mapping column names to item codes
            converter: ResponseConverter instance

        Returns:
            DataFrame with scores for each respondent
        """
        results = []

        for idx, row in df.iterrows():
            # Convert row responses
            row_data = row.to_dict()
            conversion_result = converter.convert_row(row_data, column_mapping, self.etalon_items)

            # Calculate scores
            score_result = self.score_respondent(
                conversion_result['values'],
                conversion_result['invalid_count']
            )

            # Build result row
            result_row = {
                'respondent_index': idx,
                # BAT scores
                'BAT_epz': score_result.bat_epz,
                'BAT_dm': score_result.bat_dm,
                'BAT_acc': score_result.bat_acc,
                'BAT_ace': score_result.bat_ace,
                'BAT_pd': score_result.bat_pd,
                'BAT_ps': score_result.bat_ps,
                'BAT_total': score_result.bat_total,
                # PSS score
                'PSS_total': score_result.pss_total,
                # DASS scores
                'DASS_depression': score_result.dass_depression,
                'DASS_anxiety': score_result.dass_anxiety,
                'DASS_stress': score_result.dass_stress,
                # DASS severity
                'DASS_depression_severity': score_result.dass_depression_severity,
                'DASS_anxiety_severity': score_result.dass_anxiety_severity,
                'DASS_stress_severity': score_result.dass_stress_severity,
                # Quality metrics
                'missing_BAT': score_result.missing_bat,
                'missing_PSS': score_result.missing_pss,
                'missing_DASS': score_result.missing_dass,
                'invalid_responses': score_result.invalid_responses
            }

            results.append(result_row)

        scores_df = pd.DataFrame(results)

        print(f"\n✓ Scored {len(scores_df)} respondents")

        return scores_df
