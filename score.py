#!/usr/bin/env python3
"""
Burnout Risk Assessment Scoring Engine - Main CLI
Score BAT-33, PSS-14, and DASS-21 from Google Forms exports
"""

import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.etalon_loader import EtalonLoader
from src.input_loader import InputLoader
from src.mapper import ColumnMapper
from src.converter import ResponseConverter
from src.scorer import Scorer
from src.payload_gen import PayloadGenerator


def main():
    parser = argparse.ArgumentParser(
        description='Burnout Risk Assessment Scoring Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python score.py --input data.csv --etalon teste.xlsx
  python score.py --input "Burnout Risk Index™ (BRI-6M).csv" --etalon teste.xlsx --output results/
  python score.py --input data.xlsx --etalon teste.xlsx --map-only
        """
    )

    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Google Forms export file (CSV or XLSX)'
    )

    parser.add_argument(
        '--etalon', '-e',
        required=True,
        help='Golden standard Excel file (teste.xlsx)'
    )

    parser.add_argument(
        '--output', '-o',
        default='.',
        help='Output directory for results (default: current directory)'
    )

    parser.add_argument(
        '--map-only',
        action='store_true',
        help='Only perform column mapping, skip scoring'
    )

    parser.add_argument(
        '--sheet',
        default='Sheet1',
        help='Sheet name in etalon file (default: Sheet1)'
    )

    args = parser.parse_args()

    # Validate input files
    if not os.path.exists(args.input):
        print(f"❌ Error: Input file not found: {args.input}")
        sys.exit(1)

    if not os.path.exists(args.etalon):
        print(f"❌ Error: Etalon file not found: {args.etalon}")
        sys.exit(1)

    # Create output directory
    os.makedirs(args.output, exist_ok=True)

    print("=" * 70)
    print("🔥 BURNOUT RISK ASSESSMENT SCORING ENGINE")
    print("=" * 70)
    print(f"\nInput: {args.input}")
    print(f"Etalon: {args.etalon}")
    print(f"Output: {args.output}/")
    print()

    try:
        # Step 1: Load etalon
        print("📚 Step 1: Loading golden standard...")
        etalon_loader = EtalonLoader(args.etalon, args.sheet)
        etalon_items = etalon_loader.load()

        # Step 2: Load input
        print("\n📂 Step 2: Loading input data...")
        input_loader = InputLoader(args.input)
        input_df = input_loader.load()

        # Step 3: Map columns
        print("\n🗺️ Step 3: Mapping columns to items...")
        mapper = ColumnMapper(etalon_loader, input_loader)
        mappings = mapper.map_columns()

        # Export mapping artifacts
        mapping_profile_path = os.path.join(args.output, 'mapping_profile.json')
        mapping_report_path = os.path.join(args.output, 'mapping_report.csv')

        mapper.export_mapping_profile(mapping_profile_path)
        mapper.export_mapping_report(mapping_report_path)

        # Check if we have enough mappings
        mapped_count = mapper.get_mapped_count()
        if mapped_count < 68:
            print(f"\n❌ ERROR: Only {mapped_count}/68 items mapped!")
            print(f"Cannot proceed with scoring. Please review: {mapping_report_path}")
            sys.exit(1)

        if args.map_only:
            print("\n✓ Mapping complete (--map-only flag set, skipping scoring)")
            print("\nGenerated files:")
            print(f"  - {mapping_profile_path}")
            print(f"  - {mapping_report_path}")
            sys.exit(0)

        # Step 4: Convert and score
        print("\n🔢 Step 4: Converting responses and calculating scores...")
        converter = ResponseConverter()
        scorer = Scorer(etalon_items)

        column_mapping = mapper.get_mapping_dict()
        scores_df = scorer.score_all_respondents(input_df, column_mapping, converter)

        # Export scores
        scores_path = os.path.join(args.output, 'scores.csv')
        scores_df.to_csv(scores_path, index=False, encoding='utf-8')
        print(f"✓ Scores exported to: {scores_path}")

        # Step 5: Generate GPT payloads
        print("\n🤖 Step 5: Generating GPT analysis payloads...")
        payload_gen = PayloadGenerator(
            input_df=input_df,
            scores_df=scores_df,
            column_mapping=column_mapping,
            etalon_items=etalon_items,
            meta_columns=input_loader.get_meta_columns()
        )

        payload_path = os.path.join(args.output, 'gpt_payload.json')
        payload_gen.export_json(payload_path)

        # Also export individual payloads
        payloads_dir = os.path.join(args.output, 'payloads')
        payload_gen.export_single_payloads(payloads_dir)

        # Final summary
        print("\n" + "=" * 70)
        print("✅ SCORING COMPLETE")
        print("=" * 70)
        print(f"\nGenerated files in {args.output}/:")
        print(f"  1. mapping_profile.json - Column mapping details")
        print(f"  2. mapping_report.csv - Human-readable mapping table")
        print(f"  3. scores.csv - Calculated scores for all respondents")
        print(f"  4. gpt_payload.json - GPT-ready analysis input (all respondents)")
        print(f"  5. payloads/ - Individual JSON files per respondent")
        print()
        print("📊 Next steps:")
        print("  - Review scores.csv for calculated results")
        print("  - Copy gpt_payload.json content to GPT for interpretation")
        print("  - Check mapping_report.csv if results seem unusual")
        print()

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
