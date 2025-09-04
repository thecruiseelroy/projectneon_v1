#!/usr/bin/env python3
import csv

print("Checking CSV file content...")
try:
    with open('memory/medicanhealth_com.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        print(f"Total data rows: {len(rows)}")

        if rows:
            print("\nFirst few rows:")
            for i, row in enumerate(rows[:3], 1):
                url = row.get('url', 'MISSING')
                title = row.get('title', 'MISSING')
                print(f"{i}. {url}")
                print(f"   Title: {title[:50]}...")
                print(f"   Status: {row.get('status', 'MISSING')}")
                print()
        else:
            print("No data rows found!")

except Exception as e:
    print(f"Error reading CSV: {e}")
    # Try reading as plain text
    print("\nRaw file content:")
    try:
        with open('memory/medicanhealth_com.csv', 'r', encoding='utf-8') as f:
            content = f.read()
            print(content[:500])
    except Exception as e2:
        print(f"Error reading raw file: {e2}")
