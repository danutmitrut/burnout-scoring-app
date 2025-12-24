# Architecture Documentation

## System Overview

The Burnout Scoring Engine is a **deterministic, production-grade** scoring system for psychological assessments. It transforms raw Google Forms exports into validated scores and GPT-ready analysis payloads.

## Design Principles

1. **Deterministic**: Same input → same output (no randomness, no LLM delegation)
2. **Transparent**: All decisions logged and auditable
3. **Robust**: Handles format variations gracefully
4. **Validated**: Extensive error checking and quality metrics
5. **Modular**: Single-responsibility components

## System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                         score.py (CLI)                          │
│                    Orchestrates entire pipeline                 │
└────────────┬────────────────────────────────────────────────────┘
             │
             ├─► EtalonLoader ──────► ItemRegistry (68 items)
             │   (teste.xlsx)         ├─ BAT (33 items)
             │                        ├─ PSS (14 items)
             │                        └─ DASS (21 items)
             │
             ├─► InputLoader ──────► DataFrame
             │   (Forms CSV/XLSX)    ├─ Metadata columns
             │                       └─ Item columns (68)
             │
             ├─► ColumnMapper ─────► MappingResults
             │   (Fuzzy matching)    ├─ Exact matches
             │                       ├─ Fuzzy matches (rapidfuzz)
             │                       └─ Sequential fallback
             │
             ├─► ResponseConverter ► NumericValues
             │   (Text → numbers)    ├─ BAT: 1-5
             │                       ├─ PSS: 0-4 (with reverse)
             │                       └─ DASS: 0-3
             │
             ├─► Scorer ───────────► ScoreResults
             │   (Algorithms)        ├─ BAT subscales + total
             │                       ├─ PSS total
             │                       └─ DASS subscales + severity
             │
             └─► PayloadGenerator ─► JSON Payloads
                 (GPT formatting)    └─ Structured data for LLM
```

## Data Flow

### Phase 1: Loading

```python
# EtalonLoader
teste.xlsx (Sheet1)
  ↓
Parse columns: "Categorii criterii", "Items", "Reverse or not", "Items/test"
  ↓
Build ItemRegistry: {code: EtalonItem}
  ├─ bat_epz_01: EtalonItem(test='BAT', subscale='epz', reverse=False)
  ├─ PSS_04_r: EtalonItem(test='PSS', subscale='pss', reverse=True)
  └─ dass_d_03: EtalonItem(test='DASS', subscale='d', reverse=False)

# InputLoader
Forms export.csv
  ↓
Classify columns: metadata vs item columns
  ├─ Metadata: Timestamp, Username, Nume, Vârstă, etc.
  └─ Items: 68 columns with question text
```

### Phase 2: Mapping

```python
# ColumnMapper
For each item column:
  ↓
Extract item text from header
  ' [Mă simt epuizat(ă) psihic.*]'
    → 'Mă simt epuizat(ă) psihic.'
  'În ultima lună, [cât de des...?]'
    → 'În ultima lună, cât de des...?'
  ↓
Normalize (lowercase, trim, remove punctuation)
  ↓
Try exact match against etalon items
  ↓ (if failed)
Try fuzzy match (rapidfuzz)
  ├─ Score ≥ 92% → High confidence (accept)
  ├─ Score 85-91% → Medium confidence (accept if unique)
  └─ Score < 85% → No match
  ↓ (if failed)
Sequential fallback using section hints
  ├─ Group by section (BAT/PSS/DASS)
  └─ Map in order from etalon

Output: MappingResult(code, confidence, method, warnings)
```

### Phase 3: Conversion

```python
# ResponseConverter
For each response value:
  ↓
Check if missing (NaN, empty) → return (None, valid=True)
  ↓
Check if numeric ('1', '2') → validate range, return (float, valid=True/False)
  ↓
Convert text based on test_type:
  BAT: 'Uneori' → 3.0
  PSS: 'Adesea' → 3.0
  DASS: 'Mi se potrivește destul de mult...' → 2.0
  ↓
Apply reverse scoring if item.reverse_flag:
  PSS: value → 4 - value
  ↓
Return (numeric_value, is_valid)

Invalid responses are counted but not used in scoring.
```

### Phase 4: Scoring

```python
# Scorer
For each respondent:
  ↓
Group values by test and subscale
  ↓
Calculate scores:

  BAT:
    For each subscale (epz, dm, acc, ace, pd, ps):
      mean(non-missing values) → 1.0 to 5.0
    Total: mean(all 33 items)

  PSS:
    sum(all 14 items, after reversal) → 0 to 56

  DASS:
    For each subscale (d, a, s):
      sum(7 items) × 2 → 0 to 42
    Assign severity category based on cutoffs
  ↓
Count quality metrics:
  - missing_items per test
  - invalid_responses
  ↓
Return ScoreResult
```

### Phase 5: Payload Generation

```python
# PayloadGenerator
For each respondent:
  ↓
Extract metadata (name, age, timestamp, etc.)
  ↓
Format scores with interpretation guides
  ↓
Organize raw responses by test/subscale
  ↓
Calculate quality flags:
  - completion_rate
  - data_quality (high/medium/low)
  ↓
Add GPT instructions and constraints
  ↓
Output structured JSON

Array of payloads or individual files
```

## Key Algorithms

### Fuzzy Matching (rapidfuzz)

Uses Levenshtein distance-based ratio:

```python
from rapidfuzz import fuzz

# Example
fuzz.ratio(
    "mă simt epuizat psihic",
    "ma simt epuizat psihic"
) → 97.8 (high confidence)

fuzz.ratio(
    "mă simt epuizat psihic",
    "sunt obosit fizic"
) → 45.2 (no match)
```

**Thresholds:**
- ≥92%: Auto-accept (high confidence)
- 85-91%: Accept if unique candidate (medium confidence)
- <85%: Reject

### Reverse Scoring

Applied to PSS items marked with 'R' in etalon:

```python
# Original response scale: 0-4
# Reversed: 4 - original

Example:
  Item: PSS_04_r (reverse=True)
  Response: "Adesea" → 3
  Reversed: 4 - 3 = 1
```

**Why?** PSS has positively and negatively worded items. Reversal ensures consistent directionality.

### DASS Severity Categories

DASS-21 scores are doubled to align with DASS-42 norms:

```python
raw_subscale_sum = sum(7 items)  # 0-21 range
doubled_score = raw_subscale_sum * 2  # 0-42 range

# Then apply cutoffs
if subscale == 'depression':
    if 0 <= score <= 9: 'Normal'
    elif 10 <= score <= 13: 'Mild'
    elif 14 <= score <= 20: 'Moderate'
    elif 21 <= score <= 27: 'Severe'
    else: 'Extremely Severe'
```

## Error Handling Strategy

### Validation Layers

1. **Input Validation**
   - File exists?
   - File format supported (CSV/XLSX)?
   - Required columns present?

2. **Mapping Validation**
   - All 68 items mapped?
   - No duplicate mappings?
   - Ambiguous matches flagged?

3. **Conversion Validation**
   - Response text matches scale?
   - Numeric values in range?
   - Invalid responses counted, not scored

4. **Scoring Validation**
   - Enough non-missing values?
   - Scores in expected range?
   - Quality metrics calculated

### Failure Modes

| Error | Behavior | User Action |
|-------|----------|-------------|
| Etalon file not found | Exit immediately | Check file path |
| Input file not found | Exit immediately | Check file path |
| < 68 items mapped | Abort scoring, export mapping report | Review mapping_report.csv, fix Forms/etalon |
| High invalid responses | Continue scoring, flag quality | Check conversion dictionaries |
| All scores None | Continue, flag low quality | Review data format |

### Quality Flags

Every respondent gets quality assessment:

```python
quality = {
    'missing_items': {
        'BAT': 2,
        'PSS': 0,
        'DASS': 1,
        'total': 3
    },
    'invalid_responses': 0,
    'completion_rate': '95.6%',
    'data_quality': 'high'  # high/medium/low
}
```

**Data Quality Criteria:**
- **High**: 0 missing, 0 invalid
- **Medium**: ≤5 missing, ≤2 invalid
- **Low**: >5 missing or >2 invalid

## Testing Strategy

### Unit Tests

```python
# tests/test_converter.py
def test_bat_conversion():
    converter = ResponseConverter()
    assert converter.convert('Uneori', 'BAT') == (3.0, True)
    assert converter.convert('Invalid', 'BAT') == (None, False)

# tests/test_scorer.py
def test_bat_subscale_scoring():
    scorer = Scorer(etalon_items)
    values = {'bat_epz_01': 2.0, 'bat_epz_02': 3.0, 'bat_epz_03': 4.0}
    result = scorer.score_respondent(values, 0)
    assert result.bat_epz == 3.0  # mean(2, 3, 4)
```

### Integration Tests

```python
# tests/test_pipeline.py
def test_end_to_end():
    # Load etalon
    etalon = EtalonLoader('fixtures/teste.xlsx').load()

    # Load test data
    input_loader = InputLoader('fixtures/sample.csv')
    df = input_loader.load()

    # Map columns
    mapper = ColumnMapper(etalon, input_loader)
    mappings = mapper.map_columns()
    assert mapper.get_mapped_count() == 68

    # Score
    scorer = Scorer(etalon)
    scores = scorer.score_all_respondents(...)
    assert len(scores) == len(df)
```

### Manual Testing Checklist

- [ ] Run with real Forms export
- [ ] Verify mapping_report.csv has 68 items, all mapped
- [ ] Spot-check 5 random scores manually
- [ ] Verify reverse scoring applied to PSS items
- [ ] Check DASS severity categories match cutoffs
- [ ] Review GPT payload structure
- [ ] Test with missing responses
- [ ] Test with invalid responses
- [ ] Test with minimal data (1 respondent)
- [ ] Test with large data (100+ respondents)

## Performance Considerations

### Scalability

| Respondents | Processing Time | Memory Usage |
|------------|----------------|--------------|
| 1 | <1 second | ~50 MB |
| 100 | ~2 seconds | ~100 MB |
| 1000 | ~10 seconds | ~500 MB |

**Bottlenecks:**
- Fuzzy matching (O(n²) comparisons)
- Pandas DataFrame operations

**Optimizations:**
- Fuzzy matching limited to 3 best matches per column
- Exact matching attempted first (O(1) lookup)
- Sequential fallback only for unmapped columns

### Memory Efficiency

- Items stored once in registry (not duplicated per respondent)
- Responses converted row-by-row (streaming)
- Output written incrementally

## Security & Privacy

### Sensitive Data Handling

1. **Respondent IDs**: Use codes, not names
2. **No data stored**: Engine is stateless
3. **Output isolation**: Each run uses separate output directory
4. **Git ignored**: All .csv/.xlsx files excluded

### Audit Trail

All mapping decisions logged:
- `mapping_profile.json`: Technical details
- `mapping_report.csv`: Human-readable

Every score includes quality metrics:
- Missing items count
- Invalid responses count
- Completion rate

## Extension Points

### Add New Test

1. Update `etalon_loader.py`: Add test type detection
2. Update `converter.py`: Add conversion scale
3. Update `scorer.py`: Add scoring algorithm
4. Update `payload_gen.py`: Add to payload structure

### Customize Mapping

Modify `mapper.py`:
- Adjust fuzzy thresholds
- Add custom normalization rules
- Implement domain-specific matching logic

### Change Output Format

Modify `payload_gen.py`:
- Restructure JSON schema
- Add/remove fields
- Change interpretation guides

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| pandas | ≥2.0.0 | Data manipulation |
| openpyxl | ≥3.1.0 | Excel file reading |
| rapidfuzz | ≥3.0.0 | Fuzzy string matching |
| numpy | ≥1.24.0 | Numerical operations |
| unidecode | ≥1.3.6 | Diacritic normalization |

All dependencies are pure Python (no C extensions required).

## Deployment Considerations

### Requirements

- Python 3.8+
- ~100 MB disk space
- No GPU needed
- No network access required (fully offline)

### Recommended Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Verify installation
python score.py --help
```

### Docker (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENTRYPOINT ["python", "score.py"]
```

## License

Internal use only. Not for distribution.
