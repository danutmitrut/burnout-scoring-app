"""
Column Mapper - Map Forms columns to etalon items
Uses multi-stage matching: exact → fuzzy → sequential fallback
"""

import re
import json
import pandas as pd
from typing import Dict, List, Tuple, Optional
from rapidfuzz import fuzz, process
from unidecode import unidecode
from dataclasses import dataclass
from src.etalon_loader import EtalonItem, EtalonLoader
from src.input_loader import InputLoader


@dataclass
class MappingResult:
    """Result of mapping a single column"""
    input_column: str
    matched_code: Optional[str]
    confidence: float  # 0.0 to 1.0
    method: str  # 'exact', 'fuzzy', 'sequential', 'failed'
    matched_item_text: Optional[str]
    warnings: List[str]


class ColumnMapper:
    """Map input columns to etalon items with robust matching"""

    EXACT_THRESHOLD = 1.0
    HIGH_FUZZY_THRESHOLD = 0.92
    MEDIUM_FUZZY_THRESHOLD = 0.85

    def __init__(self, etalon_loader: EtalonLoader, input_loader: InputLoader):
        self.etalon = etalon_loader
        self.input = input_loader
        self.mappings: Dict[str, MappingResult] = {}

    def map_columns(self) -> Dict[str, MappingResult]:
        """Main mapping orchestration"""
        print("\n🔍 Starting column mapping...")

        item_columns = self.input.get_item_columns()
        section_hints = self.input.get_section_hints()

        # Try exact and fuzzy matching first
        for col in item_columns:
            result = self._map_single_column(col)
            self.mappings[col] = result

        # Check for unmapped columns and try sequential fallback
        unmapped = [col for col, result in self.mappings.items() if result.matched_code is None]

        if unmapped:
            print(f"\n⚠ {len(unmapped)} columns not mapped, trying sequential fallback...")
            self._sequential_fallback(unmapped, section_hints)

        # Validate results
        self._validate_mappings()

        print(f"\n✓ Mapping complete: {len(self.get_mapped_count())}/68 items mapped")

        return self.mappings

    def _map_single_column(self, column: str) -> MappingResult:
        """Map a single column using exact and fuzzy matching"""
        # Extract and normalize item text
        extracted_text = self.input.extract_item_text(column)
        normalized = self._normalize_text(extracted_text)

        # Try exact match first
        for code, item in self.etalon.items.items():
            item_normalized = self._normalize_text(item.item_text)

            if normalized == item_normalized:
                return MappingResult(
                    input_column=column,
                    matched_code=code,
                    confidence=1.0,
                    method='exact',
                    matched_item_text=item.item_text,
                    warnings=[]
                )

        # Try fuzzy matching
        fuzzy_result = self._fuzzy_match(normalized)

        if fuzzy_result:
            return fuzzy_result

        # No match found
        return MappingResult(
            input_column=column,
            matched_code=None,
            confidence=0.0,
            method='failed',
            matched_item_text=None,
            warnings=[f"No match found for: {extracted_text[:50]}..."]
        )

    def _fuzzy_match(self, normalized_text: str) -> Optional[MappingResult]:
        """Perform fuzzy matching against all etalon items"""
        # Build list of (item_text, code) pairs
        choices = {
            self._normalize_text(item.item_text): item.code
            for item in self.etalon.items.values()
        }

        # Use rapidfuzz to find best matches
        results = process.extract(
            normalized_text,
            choices.keys(),
            scorer=fuzz.ratio,
            limit=3
        )

        if not results:
            return None

        best_match, best_score, _ = results[0]
        best_code = choices[best_match]
        best_item = self.etalon.get_item(best_code)

        # Convert score from 0-100 to 0-1
        confidence = best_score / 100.0

        warnings = []

        # Check for ambiguous matches
        if len(results) > 1:
            second_match, second_score, _ = results[1]
            if second_score > 80 and (best_score - second_score) < 5:
                warnings.append(
                    f"Ambiguous match: '{best_match[:40]}...' ({best_score}) vs "
                    f"'{second_match[:40]}...' ({second_score})"
                )

        # Accept based on confidence threshold
        if confidence >= self.HIGH_FUZZY_THRESHOLD:
            return MappingResult(
                input_column=None,  # Will be set by caller
                matched_code=best_code,
                confidence=confidence,
                method='fuzzy',
                matched_item_text=best_item.item_text,
                warnings=warnings
            )
        elif confidence >= self.MEDIUM_FUZZY_THRESHOLD and not warnings:
            # Medium confidence but unambiguous
            warnings.append(f"Medium confidence match: {confidence:.2%}")
            return MappingResult(
                input_column=None,
                matched_code=best_code,
                confidence=confidence,
                method='fuzzy',
                matched_item_text=best_item.item_text,
                warnings=warnings
            )

        return None

    def _sequential_fallback(self, unmapped_columns: List[str], section_hints: Dict[str, List[str]]):
        """Map remaining columns using section grouping + sequential order"""
        print("  Using sequential fallback based on section hints...")

        for test_type in ['BAT', 'PSS', 'DASS']:
            section_cols = section_hints.get(test_type, [])
            etalon_items = self.etalon.get_items_by_test(test_type)

            # Filter to unmapped columns in this section
            unmapped_in_section = [col for col in section_cols if col in unmapped_columns]

            if not unmapped_in_section:
                continue

            # Map sequentially
            for i, col in enumerate(unmapped_in_section):
                if i >= len(etalon_items):
                    print(f"    ⚠ More columns than etalon items for {test_type}")
                    break

                item = etalon_items[i]
                self.mappings[col] = MappingResult(
                    input_column=col,
                    matched_code=item.code,
                    confidence=0.7,  # Lower confidence for sequential
                    method='sequential',
                    matched_item_text=item.item_text,
                    warnings=[f"Mapped by position in {test_type} section (order {i+1})"]
                )

                print(f"    ✓ {col[:50]}... → {item.code} (sequential)")

    def _normalize_text(self, text: str) -> str:
        """Normalize text for matching"""
        if not text:
            return ""

        # Lowercase
        normalized = text.lower()

        # Remove asterisks
        normalized = normalized.replace('*', '')

        # Normalize whitespace
        normalized = re.sub(r'\s+', ' ', normalized)

        # Trim
        normalized = normalized.strip()

        # Optional: remove diacritics for matching (but keep original in output)
        # normalized = unidecode(normalized)

        # Remove common punctuation at end
        normalized = normalized.rstrip('.?!')

        return normalized

    def _validate_mappings(self):
        """Validate mapping results and check coverage"""
        mapped_count = sum(1 for r in self.mappings.values() if r.matched_code)
        total_count = len(self.mappings)

        print(f"\n📊 Mapping Statistics:")
        print(f"  - Total columns: {total_count}")
        print(f"  - Mapped: {mapped_count}")
        print(f"  - Unmapped: {total_count - mapped_count}")

        # Count by method
        method_counts = {}
        for result in self.mappings.values():
            if result.matched_code:
                method_counts[result.method] = method_counts.get(result.method, 0) + 1

        print(f"\n  Mapping methods:")
        for method, count in sorted(method_counts.items()):
            print(f"    - {method}: {count}")

        # Check for duplicate mappings (multiple columns → same code)
        code_to_columns = {}
        for col, result in self.mappings.items():
            if result.matched_code:
                code_to_columns.setdefault(result.matched_code, []).append(col)

        duplicates = {code: cols for code, cols in code_to_columns.items() if len(cols) > 1}
        if duplicates:
            print(f"\n  ⚠ WARNING: Duplicate mappings detected!")
            for code, cols in duplicates.items():
                print(f"    {code} ← {len(cols)} columns: {cols[:2]}...")

        # Check coverage
        if mapped_count < 68:
            print(f"\n  ❌ ERROR: Only {mapped_count}/68 items mapped!")
            print("  Cannot proceed with scoring. Please review mapping_report.csv")

    def get_mapped_count(self) -> int:
        """Get count of successfully mapped columns"""
        return sum(1 for r in self.mappings.values() if r.matched_code)

    def export_mapping_profile(self, output_path: str = "mapping_profile.json"):
        """Export mapping results as JSON"""
        profile = {}

        for col, result in self.mappings.items():
            profile[col] = {
                "matched_code": result.matched_code,
                "confidence": round(result.confidence, 3),
                "method": result.method,
                "matched_item_text": result.matched_item_text,
                "warnings": result.warnings
            }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(profile, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Mapping profile exported to: {output_path}")

    def export_mapping_report(self, output_path: str = "mapping_report.csv"):
        """Export mapping results as CSV for human review"""
        rows = []

        for col, result in self.mappings.items():
            extracted = self.input.extract_item_text(col)

            rows.append({
                'input_column': col,
                'extracted_text': extracted,
                'matched_code': result.matched_code or 'UNMAPPED',
                'confidence': f"{result.confidence:.1%}",
                'method': result.method,
                'matched_item_text': result.matched_item_text or '',
                'warnings': '; '.join(result.warnings) if result.warnings else ''
            })

        df = pd.DataFrame(rows)
        df.to_csv(output_path, index=False, encoding='utf-8')

        print(f"✓ Mapping report exported to: {output_path}")

    def get_mapping_dict(self) -> Dict[str, str]:
        """Get simple column → code mapping dictionary"""
        return {
            col: result.matched_code
            for col, result in self.mappings.items()
            if result.matched_code
        }
