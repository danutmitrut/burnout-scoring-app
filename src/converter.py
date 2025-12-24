"""
Response Converter - Convert text responses to numeric scores
Handles BAT (1-5), PSS (0-4), and DASS (0-3) response scales
"""

from typing import Optional, Tuple
import pandas as pd


class ResponseConverter:
    """Convert text responses to numeric values based on test type"""

    # BAT Scale (1-5)
    BAT_SCALE = {
        'niciodată': 1,
        'niciodata': 1,
        'rar': 2,
        'uneori': 3,
        'des': 4,
        'întotdeauna': 5,
        'intotdeauna': 5
    }

    # PSS Scale (0-4)
    PSS_SCALE = {
        'niciodată': 0,
        'niciodata': 0,
        'rareori': 1,
        'uneori': 2,
        'adesea': 3,
        'foarte des': 4
    }

    # DASS Scale (0-3)
    # Uses startswith matching for long responses
    DASS_SCALE_PREFIXES = [
        ('nu mi se potrivește deloc', 0),
        ('nu mi se potriveste deloc', 0),
        ('mi se potrivește doar într-o oarecare măsură', 1),
        ('mi se potrivește doar într-o oarecare măsura', 1),
        ('mi se potrivește doar', 1),
        ('mi se potriveste doar', 1),
        ('mi se potrivește destul de mult', 2),
        ('mi se potriveste destul de mult', 2),
        ('mi se potrivește foarte mult', 3),
        ('mi se potriveste foarte mult', 3)
    ]

    def __init__(self):
        pass

    def convert(self, value: any, test_type: str) -> Tuple[Optional[float], bool]:
        """
        Convert response value to numeric score

        Args:
            value: Raw response (string or numeric)
            test_type: 'BAT', 'PSS', or 'DASS'

        Returns:
            (numeric_value, is_valid)
            - numeric_value: Converted score, or None if missing/invalid
            - is_valid: True if conversion succeeded, False if value was invalid
        """
        # Handle missing values
        if pd.isna(value) or value == '' or str(value).strip() == '':
            return None, True  # Missing is valid (not an error)

        # Handle numeric input (might be string '1' or int 1)
        if self._is_numeric(value):
            numeric = float(value)
            if self._validate_range(numeric, test_type):
                return numeric, True
            else:
                return None, False  # Out of range

        # Handle text responses
        text = str(value).strip().lower()

        if test_type == 'BAT':
            return self._convert_bat(text)
        elif test_type == 'PSS':
            return self._convert_pss(text)
        elif test_type == 'DASS':
            return self._convert_dass(text)
        else:
            return None, False

    def _is_numeric(self, value: any) -> bool:
        """Check if value is numeric or numeric string"""
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def _validate_range(self, value: float, test_type: str) -> bool:
        """Validate numeric value is in expected range"""
        ranges = {
            'BAT': (1, 5),
            'PSS': (0, 4),
            'DASS': (0, 3)
        }

        min_val, max_val = ranges.get(test_type, (0, 10))
        return min_val <= value <= max_val

    def _convert_bat(self, text: str) -> Tuple[Optional[float], bool]:
        """Convert BAT response text to 1-5 scale"""
        # Direct lookup
        if text in self.BAT_SCALE:
            return float(self.BAT_SCALE[text]), True

        # Partial matching
        for key, value in self.BAT_SCALE.items():
            if key in text or text in key:
                return float(value), True

        # No match
        return None, False

    def _convert_pss(self, text: str) -> Tuple[Optional[float], bool]:
        """Convert PSS response text to 0-4 scale"""
        # Direct lookup
        if text in self.PSS_SCALE:
            return float(self.PSS_SCALE[text]), True

        # Partial matching
        for key, value in self.PSS_SCALE.items():
            if key in text or text in key:
                return float(value), True

        # No match
        return None, False

    def _convert_dass(self, text: str) -> Tuple[Optional[float], bool]:
        """Convert DASS response text to 0-3 scale"""
        # Use prefix matching for long responses
        for prefix, value in self.DASS_SCALE_PREFIXES:
            if text.startswith(prefix):
                return float(value), True

        # Try substring matching as fallback
        for prefix, value in self.DASS_SCALE_PREFIXES:
            if prefix in text:
                return float(value), True

        # No match
        return None, False

    def reverse_score(self, value: Optional[float], test_type: str) -> Optional[float]:
        """
        Apply reverse scoring transformation

        Args:
            value: Original numeric score
            test_type: Test type (determines max value)

        Returns:
            Reversed score, or None if value was None
        """
        if value is None:
            return None

        # PSS uses 0-4 scale, so reverse is 4 - value
        if test_type == 'PSS':
            return 4.0 - value

        # BAT reverse would be 5 - value + 1 = 6 - value
        # But BAT doesn't use reverse scoring in etalon
        if test_type == 'BAT':
            return 6.0 - value

        # DASS doesn't use reverse scoring
        return value

    def convert_row(self, row_data: dict, column_mapping: dict, etalon_items: dict) -> dict:
        """
        Convert entire row of responses

        Args:
            row_data: Dict of {column_name: response_value}
            column_mapping: Dict of {column_name: item_code}
            etalon_items: Dict of {item_code: EtalonItem}

        Returns:
            Dict of {item_code: converted_value}, with metadata about conversions
        """
        converted = {}
        invalid_count = 0
        missing_count = 0

        for column, response_value in row_data.items():
            item_code = column_mapping.get(column)

            if not item_code:
                continue  # Column not mapped

            item = etalon_items.get(item_code)
            if not item:
                continue

            # Convert response
            numeric_value, is_valid = self.convert(response_value, item.test_type)

            if numeric_value is None:
                if not is_valid:
                    invalid_count += 1
                else:
                    missing_count += 1

            # Apply reverse scoring if needed
            if numeric_value is not None and item.reverse_flag:
                numeric_value = self.reverse_score(numeric_value, item.test_type)

            converted[item_code] = numeric_value

        return {
            'values': converted,
            'invalid_count': invalid_count,
            'missing_count': missing_count
        }
