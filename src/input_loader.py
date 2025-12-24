"""
Input Loader - Load Google Forms export (CSV or XLSX)
Detects metadata columns vs item columns and prepares for mapping
"""

import pandas as pd
from typing import List, Dict, Tuple
import re


class InputLoader:
    """Load and parse Google Forms export data"""

    # Known metadata column patterns
    META_PATTERNS = [
        'timestamp',
        'username',
        'nume',
        'prenume',
        'vârstă',
        'varsta',
        'gen',
        'ocupație',
        'ocupatie',
        'rol',
        'activitate',
        'acord',
        'cod unic',
        'participant'
    ]

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.df: pd.DataFrame = None
        self.meta_columns: List[str] = []
        self.item_columns: List[str] = []

    def load(self) -> pd.DataFrame:
        """Load input file (CSV or XLSX)"""
        if self.filepath.endswith('.csv'):
            try:
                self.df = pd.read_csv(self.filepath, encoding='utf-8')
            except UnicodeDecodeError:
                self.df = pd.read_csv(self.filepath, encoding='latin-1')
        elif self.filepath.endswith(('.xlsx', '.xls')):
            self.df = pd.read_excel(self.filepath)
        else:
            raise ValueError(f"Unsupported file format: {self.filepath}")

        print(f"✓ Loaded input file: {len(self.df)} rows, {len(self.df.columns)} columns")

        # Classify columns
        self._classify_columns()

        return self.df

    def _classify_columns(self):
        """Classify columns as metadata or item columns"""
        for col in self.df.columns:
            if self._is_meta_column(col):
                self.meta_columns.append(col)
            else:
                self.item_columns.append(col)

        print(f"  - Metadata columns: {len(self.meta_columns)}")
        print(f"  - Item columns: {len(self.item_columns)}")

        if len(self.item_columns) != 68:
            print(f"  ⚠ WARNING: Expected 68 item columns, found {len(self.item_columns)}")

    def _is_meta_column(self, col_name: str) -> bool:
        """Check if column is metadata based on patterns"""
        col_lower = col_name.lower()

        # Check against known patterns
        for pattern in self.META_PATTERNS:
            if pattern in col_lower:
                return True

        # Item columns typically have brackets or long text
        if '[' in col_name and ']' in col_name:
            return False

        # Very short columns are likely meta
        if len(col_name) < 15:
            return True

        return False

    def get_item_columns(self) -> List[str]:
        """Get list of item column names"""
        return self.item_columns

    def get_meta_columns(self) -> List[str]:
        """Get list of metadata column names"""
        return self.meta_columns

    def get_respondent_data(self, row_idx: int) -> Dict[str, any]:
        """Get all data for a specific respondent"""
        if row_idx >= len(self.df):
            raise IndexError(f"Row index {row_idx} out of range")

        row = self.df.iloc[row_idx]

        # Split into metadata and responses
        metadata = {col: row[col] for col in self.meta_columns}
        responses = {col: row[col] for col in self.item_columns}

        return {
            'metadata': metadata,
            'responses': responses
        }

    def extract_item_text(self, column_header: str) -> str:
        """
        Extract clean item text from Forms column header

        Examples:
        ' [Mă simt epuizat(ă) psihic.*]'
          → 'Mă simt epuizat(ă) psihic.'

        'În ultima lună, [cât de des ați fost supărat(ă)?]'
          → 'În ultima lună, cât de des ați fost supărat(ă)?'

        'Distres emoțional (ultima săptămână)...În ultima săptămână, [mi s-a părut...]'
          → 'În ultima săptămână, mi s-a părut...'
        """
        # Find bracket content
        bracket_match = re.search(r'\[([^\]]+)\]', column_header)
        if not bracket_match:
            # No brackets, return cleaned header
            return column_header.strip()

        bracket_content = bracket_match.group(1)

        # Remove asterisk (used for required fields)
        bracket_content = bracket_content.replace('*', '').strip()

        # Check for context prefixes
        context_patterns = [
            (r'În ultima lună,?\s*\[', 'În ultima lună, '),
            (r'În ultima săptămână,?\s*\[', 'În ultima săptămână, '),
            (r'Stres perceput.*În ultima lună,?\s*\[', 'În ultima lună, '),
            (r'Distres emoțional.*În ultima săptămână,?\s*\[', 'În ultima săptămână, ')
        ]

        for pattern, prefix in context_patterns:
            if re.search(pattern, column_header, re.IGNORECASE):
                return prefix + bracket_content

        # No context, just return bracket content
        return bracket_content

    def get_section_hints(self) -> Dict[str, List[str]]:
        """
        Group item columns by section based on header patterns
        Useful for sequential fallback mapping
        """
        sections = {
            'BAT': [],
            'PSS': [],
            'DASS': []
        }

        for col in self.item_columns:
            col_lower = col.lower()

            # PSS detection
            if 'stres perceput' in col_lower or 'última lună' in col_lower:
                sections['PSS'].append(col)
            # DASS detection
            elif 'distres emoțional' in col_lower or 'última săptămână' in col_lower:
                sections['DASS'].append(col)
            # BAT (typically first, no specific context)
            else:
                sections['BAT'].append(col)

        return sections
