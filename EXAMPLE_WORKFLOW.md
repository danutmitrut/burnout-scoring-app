# Complete Example Workflow

This document walks through a complete end-to-end example of using the Burnout Scoring Engine.

## Scenario

You have collected responses from 5 professionals using your Google Forms assessment. You want to:
1. Calculate their burnout, stress, and emotional distress scores
2. Generate structured data for GPT to provide personalized interpretations

## Step-by-Step Example

### Step 1: Organize Your Files

```bash
burnout-scoring-app/
├── teste.xlsx                           # Golden standard (provided)
├── "Burnout Risk Index™ (BRI-6M).csv"  # Your Forms export
└── score.py                             # Main script
```

### Step 2: First Run - Check Mapping

Before scoring, verify that the engine can correctly map your Forms columns:

```bash
python score.py \
    --input "Burnout Risk Index™ (BRI-6M).csv" \
    --etalon teste.xlsx \
    --map-only
```

**Expected Output:**

```
======================================================================
🔥 BURNOUT RISK ASSESSMENT SCORING ENGINE
======================================================================

Input: Burnout Risk Index™ (BRI-6M).csv
Etalon: teste.xlsx
Output: ./

📚 Step 1: Loading golden standard...
✓ Loaded 68 items from etalon:
  - BAT: 33 items
  - PSS: 14 items
  - DASS: 21 items

📂 Step 2: Loading input data...
✓ Loaded input file: 1 rows, 77 columns
  - Metadata columns: 9
  - Item columns: 68

🗺️ Step 3: Mapping columns to items...

🔍 Starting column mapping...

📊 Mapping Statistics:
  - Total columns: 68
  - Mapped: 68
  - Unmapped: 0

  Mapping methods:
    - exact: 45
    - fuzzy: 20
    - sequential: 3

✓ Mapping complete: 68/68 items mapped

✓ Mapping profile exported to: ./mapping_profile.json
✓ Mapping report exported to: ./mapping_report.csv

✓ Mapping complete (--map-only flag set, skipping scoring)

Generated files:
  - ./mapping_profile.json
  - ./mapping_report.csv
```

### Step 3: Review Mapping Report

Open `mapping_report.csv` in Excel:

| input_column | extracted_text | matched_code | confidence | method | warnings |
|-------------|----------------|--------------|------------|--------|----------|
| [Mă simt epuizat(ă) psihic.*] | Mă simt epuizat(ă) psihic. | bat_epz_01 | 100.0% | exact | |
| [Tot ce fac necesită mult efort.] | Tot ce fac necesită mult efort. | bat_epz_02 | 100.0% | exact | |
| În ultima lună, [cât de des ați fost...] | În ultima lună, cât de des ați fost supărat(ă)... | PSS_01 | 98.5% | fuzzy | |

**Check for:**
- ✅ All rows have `matched_code` (not "UNMAPPED")
- ✅ Confidence ≥ 85%
- ⚠️ Review any warnings

### Step 4: Full Scoring Run

Once mapping looks good, run full scoring:

```bash
python score.py \
    --input "Burnout Risk Index™ (BRI-6M).csv" \
    --etalon teste.xlsx \
    --output results/
```

**Expected Output:**

```
======================================================================
🔥 BURNOUT RISK ASSESSMENT SCORING ENGINE
======================================================================

Input: Burnout Risk Index™ (BRI-6M).csv
Etalon: teste.xlsx
Output: results/

[...mapping output as before...]

🔢 Step 4: Converting responses and calculating scores...

📊 Scoring groups initialized:
  BAT subscales: epz=8, dm=5, acc=5, ace=5, pd=5, ps=5
  PSS items: 14
  DASS subscales: d=7, a=7, s=7

✓ Scored 1 respondents
✓ Scores exported to: results/scores.csv

🤖 Step 5: Generating GPT analysis payloads...

✓ GPT payload exported to: results/gpt_payload.json
  1 respondent(s) ready for analysis

✓ Individual payloads exported to: results/payloads/
  1 JSON file(s) created

======================================================================
✅ SCORING COMPLETE
======================================================================

Generated files in results/:
  1. mapping_profile.json - Column mapping details
  2. mapping_report.csv - Human-readable mapping table
  3. scores.csv - Calculated scores for all respondents
  4. gpt_payload.json - GPT-ready analysis input (all respondents)
  5. payloads/ - Individual JSON files per respondent

📊 Next steps:
  - Review scores.csv for calculated results
  - Copy gpt_payload.json content to GPT for interpretation
  - Check mapping_report.csv if results seem unusual
```

### Step 5: Review Scores

Open `results/scores.csv`:

| respondent_index | BAT_epz | BAT_dm | BAT_acc | BAT_ace | BAT_pd | BAT_ps | BAT_total | PSS_total | DASS_depression | DASS_anxiety | DASS_stress | DASS_depression_severity | DASS_anxiety_severity | DASS_stress_severity | missing_BAT | missing_PSS | missing_DASS | invalid_responses |
|------------------|---------|--------|---------|---------|--------|--------|-----------|-----------|-----------------|--------------|-------------|-------------------------|----------------------|---------------------|-------------|-------------|--------------|-------------------|
| 0 | 2.88 | 2.20 | 3.40 | 3.40 | 3.80 | 3.40 | 3.06 | 42 | 6 | 6 | 20 | Normal | Normal | Moderate | 0 | 0 | 0 | 0 |

**Interpretation:**
- **BAT Total: 3.06** - Moderate burnout risk (scale 1-5)
  - Highest: Psychological distress (3.80)
  - Lowest: Mental distance (2.20)
- **PSS Total: 42** - High perceived stress (scale 0-56)
- **DASS:**
  - Depression: 6 (Normal)
  - Anxiety: 6 (Normal)
  - Stress: 20 (Moderate)

**Quality:**
- 0 missing items across all tests
- 0 invalid responses
- 100% completion rate → High data quality

### Step 6: Prepare for GPT Analysis

Open `results/gpt_payload.json`:

```json
[
  {
    "respondent_id": "odb09071969",
    "assessment_date": "2025/12/22 1:10:49 AM GMT+2",
    "metadata": {
      "Username": "bod@lumanari.ro",
      "Nume și prenume": "Oana Berdilă",
      "Vârstă": "56",
      "Genul": "Feminin",
      "Ocupație/Rol": "neurocoach"
    },
    "scores": {
      "BAT": {
        "subscales": {
          "epz_exhaustion": 2.88,
          "dm_mental_distance": 2.2,
          "acc_cognitive_impairment": 3.4,
          "ace_emotional_impairment": 3.4,
          "pd_psychological_distress": 3.8,
          "ps_psychosomatic_complaints": 3.4
        },
        "total": 3.06,
        "scale_range": "1.0 - 5.0 (mean scores)",
        "interpretation_guide": "Higher scores indicate greater burnout risk"
      },
      "PSS": {
        "total": 42,
        "scale_range": "0 - 56 (sum)",
        "interpretation_guide": {
          "0-13": "Low perceived stress",
          "14-26": "Moderate perceived stress",
          "27-40": "High perceived stress",
          "41-56": "Very high perceived stress"
        }
      },
      "DASS": {
        "subscales": {
          "depression": {
            "score": 6,
            "severity": "Normal"
          },
          "anxiety": {
            "score": 6,
            "severity": "Normal"
          },
          "stress": {
            "score": 20,
            "severity": "Moderate"
          }
        }
      }
    },
    "quality_flags": {
      "missing_items": {
        "BAT": 0,
        "PSS": 0,
        "DASS": 0,
        "total": 0
      },
      "invalid_responses": 0,
      "completion_rate": "100.0%",
      "data_quality": "high"
    },
    "gpt_instructions": {
      "task": "Provide a comprehensive psychological assessment interpretation",
      "focus_areas": [
        "Burnout risk level and primary dimensions (BAT)",
        "Perceived stress and coping capacity (PSS)",
        "Emotional distress profile (DASS)",
        "Integration of findings across instruments",
        "Practical recommendations for intervention"
      ],
      "constraints": [
        "This is NOT a clinical diagnosis",
        "Consider cultural and occupational context",
        "Acknowledge any data quality limitations",
        "Use person-first, non-stigmatizing language"
      ]
    }
  }
]
```

### Step 7: GPT Analysis

**Copy the JSON and paste into GPT with this prompt:**

```
I have psychological assessment data from a Romanian burnout screening tool
administered to professionals. Please analyze the following structured data
and provide a comprehensive interpretation.

Pay special attention to:
1. The pattern across BAT subscales (which dimensions are most affected?)
2. The relationship between PSS (perceived stress) and DASS (emotional distress)
3. Occupational context (this person is a neurocoach)
4. Practical, actionable recommendations

Remember: This is NOT a clinical diagnosis. Use person-first, supportive language.

[PASTE gpt_payload.json HERE]
```

**Example GPT Response:**

```markdown
## Burnout Risk Assessment Report

### Respondent Profile
- **ID:** odb09071969
- **Age:** 56 years
- **Gender:** Female
- **Occupation:** Neurocoach
- **Assessment Date:** December 22, 2025

### Overall Assessment
This individual presents with **moderate burnout risk** (BAT Total: 3.06/5.0)
and **very high perceived stress** (PSS: 42/56). While emotional distress
indicators (depression and anxiety) are within normal ranges, stress levels
are in the moderate category.

### Detailed Analysis

#### 1. Burnout Profile (BAT)

**Primary Concern - Psychological Distress (3.80/5.0):**
The highest subscale score indicates significant psychological strain. This
dimension captures feelings of being unable to cope with challenges and a
sense of being overwhelmed.

**Secondary Concerns:**
- Cognitive Impairment (3.40): Difficulties with concentration and decision-making
- Emotional Impairment (3.40): Challenges regulating emotional responses
- Psychosomatic Complaints (3.40): Physical manifestations of stress

**Relative Strengths:**
- Exhaustion (2.88): While elevated, this is the lowest BAT subscale
- Mental Distance (2.20): Relatively preserved engagement with work

**Pattern Interpretation:**
This profile suggests someone who remains engaged with their work (low mental
distance) but is experiencing significant strain in managing the demands.
The elevated psychological distress combined with cognitive and emotional
challenges indicates difficulty maintaining effective coping strategies.

#### 2. Perceived Stress (PSS: 42/56)

**Severity:** Very High

This score places the respondent in the top stress category. Key indicators:
- Frequent feeling of being unable to control important life aspects
- Often feeling overwhelmed by tasks
- Difficulty managing irritations

Given the occupation as a neurocoach, this creates a potential concern for
professional effectiveness and personal well-being sustainability.

#### 3. Emotional Distress (DASS)

**Depression: Normal (6/42)**
No significant depressive symptoms detected.

**Anxiety: Normal (6/42)**
Anxiety levels within expected range.

**Stress: Moderate (20/42)**
Some stress symptoms present but not severe.

**Integration:**
The DASS profile shows a clear pattern: stress is present but hasn't
escalated to clinical levels of anxiety or depression. This is positive
but requires monitoring.

### Cross-Instrument Integration

The pattern across instruments reveals:
1. **High External Demands** (PSS) are creating strain
2. **Burnout is emerging** (BAT) particularly in stress management capacity
3. **Emotional resilience is intact** (DASS) - no mood disorder symptoms

This suggests early-to-moderate stage burnout where intervention could be
highly effective before symptoms progress.

### Recommendations

#### Immediate Actions (Next 2 Weeks)
1. **Stress Reduction:**
   - Identify and reduce/delegate 2-3 controllable stressors
   - Implement daily 10-minute mindfulness practice
   - Ensure 7-8 hours sleep nightly

2. **Cognitive Support:**
   - Use external organization tools (lists, calendar alerts)
   - Break complex tasks into smaller steps
   - Schedule breaks every 90 minutes

3. **Self-Care Audit:**
   - Assess current self-care practices
   - Identify which have been neglected
   - Schedule specific self-care time as non-negotiable

#### Short-Term (Next 1-3 Months)
1. **Professional Boundaries:**
   - Review client load and session scheduling
   - Ensure adequate recovery time between sessions
   - Consider reducing client hours by 10-20% temporarily

2. **Coping Skills Enhancement:**
   - Engage in professional supervision/peer consultation
   - Consider personal therapy/coaching (healers need healing too)
   - Develop emotion regulation strategies (you teach these - apply them!)

3. **Physical Health:**
   - Regular exercise (30 min, 3-5×/week)
   - Nutrition assessment
   - Consider stress biomarker check (cortisol, etc.)

#### Long-Term (3-6 Months)
1. **Career Sustainability:**
   - Evaluate work-life balance
   - Explore practice structure changes
   - Develop sustainable client flow

2. **Personal Development:**
   - Engage in activities purely for enjoyment
   - Cultivate non-work identity and relationships
   - Consider sabbatical or extended break if possible

### Monitoring Plan

Re-assess using the same instruments in:
- **4 weeks:** Check if immediate interventions are working
- **3 months:** Evaluate medium-term progress
- **6 months:** Comprehensive follow-up

**Warning Signs to Watch:**
- Increasing exhaustion or cynicism about work
- Sleep disturbances
- Relationship strain
- Increasing DASS scores (especially depression/anxiety)

### Occupational Context Note

As a neurocoach, you work in a helping profession with high emotional demands.
Common risks include:
- Compassion fatigue
- Vicarious trauma exposure
- Perfectionism and high self-standards
- Difficulty receiving help while giving it

Your relatively low mental distance (2.20) suggests strong work engagement -
a strength, but ensure it doesn't prevent necessary boundary-setting.

### Data Quality
✅ **High Quality Data** (100% completion, 0 invalid responses)
All interpretations based on complete, reliable assessment data.

---

**Important Disclaimer:**
This is a screening assessment, not a clinical diagnosis. If stress symptoms
worsen or significantly impact functioning, please consult a mental health
professional. As a neurocoach, you understand the importance of seeking
support when needed.
```

## Batch Processing Example

If you have multiple Forms exports:

```bash
#!/bin/bash
# process_multiple.sh

ETALON="teste.xlsx"

for CSV_FILE in data/*.csv; do
    BASENAME=$(basename "$CSV_FILE" .csv)
    echo "Processing: $BASENAME"

    python score.py \
        --input "$CSV_FILE" \
        --etalon "$ETALON" \
        --output "results/$BASENAME"

    echo "✓ Completed: $BASENAME"
    echo ""
done

echo "All files processed! Results in results/"
```

## Quality Assurance Checklist

Before trusting results:
- [ ] mapping_report.csv shows 68/68 items mapped
- [ ] No warnings about ambiguous matches
- [ ] Confidence scores mostly ≥ 92%
- [ ] scores.csv has reasonable values (BAT: 1-5, PSS: 0-56, DASS: 0-42)
- [ ] Spot-check 2-3 scores manually by looking at raw responses
- [ ] Quality flags show "high" data quality
- [ ] Invalid responses count is 0 or very low

## Common Issues & Solutions

### Issue: Some scores are None

**Check:** Look at `missing_BAT`, `missing_PSS`, `missing_DASS` columns

**If high:** Respondent didn't answer many questions → Expected

**If low but scores still None:** Conversion failed
- Review `invalid_responses` count
- Check response text format in original CSV
- Update conversion dictionaries if needed

### Issue: Scores seem too high/low

**Verify:**
1. Reverse scoring applied to PSS items marked with 'R'
2. DASS scores are doubled (normal for DASS-21)
3. BAT is mean (not sum) - should be 1-5

**Spot check:**
```python
# Manual calculation example for BAT exhaustion (epz)
bat_epz_items = [2, 3, 3, 3, 2, 3, 2, 3]  # 8 items
mean = sum(bat_epz_items) / len(bat_epz_items)  # Should match BAT_epz in scores.csv
```

### Issue: GPT interpretation doesn't make sense

**Possible causes:**
1. Wrong respondent metadata (check `respondent_id` matches)
2. Quality flags indicate low data quality (high missing/invalid)
3. Unusual response pattern (e.g., all same answer)

**Solution:** Review `quality_flags` and `raw_responses` in payload

## License

Internal use only. Not for distribution.
