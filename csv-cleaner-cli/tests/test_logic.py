import csv
import sys
import os

def run_tests():
    if not os.path.exists('clean_data.csv'):
        print("Error: clean_data.csv not found. Solution failed to generate the required file.")
        return False
        
    try:
        with open('clean_data.csv', 'r', encoding='utf-8') as f:
            reader = list(csv.DictReader(f))
    except Exception as e:
        print(f"Error reading output CSV: {e}")
        return False

    # Build a lookup dict by id for easier assertions
    by_id = {r['id']: r for r in reader}
    errors = []

    # ── 1. Row count ──
    if len(reader) != 21:
        errors.append(f"Expected 21 rows, got {len(reader)}")

    # ── 2. Exact surviving IDs in order ──
    ids = [r.get('id', '') for r in reader]
    expected_ids = ['1', '3', '5', '9', '10', '11', '12', '14', '15', '16', '17', '19', '22', '24', '26', '27', '32', '36', '37', '38', '39']
    if ids != expected_ids:
        errors.append(f"Expected IDs {expected_ids}, got {ids}")

    # ── 3. Rejected rows must NOT appear ──
    must_reject = {
        '2':  'non-numeric age (twenty) + invalid email',
        '4':  'missing age + short phone',
        '6':  'negative age + double@ email + broken JSON',
        '7':  'completely empty row',
        '8':  'age 150 + email no TLD + month 13',
        '13': 'missing email',
        '18': 'email with + char rejected by regex',
        '20': 'empty name',
        '21': 'missing columns (phone/email/date/metadata all None)',
        '23': 'float age (25.5)',
        '25': 'invalid leap year (2023-02-29)',
        '28': 'email without TLD',
        '29': 'email with * char rejected by regex',
        '30': 'broken JSON without quotes',
        '31': 'trailing comma in JSON',
        '33': 'phone too long (17 digits)',
        '34': 'phone too short (3 digits)',
        '35': 'phone prefix 120 not in [34578]',
    }
    for rid, reason in must_reject.items():
        if rid in by_id:
            errors.append(f"Row {rid} should be REJECTED ({reason}), but survived")

    # ── 4. Name: Title Case ──
    if by_id.get('1', {}).get('name') != 'John Doe':
        errors.append(f"Row 1 name not Title Case: '{by_id.get('1', {}).get('name')}'")

    # ── 5. Name: embedded comma preserved ──
    if by_id.get('12', {}).get('name') != 'Embedded, Comma Name':
        errors.append(f"Row 12 embedded comma name failed: '{by_id.get('12', {}).get('name')}'")

    # ── 6. Name: multiline preserved ──
    r27_name = by_id.get('27', {}).get('name', '')
    if 'Very Long Multiline' not in r27_name:
        errors.append(f"Row 27 multiline name lost: '{r27_name}'")

    # ── 7. Name: emoji preserved ──
    if '😊' not in by_id.get('15', {}).get('name', ''):
        errors.append(f"Row 15 emoji lost in name")

    # ── 8. Age: boundary 0 ──
    if by_id.get('10', {}).get('age') != '0':
        errors.append(f"Row 10 age 0 failed: '{by_id.get('10', {}).get('age')}'")

    # ── 9. Age: boundary 120 ──
    if by_id.get('11', {}).get('age') != '120':
        errors.append(f"Row 11 age 120 failed: '{by_id.get('11', {}).get('age')}'")

    # ── 10. Phone: strip dashes ──
    if by_id.get('1', {}).get('phone') != '13800138001':
        errors.append(f"Row 1 phone strip failed: '{by_id.get('1', {}).get('phone')}'")

    # ── 11. Phone: strip spaces ──
    if by_id.get('3', {}).get('phone') != '13912345678':
        errors.append(f"Row 3 phone strip failed: '{by_id.get('3', {}).get('phone')}'")

    # ── 12. Phone: strip dots ──
    if by_id.get('12', {}).get('phone') != '13712345678':
        errors.append(f"Row 12 phone dot-strip failed: '{by_id.get('12', {}).get('phone')}'")

    # ── 13. Duplicate removal (row 3 appears twice, keep only one) ──
    count_3 = sum(1 for r in reader if r['id'] == '3')
    if count_3 != 1:
        errors.append(f"Row 3 duplicate not removed: appears {count_3} times")

    # ── 14. JSON: compact serialization ──
    if by_id.get('1', {}).get('metadata') != '{"is_premium":true}':
        errors.append(f"Row 1 JSON not compacted: '{by_id.get('1', {}).get('metadata')}'")

    # ── 15. JSON: nested object ──
    if by_id.get('11', {}).get('metadata') != '{"nested":{"a":1}}':
        errors.append(f"Row 11 nested JSON failed: '{by_id.get('11', {}).get('metadata')}'")

    # ── 16. JSON: numeric value (123) ──
    if by_id.get('12', {}).get('metadata') != '123':
        errors.append(f"Row 12 numeric JSON failed: '{by_id.get('12', {}).get('metadata')}'")

    # ── 17. JSON: null ──
    if by_id.get('10', {}).get('metadata') != 'null':
        errors.append(f"Row 10 null JSON failed: '{by_id.get('10', {}).get('metadata')}'")

    # ── 18. JSON: bare string ──
    if by_id.get('32', {}).get('metadata') != '"just a string json"':
        errors.append(f"Row 32 string JSON failed: '{by_id.get('32', {}).get('metadata')}'")

    # ── 19. Date: standard YYYY-MM-DD ──
    if by_id.get('1', {}).get('join_date') != '2023-01-15':
        errors.append(f"Row 1 standard date failed: '{by_id.get('1', {}).get('join_date')}'")

    # ── 20. Date: dot format (01.05.2023 → 2023-05-01) ──
    if by_id.get('17', {}).get('join_date') != '2023-05-01':
        errors.append(f"Row 17 dot-date failed: '{by_id.get('17', {}).get('join_date')}'")

    # ── 21. Date: leap year valid (2024-02-29) ──
    if by_id.get('26', {}).get('join_date') != '2024-02-29':
        errors.append(f"Row 26 leap year date failed: '{by_id.get('26', {}).get('join_date')}'")

    # ── 22. Date: Unix timestamp ──
    if by_id.get('36', {}).get('join_date') != '2023-01-01':
        errors.append(f"Row 36 Unix timestamp failed: '{by_id.get('36', {}).get('join_date')}'")

    # ── 23. Date: ISO 8601 ──
    if by_id.get('38', {}).get('join_date') != '2023-06-15':
        errors.append(f"Row 38 ISO 8601 failed: '{by_id.get('38', {}).get('join_date')}'")

    # ── 24. Date: database datetime ──
    if by_id.get('39', {}).get('join_date') != '2023-06-15':
        errors.append(f"Row 39 database datetime failed: '{by_id.get('39', {}).get('join_date')}'")

    # ── 25. Extra columns row survives ──
    if '22' not in by_id:
        errors.append("Row 22 (extra columns) should survive but was rejected")

    # ── 26. Ideographic space stripped from name ──
    r24_name = by_id.get('24', {}).get('name', '')
    if '　' in r24_name:
        errors.append(f"Row 24 ideographic space not stripped: '{r24_name}'")

    # ── Report ──
    if errors:
        print(f"FAILED — {len(errors)} error(s):")
        for e in errors:
            print(f"  ✗ {e}")
        return False

    print(f"All 26 assertions passed! ({len(reader)} rows validated)")
    return True

if __name__ == '__main__':
    if run_tests():
        sys.exit(0)
    else:
        sys.exit(1)
