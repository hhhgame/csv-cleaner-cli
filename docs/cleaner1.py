"""
CSV Cleaner CLI — Main entry point.

Reads dirty_data.csv, runs each row through a validation pipeline,
and writes surviving rows to clean_data.csv.
"""
import sys
import csv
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
    pipeline = build_pipeline()
    seen: set[tuple] = set()
    valid_rows: list[dict] = []
    with open(input_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, skipinitialspace=True)
        fields = [field.strip() for field in reader.fieldnames if field]
        for row in reader:
            # 1. 过滤掉 key 为 None 的多余列，value 为 None 的替换为空字符串
            cleaned_row = {}
            for k, v in row.items():
                if k is None:
                    continue
                if v is None:
                    cleaned_row[k] = ''
                else:
                    cleaned_row[k] = v
            row = cleaned_row
            # print(row)
            # 2. 构建去重指纹
            result = []
            for k in fields:
                value = row.get(k) or ''
                stripped = value.strip()
                result.append((k, stripped))
            print(result)
            row_key = tuple(result)

           


if __name__ == '__main__':
    clean_csv('csv-cleaner-cli/environment/dirty_data.csv', 'clean_data.csv')
