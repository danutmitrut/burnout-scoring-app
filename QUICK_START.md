# Quick Start Guide - 5 Minutes to First Results

## Prerequisites (30 seconds)

```bash
pip install -r requirements.txt
```

## Run Scoring (10 seconds)

```bash
python score.py --input "Burnout Risk Index™ (BRI-6M).csv" --etalon teste.xlsx
```

## Review Results (2 minutes)

### 1. Check Mapping Quality
Open `mapping_report.csv` - verify all 68 items mapped.

### 2. Review Scores
Open `scores.csv`:
- **BAT_total**: 1-5 scale (higher = more burnout)
- **PSS_total**: 0-56 scale (higher = more stress)
- **DASS_***: Severity categories displayed

### 3. Get GPT Interpretation
Copy `gpt_payload.json` to GPT with prompt:

```
Analyze this psychological assessment data and provide interpretation:

[PASTE JSON HERE]
```

## Done! 🎉

You now have:
- ✅ Validated scores
- ✅ Quality metrics
- ✅ GPT-ready payload

## Common Commands

```bash
# Check mapping only (no scoring)
python score.py --input data.csv --etalon teste.xlsx --map-only

# Specify output directory
python score.py --input data.csv --etalon teste.xlsx --output results/

# Get help
python score.py --help
```

## Output Files Cheat Sheet

| File | What It Is | When To Use |
|------|-----------|-------------|
| `mapping_report.csv` | Column → item mapping table | Verify mapping worked |
| `scores.csv` | Calculated scores | Review results, stats |
| `gpt_payload.json` | Structured data for GPT | Get interpretations |

## Score Interpretation Quick Reference

### BAT (Burnout Assessment Tool)
- **Range:** 1.0 - 5.0 (mean)
- **1.0-2.0:** Low burnout risk
- **2.0-3.5:** Moderate burnout risk
- **3.5-5.0:** High burnout risk

### PSS (Perceived Stress Scale)
- **Range:** 0 - 56 (sum)
- **0-13:** Low stress
- **14-26:** Moderate stress
- **27-40:** High stress
- **41-56:** Very high stress

### DASS (Depression Anxiety Stress Scales)
Severity shown directly in `DASS_*_severity` columns:
- Normal
- Mild
- Moderate
- Severe
- Extremely Severe

## Troubleshooting (1 minute)

### Problem: "Only X/68 items mapped"
**Solution:** Check `mapping_report.csv` for UNMAPPED items. Forms text might not match etalon.

### Problem: Scores are None
**Solution:** Check `invalid_responses` column in `scores.csv`. Response text might not match conversion scale.

### Problem: Unexpected scores
**Solution:** Spot-check 2-3 calculations manually against raw responses in input file.

## Need More Help?

- **Detailed Guide:** Read [USAGE.md](USAGE.md)
- **How It Works:** Read [ARCHITECTURE.md](ARCHITECTURE.md)
- **Full Example:** Read [EXAMPLE_WORKFLOW.md](EXAMPLE_WORKFLOW.md)

---

**That's it!** You're ready to score burnout assessments.
