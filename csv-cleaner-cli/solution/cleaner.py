"""
CSV Cleaner CLI — Main entry point.

Reads dirty_data.csv, runs each row through a validation pipeline,
and writes surviving rows to clean_data.csv.
"""

import csv
import os
from validators import (
    Pipeline,
    WhitespaceStripper,
    EmptyRowFilter,
    RequiredFieldValidator,
    NameFormatter,
    AgeValidator,
    PhoneValidator,
    EmailValidator,
    DateValidator,
    JsonValidator,
)


def build_pipeline() -> Pipeline:
    """Assemble the cleaning pipeline in order."""
    return (
        Pipeline()
        .add(WhitespaceStripper())
        .add(EmptyRowFilter())
        .add(RequiredFieldValidator(['id', 'name', 'email', 'phone']))
        .add(NameFormatter())
        .add(AgeValidator())
        .add(PhoneValidator())
        .add(EmailValidator())
        .add(DateValidator())
        .add(JsonValidator())
    )


def clean_csv(input_path: str, output_path: str) -> None:
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input file '{input_path}' not found.")

    pipeline = build_pipeline()
    seen: set[tuple] = set()
    valid_rows: list[dict] = []

    with open(input_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, skipinitialspace=True)
        fields = [field.strip() for field in reader.fieldnames if field]

        for row in reader:
            # Skip extra columns (key=None from csv.DictReader)
            row = {k: (v if v is not None else '') for k, v in row.items() if k is not None}

            # Dedup
            row_key = tuple((k, row.get(k, '').strip()) for k in fields)
            if row_key in seen:
                continue
            seen.add(row_key)

            # Run through pipeline
            result = pipeline.process(row)
            if result is None:
                continue

            # Align output to header fields only
            valid_rows.append({k: result.get(k, '') for k in fields})

    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(valid_rows)


if __name__ == '__main__':
    try:
        clean_csv('environment/dirty_data.csv', 'clean_data.csv')
    except FileNotFoundError as e:
        print(f"Error: {e}")
        exit(1)
