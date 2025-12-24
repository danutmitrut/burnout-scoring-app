"""
Etalon Loader - Parse teste.xlsx golden standard
Extracts item registry with codes, texts, reverse flags, test types, and subscales
"""

import pandas as pd
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class EtalonItem:
    """Represents a single item from the golden standard"""
    code: str
    item_text: str
    reverse_flag: bool
    test_type: str  # 'BAT', 'PSS', 'DASS'
    subscale: str
    order: int  # Sequential order within test


class EtalonLoader:
    """Load and parse teste.xlsx golden standard"""

    def __init__(self, filepath: str, sheet_name: str = "Sheet1"):
        self.filepath = filepath
        self.sheet_name = sheet_name
        self.items: Dict[str, EtalonItem] = {}
        self.items_by_test: Dict[str, List[EtalonItem]] = {
            'BAT': [],
            'PSS': [],
            'DASS': []
        }

    def load(self) -> Dict[str, EtalonItem]:
        """Load etalon from Excel file"""
        try:
            df = pd.read_excel(self.filepath, sheet_name=self.sheet_name)
        except Exception as e:
            raise ValueError(f"Failed to load etalon from {self.filepath}: {e}")

        # Validate required columns
        required_cols = ['Categorii criterii', 'Items', 'Reverse or not', 'Items/test']
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            raise ValueError(f"Etalon missing required columns: {missing}")

        # Parse each row
        for idx, row in df.iterrows():
            code = str(row['Categorii criterii']).strip()
            if pd.isna(code) or code == '' or code == 'nan':
                continue

            item_text = str(row['Items']).strip()
            reverse_raw = str(row['Reverse or not']).strip().upper()
            reverse_flag = (reverse_raw == 'R')
            order = int(row['Items/test']) if not pd.isna(row['Items/test']) else 0

            # Derive test_type and subscale from code
            test_type, subscale = self._parse_code(code)

            item = EtalonItem(
                code=code,
                item_text=item_text,
                reverse_flag=reverse_flag,
                test_type=test_type,
                subscale=subscale,
                order=order
            )

            self.items[code] = item
            self.items_by_test[test_type].append(item)

        # Sort items by order within each test
        for test in self.items_by_test:
            self.items_by_test[test].sort(key=lambda x: x.order)

        print(f"✓ Loaded {len(self.items)} items from etalon:")
        print(f"  - BAT: {len(self.items_by_test['BAT'])} items")
        print(f"  - PSS: {len(self.items_by_test['PSS'])} items")
        print(f"  - DASS: {len(self.items_by_test['DASS'])} items")

        return self.items

    def _parse_code(self, code: str) -> tuple[str, str]:
        """Extract test_type and subscale from item code"""
        code_lower = code.lower()

        # BAT items: bat_<subscale>_<num>
        if code_lower.startswith('bat_'):
            parts = code_lower.split('_')
            if len(parts) >= 2:
                subscale = parts[1]  # epz, dm, acc, ace, pd, ps
                return 'BAT', subscale
            return 'BAT', 'unknown'

        # PSS items: PSS_<num>_r or PSS_<num>
        elif code_lower.startswith('pss_'):
            return 'PSS', 'pss'

        # DASS items: dass_<subscale>_<num>
        elif code_lower.startswith('dass_'):
            parts = code_lower.split('_')
            if len(parts) >= 2:
                subscale = parts[1]  # d (depression), a (anxiety), s (stress)
                return 'DASS', subscale
            return 'DASS', 'unknown'

        return 'UNKNOWN', 'unknown'

    def get_items_by_test(self, test_type: str) -> List[EtalonItem]:
        """Get all items for a specific test in order"""
        return self.items_by_test.get(test_type, [])

    def get_item(self, code: str) -> EtalonItem:
        """Get specific item by code"""
        return self.items.get(code)
