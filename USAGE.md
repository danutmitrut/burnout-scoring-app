# Usage Guide - Burnout Scoring Engine

## Quick Start

### 1. Prepare Your Files

You need two files:
1. **teste.xlsx** - Golden standard with item definitions (Sheet1)
2. **Google Forms export** - CSV or XLSX with responses

Place them in a known location (e.g., project root or a `data/` folder).

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run Scoring

```bash
python score.py --input "Burnout Risk Index™ (BRI-6M).csv" --etalon teste.xlsx
```

## Command-Line Options

### Required Arguments

- `--input`, `-i`: Path to Google Forms export (CSV or XLSX)
- `--etalon`, `-e`: Path to golden standard Excel file

### Optional Arguments

- `--output`, `-o`: Output directory (default: current directory)
  ```bash
  python score.py -i data.csv -e teste.xlsx -o results/
  ```

- `--map-only`: Only perform column mapping, skip scoring
  ```bash
  python score.py -i data.csv -e teste.xlsx --map-only
  ```
  Useful for debugging mapping issues before running full scoring.

- `--sheet`: Sheet name in etalon Excel file (default: "Sheet1")
  ```bash
  python score.py -i data.csv -e teste.xlsx --sheet "Items"
  ```

## Workflow Example

### Scenario: First-Time Scoring

```bash
# 1. Check if mapping works correctly
python score.py --input data.csv --etalon teste.xlsx --map-only

# 2. Review mapping_report.csv - verify all 68 items mapped correctly

# 3. If mapping looks good, run full scoring
python score.py --input data.csv --etalon teste.xlsx --output results/

# 4. Review results/scores.csv

# 5. Copy results/gpt_payload.json to GPT for interpretation
```

### Scenario: Batch Processing Multiple Files

```bash
#!/bin/bash
# process_all.sh

ETALON="teste.xlsx"
OUTPUT_DIR="results"

for INPUT_FILE in data/*.csv; do
    BASENAME=$(basename "$INPUT_FILE" .csv)
    echo "Processing: $BASENAME"

    python score.py \
        --input "$INPUT_FILE" \
        --etalon "$ETALON" \
        --output "$OUTPUT_DIR/$BASENAME"
done

echo "Done! Results in $OUTPUT_DIR/"
```

## Output Files Explained

### 1. `mapping_profile.json`

Technical mapping details for each column:

```json
{
  " [Mă simt epuizat(ă) psihic.*]": {
    "matched_code": "bat_epz_01",
    "confidence": 1.0,
    "method": "exact",
    "matched_item_text": "Mă simt epuizat(ă) psihic.",
    "warnings": []
  }
}
```

**Use case:** Debugging mapping issues, auditing matching algorithm.

### 2. `mapping_report.csv`

Human-readable table:

| input_column | extracted_text | matched_code | confidence | method | warnings |
|-------------|----------------|--------------|------------|--------|----------|
| [Mă simt...] | Mă simt epuizat(ă) psihic. | bat_epz_01 | 100% | exact | |

**Use case:** Quick visual inspection of mapping quality.

### 3. `scores.csv`

Calculated scores for all respondents:

| respondent_index | BAT_epz | BAT_total | PSS_total | DASS_depression | DASS_depression_severity | missing_BAT | invalid_responses |
|------------------|---------|-----------|-----------|-----------------|-------------------------|-------------|-------------------|
| 0 | 2.75 | 2.85 | 42 | 6 | Mild | 0 | 0 |

**Columns:**
- `respondent_index`: Row number from input file (0-indexed)
- `BAT_*`: Burnout subscales (1-5 scale, mean scores)
- `PSS_total`: Perceived stress (0-56 scale, sum)
- `DASS_*`: Depression/anxiety/stress (doubled sums)
- `DASS_*_severity`: Severity categories
- `missing_*`: Count of unanswered items per test
- `invalid_responses`: Count of unparseable responses

**Use case:** Statistical analysis, data export, overview of all respondents.

### 4. `gpt_payload.json`

Complete structured data for GPT analysis (array of respondents):

```json
[
  {
    "respondent_id": "odb09071969",
    "assessment_date": "2025/12/22 1:10:49 AM GMT+2",
    "metadata": {
      "Username": "bod@lumanari.ro",
      "Nume și prenume": "Oana Berdilă",
      "Vârstă": "56",
      "Genul": "Feminin"
    },
    "scores": {
      "BAT": {...},
      "PSS": {...},
      "DASS": {...}
    },
    "raw_responses": {...},
    "quality_flags": {...},
    "gpt_instructions": {...}
  }
]
```

**Use case:** Paste into GPT for comprehensive interpretation.

### 5. `payloads/` directory

Individual JSON files per respondent: `odb09071969.json`, etc.

**Use case:** Separate analysis per person, batch processing in GPT API.

## Troubleshooting

### Problem: "Only X/68 items mapped"

**Cause:** Column headers in your Forms export don't match etalon items.

**Solution:**
1. Run with `--map-only` flag
2. Open `mapping_report.csv`
3. Look for rows with `matched_code = UNMAPPED`
4. Check `confidence` column - low scores indicate text mismatch
5. Common issues:
   - Different wording in Forms vs etalon
   - Extra/missing diacritics
   - Modified item text
   - Different question order

**Fix:**
- Edit Forms questions to match etalon exactly, OR
- Update `teste.xlsx` to match current Forms text, OR
- Manually fix mapping in `src/mapper.py` (add special cases)

### Problem: "Invalid responses" count is high

**Cause:** Response text doesn't match conversion dictionaries.

**Solution:**
1. Check `src/converter.py` conversion scales
2. Look at actual responses in input file
3. Common issues:
   - Typos in Forms response options
   - Different language (e.g., English instead of Romanian)
   - Extra characters or punctuation

**Fix:**
- Add response text variants to conversion dictionaries
- Standardize Forms response options

### Problem: All scores are `None`

**Cause:** Conversion failed for all items.

**Solution:**
1. Check `invalid_responses` column in `scores.csv`
2. If high, see "Invalid responses" troubleshooting above
3. Verify test_type assignment in `etalon_loader.py`
4. Check item codes in `teste.xlsx` follow expected format:
   - BAT: `bat_<subscale>_<num>`
   - PSS: `PSS_<num>` or `PSS_<num>_r`
   - DASS: `dass_<subscale>_<num>`

### Problem: Scores seem incorrect

**Cause:** Reverse scoring not applied, or wrong scale used.

**Solution:**
1. Verify `Reverse or not` column in `teste.xlsx` (should be 'R' for reverse items)
2. Check PSS items - several should be reversed
3. Manually calculate a few scores to verify algorithm
4. Check `src/scorer.py` formulas:
   - BAT: mean of items (1-5)
   - PSS: sum of items (0-4, with reversal)
   - DASS: sum × 2 (0-3 items, doubled to match DASS-42)

## GPT Analysis Workflow

### Step 1: Copy Payload

Open `gpt_payload.json` and copy the entire contents.

### Step 2: Paste into GPT

**Prompt template:**

```
I have psychological assessment data from a Romanian burnout screening tool.
Please analyze the following structured data and provide a comprehensive
interpretation:

[PASTE gpt_payload.json HERE]

Please provide:
1. Overall burnout risk assessment
2. Analysis of each instrument (BAT, PSS, DASS)
3. Integration of findings across measures
4. Practical recommendations for intervention
5. Any data quality concerns

Remember: This is not a clinical diagnosis. Use person-first language.
```

### Step 3: Review GPT Output

GPT will interpret:
- BAT subscale patterns (which dimensions are elevated)
- PSS stress level and coping
- DASS emotional distress profile
- Combined risk assessment
- Recommendations

### Step 4: Quality Check

Always review:
- `quality_flags` section in payload
- Missing items count
- Invalid responses
- Completion rate

If data quality is "low", interpret results with caution.

## Advanced: Customizing the Engine

### Add New Response Options

Edit `src/converter.py`:

```python
BAT_SCALE = {
    'niciodată': 1,
    'rar': 2,
    'uneori': 3,
    'des': 4,
    'întotdeauna': 5,
    # Add new variants:
    'very rarely': 2,
    'sometimes': 3,
}
```

### Adjust Mapping Thresholds

Edit `src/mapper.py`:

```python
class ColumnMapper:
    EXACT_THRESHOLD = 1.0
    HIGH_FUZZY_THRESHOLD = 0.92  # Increase for stricter matching
    MEDIUM_FUZZY_THRESHOLD = 0.85  # Decrease to allow more fuzzy matches
```

### Change DASS Severity Cutoffs

Edit `src/scorer.py`:

```python
DASS_DEPRESSION_CUTOFFS = [
    (0, 9, 'Normal'),
    (10, 13, 'Mild'),
    (14, 20, 'Moderate'),
    (21, 27, 'Severe'),
    (28, float('inf'), 'Extremely Severe')
]
```

## Data Privacy

**Important:** This tool processes sensitive psychological data.

Best practices:
- ✅ Use unique codes (not real names) as respondent IDs
- ✅ Store output files securely
- ✅ Delete payloads after analysis
- ✅ Anonymize before sharing with GPT
- ❌ Don't commit real data to version control
- ❌ Don't include identifying info in GPT prompts

## Support

For issues:
1. Check `mapping_report.csv` and `scores.csv` for clues
2. Run with `--map-only` to isolate mapping problems
3. Review source code in `src/` - it's heavily commented
4. Check this guide's Troubleshooting section

## License

Internal use only. Not for distribution.
