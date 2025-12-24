# Burnout Risk Assessment Scoring Engine

A deterministic scoring engine for psychological assessment tools:
- **BAT-33**: Burnout Assessment Tool (33 items, 1-5 scale)
- **PSS-14**: Perceived Stress Scale (14 items, 0-4 scale, with reverse scoring)
- **DASS-21**: Depression Anxiety Stress Scales (21 items, 0-3 scale)

## Architecture

This is a **senior-level, production-grade** implementation with:
- ✅ Deterministic scoring (no LLM delegation for calculations)
- ✅ Robust column mapping with fuzzy matching
- ✅ Comprehensive validation and error reporting
- ✅ Reproducible, testable, auditable results
- ✅ JSON payload generation for GPT interpretation

## Installation

```bash
pip install -r requirements.txt
```

## Required Input Files

1. **teste.xlsx** (Sheet1) - Golden standard item registry containing:
   - Column "Categorii criterii": Item codes (e.g., `bat_epz_01`, `PSS_04_r`, `dass_s_03`)
   - Column "Items": Full item text with diacritics
   - Column "Reverse or not": 'R' for reverse-scored items
   - Column "Items/test": Sequential order per test

2. **Google Forms Export** (CSV or XLSX) - Contains:
   - Metadata columns: Timestamp, Username, name, age, gender, occupation, etc.
   - 68 item columns: 33 BAT + 14 PSS + 21 DASS

## Usage

```bash
# Basic scoring
python score.py --input "Burnout Risk Index™ (BRI-6M).csv" --etalon teste.xlsx

# With custom output directory
python score.py --input data.xlsx --etalon teste.xlsx --output results/

# Generate only mapping profile (no scoring)
python score.py --input data.csv --etalon teste.xlsx --map-only
```

## Output Files

1. **mapping_profile.json** - Column mapping details:
   ```json
   {
     "column_name": {
       "matched_code": "bat_epz_01",
       "confidence": 1.0,
       "method": "exact",
       "matched_item_text": "Mă simt epuizat(ă) psihic.",
       "warnings": []
     }
   }
   ```

2. **mapping_report.csv** - Human-readable mapping table

3. **scores.csv** - Calculated scores per respondent:
   - BAT subscales (epz, dm, acc, ace, pd, ps) + total
   - PSS total score
   - DASS subscales (depression, anxiety, stress) + severity categories
   - Quality metrics (missing items, invalid responses)

4. **gpt_payload.json** - Ready-to-use GPT analysis input:
   ```json
   {
     "respondent_id": "odb09071969",
     "metadata": {...},
     "scores": {...},
     "raw_responses": {...},
     "quality_flags": {...}
   }
   ```

## Column Mapping Algorithm

Multi-stage matching with fallback mechanisms:

### Stage 1: Text Extraction from Headers
```
' [Mă simt epuizat(ă) psihic.*]'
→ Extract bracket content: 'Mă simt epuizat(ă) psihic.'
→ Remove asterisk: 'Mă simt epuizat(ă) psihic.'
```

```
'În ultima lună, [cât de des ați fost supărat(ă)?]'
→ Detect context: 'În ultima lună'
→ Combine: 'În ultima lună, cât de des ați fost supărat(ă)?'
```

### Stage 2: Normalization
- Lowercase, trim whitespace
- Multiple spaces → single space
- Optional: diacritic normalization for fuzzy matching

### Stage 3: Matching
1. **Exact match** (preferred): Direct string equality
2. **Fuzzy match** (rapidfuzz):
   - ≥92% = High confidence (auto-accept)
   - 85-91% = Medium confidence (accept if unique)
   - <85% = No match
3. **Sequential fallback**: Use section headers + item order from etalon

### Safety Rules
- If ambiguous matches detected → flag warning
- If <68 items mapped → abort scoring
- All mapping decisions logged in `mapping_report.csv`

## Response Conversion

### BAT (1-5 scale)
- Niciodată → 1
- Rar → 2
- Uneori → 3
- Des → 4
- Întotdeauna → 5

### PSS (0-4 scale)
- Niciodată → 0
- Rareori → 1
- Uneori → 2
- Adesea → 3
- Foarte des → 4

### DASS (0-3 scale)
- Nu mi se potrivește deloc → 0
- Mi se potrivește doar într-o oarecare măsură, sau din când în când → 1
- Mi se potrivește destul de mult sau destul de des → 2
- Mi se potrivește foarte mult sau aproape tot timpul → 3

## Reverse Scoring

PSS items marked with 'R' in etalon:
- Original score: 0-4
- Reversed: 4 - original

## Scoring Formulas

### BAT-33
- **Subscales**: epz, dm, acc, ace, pd, ps (various item counts)
- **Method**: Mean of item scores (1-5)
- **Total**: Mean of all 33 items

### PSS-14
- **Method**: Sum of all items (0-56 range)
- **Includes**: Reverse scoring on marked items

### DASS-21
- **Subscales**: Depression, Anxiety, Stress (7 items each)
- **Method**: Sum of subscale items × 2 (to match DASS-42 norms)
- **Severity categories**:
  - Depression: Normal/Mild/Moderate/Severe/Extremely Severe
  - Anxiety: Normal/Mild/Moderate/Severe/Extremely Severe
  - Stress: Normal/Mild/Moderate/Severe/Extremely Severe

## Quality Assurance

Each respondent gets quality metrics:
- `missing_items`: Count of unanswered items per test
- `invalid_responses`: Count of malformed/unparseable responses
- `completion_rate`: Percentage of valid responses
- `data_quality`: Overall flag (high/medium/low)

## Project Structure

```
burnout-scoring-app/
├── score.py                 # Main CLI entry point
├── src/
│   ├── etalon_loader.py    # Parse teste.xlsx
│   ├── input_loader.py     # Load Forms export
│   ├── mapper.py           # Column → item mapping
│   ├── converter.py        # Text → numeric conversion
│   ├── scorer.py           # Scoring algorithms
│   └── payload_gen.py      # JSON payload generation
├── tests/
│   ├── test_mapper.py
│   ├── test_scorer.py
│   └── fixtures/
├── requirements.txt
└── README.md
```

## Testing

```bash
# Run all tests
pytest tests/

# Test mapping only
pytest tests/test_mapper.py -v

# Test scoring algorithms
pytest tests/test_scorer.py -v
```

## Design Principles

1. **Deterministic**: Same input always produces same output
2. **Transparent**: All mapping and scoring decisions are logged
3. **Robust**: Handles variations in Forms export format
4. **Validated**: Extensive error checking and quality metrics
5. **Production-ready**: Type hints, error handling, logging

## License

Internal use only. Not for distribution.
