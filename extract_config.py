#!/usr/bin/env python3
"""
Script pentru extragerea configurației de scorare din teste.xlsx
Generează scoring_config.json folosit de score_simple.py
"""

import pandas as pd
import json
import sys
from pathlib import Path


def extract_config(excel_path='teste.xlsx', sheet_name='Sheet1', output_path='scoring_config.json'):
    """Extrage configurația de scorare din Excel"""

    print("=" * 70)
    print("📚 EXTRAGERE CONFIGURAȚIE SCORARE DIN EXCEL")
    print("=" * 70)
    print(f"\nInput: {excel_path}")
    print(f"Output: {output_path}\n")

    # Verificare fișier
    if not Path(excel_path).exists():
        print(f"❌ Fișier Excel nu există: {excel_path}")
        sys.exit(1)

    # Citim Excel
    try:
        df = pd.read_excel(excel_path, sheet_name=sheet_name)
        print(f"✓ Excel citit: {len(df)} rânduri")
    except Exception as e:
        print(f"❌ Eroare citire Excel: {e}")
        sys.exit(1)

    # Validare coloane necesare
    required = ['Categorii criterii', 'Items', 'Reverse or not', 'Items/test']
    missing = [col for col in required if col not in df.columns]
    if missing:
        print(f"❌ Coloane lipsă în Excel: {missing}")
        sys.exit(1)

    # Structură configurație
    config = {
        'BAT': {
            'total_items': 33,
            'subscales': {},
            'item_mapping': []
        },
        'PSS': {
            'total_items': 14,
            'reverse_items': [],
            'item_mapping': []
        },
        'DASS': {
            'total_items': 21,
            'subscales': {'d': [], 'a': [], 's': []},
            'item_mapping': []
        }
    }

    # === PROCESARE BAT ===
    print("\n📊 Procesare BAT...")
    bat_items = df[df['Categorii criterii'].str.contains('bat_', na=False, case=False)]

    for idx, row in bat_items.iterrows():
        code = row['Categorii criterii']
        order = int(row['Items/test'])
        item_text = row['Items']

        # Extragem subscala
        parts = code.lower().split('_')
        if parts[1] == 'ss':
            subscale = f"ss_{parts[2]}" if len(parts) >= 3 else 'ss'
        else:
            subscale = parts[1]

        # Adăugăm în mapping (0-indexed pentru Python)
        config['BAT']['item_mapping'].append({
            'position': order - 1,
            'code': code,
            'subscale': subscale,
            'text': item_text
        })

        # Grupăm pe subscale
        if subscale not in config['BAT']['subscales']:
            config['BAT']['subscales'][subscale] = []
        config['BAT']['subscales'][subscale].append(order - 1)

    print(f"  Găsite {len(config['BAT']['item_mapping'])} items BAT")
    for sub, items in config['BAT']['subscales'].items():
        print(f"    {sub}: {len(items)} items")

    # === PROCESARE PSS ===
    print("\n📊 Procesare PSS...")
    pss_items = df[df['Categorii criterii'].str.contains('PSS_', na=False, case=False)]

    for idx, row in pss_items.iterrows():
        code = row['Categorii criterii']
        order = int(row['Items/test'])
        item_text = row['Items']
        reverse = row['Reverse or not']

        is_reverse = pd.notna(reverse) and str(reverse).strip().upper() == 'R'

        config['PSS']['item_mapping'].append({
            'position': order - 1,
            'code': code,
            'text': item_text,
            'reverse': is_reverse
        })

        if is_reverse:
            config['PSS']['reverse_items'].append(order - 1)

    print(f"  Găsite {len(config['PSS']['item_mapping'])} items PSS")
    print(f"    Reverse: {len(config['PSS']['reverse_items'])} items -> poziții {config['PSS']['reverse_items']}")

    # === PROCESARE DASS ===
    print("\n📊 Procesare DASS...")
    dass_items = df[df['Categorii criterii'].str.contains('dass_', na=False, case=False)]

    for idx, row in dass_items.iterrows():
        code = row['Categorii criterii']
        order = int(row['Items/test'])
        item_text = row['Items']

        # Extragem subscala (d/a/s)
        parts = code.lower().split('_')
        subscale = parts[1]

        config['DASS']['item_mapping'].append({
            'position': order - 1,
            'code': code,
            'subscale': subscale,
            'text': item_text
        })

        config['DASS']['subscales'][subscale].append(order - 1)

    print(f"  Găsite {len(config['DASS']['item_mapping'])} items DASS")
    for sub, items in config['DASS']['subscales'].items():
        print(f"    {sub}: {len(items)} items")

    # Validare finală
    total_items = (len(config['BAT']['item_mapping']) +
                   len(config['PSS']['item_mapping']) +
                   len(config['DASS']['item_mapping']))

    print(f"\n📋 Total items: {total_items}")

    if total_items != 68:
        print(f"  ⚠️ ATENȚIE: Așteptam 68 items, am găsit {total_items}")

    # Salvare
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Configurație salvată: {output_path}")
    print(f"\nGata! Acum poți rula:")
    print(f"  python3 score_simple.py --input data.csv --config {output_path}")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Extrage configurația de scorare din Excel')
    parser.add_argument('--excel', default='teste.xlsx', help='Fișier Excel (default: teste.xlsx)')
    parser.add_argument('--sheet', default='Sheet1', help='Nume sheet (default: Sheet1)')
    parser.add_argument('--output', default='scoring_config.json', help='Output JSON (default: scoring_config.json)')

    args = parser.parse_args()

    extract_config(args.excel, args.sheet, args.output)
