"""
Validation Pipeline for CSV Data Cleaning.

Design Pattern: Chain of Responsibility (Pipeline variant)
Each Validator receives a row dict, returns the cleaned row or None to reject it.
"""

import re
import json
from abc import ABC, abstractmethod
from datetime import datetime


# ──────────────────────────────────────────────
#  Constants
# ──────────────────────────────────────────────

EMAIL_REGEX = re.compile(r'([A-Za-z0-9]+[._-])*[A-Za-z0-9]+@[A-Za-z0-9-]+(\.[A-Z|a-z]{2,})+')
PHONE_REGEX = re.compile(r'^1[34578]\d{9}$')


class Validator(ABC):
    """Base class for all validators in the pipeline."""

    @abstractmethod
    def validate(self, row: dict) -> dict | None:
        """
        Validate and optionally transform a row.
        Returns the cleaned row dict, or None to reject the row.
        """
        pass


class Pipeline:
    """Orchestrates a chain of Validators."""

    def __init__(self):
        self._validators: list[Validator] = []

    def add(self, validator: Validator) -> 'Pipeline':
        self._validators.append(validator)
        return self

    def process(self, row: dict) -> dict | None:
        for v in self._validators:
            row = v.validate(row)
            if row is None:
                return None
        return row


# ──────────────────────────────────────────────
#  Stage 1: Row-level preprocessing
# ──────────────────────────────────────────────

class WhitespaceStripper(Validator):
    """Strip leading/trailing whitespace from all fields."""

    def validate(self, row: dict) -> dict | None:
        return {k: (v.strip() if v else '') for k, v in row.items()}


class EmptyRowFilter(Validator):
    """Reject rows where all fields are empty after stripping."""

    def validate(self, row: dict) -> dict | None:
        if all(v == '' for v in row.values()):
            return None
        return row


class RequiredFieldValidator(Validator):
    """Reject rows missing any of the required fields."""

    def __init__(self, fields: list[str]):
        self._fields = fields

    def validate(self, row: dict) -> dict | None:
        for f in self._fields:
            if not row.get(f):
                return None
        return row


# ──────────────────────────────────────────────
#  Stage 2: Field-level validation & transformation
# ──────────────────────────────────────────────

class NameFormatter(Validator):
    """Convert name to Title Case."""

    def validate(self, row: dict) -> dict | None:
        row['name'] = row['name'].title()
        return row


class AgeValidator(Validator):
    """Validate age is an integer in [0, 120]."""

    def validate(self, row: dict) -> dict | None:
        try:
            age = int(row.get('age', ''))
            if age < 0 or age > 120:
                return None
            row['age'] = str(age)
            return row
        except ValueError:
            return None


class PhoneValidator(Validator):
    """Strip non-digit chars; validate as Chinese mobile number (1[34578]XXXXXXXXX)."""

    def validate(self, row: dict) -> dict | None:
        phone_raw = row.get('phone', '')
        phone_num = re.sub(r'[^0-9]', '', phone_raw)
        if not PHONE_REGEX.fullmatch(phone_num):
            return None
        row['phone'] = phone_num
        return row


class EmailValidator(Validator):
    """Validate basic email format: prefix@domain.tld."""

    def validate(self, row: dict) -> dict | None:
        email = row.get('email', '')
        if not EMAIL_REGEX.fullmatch(email):
            return None
        return row


class DateValidator(Validator):
    """Parse various date formats (including Unix timestamp) and normalize to YYYY-MM-DD."""

    FORMATS = [
        '%Y-%m-%d',
        '%Y/%m/%d',
        '%d-%m-%Y',
        '%d/%m/%Y',
        '%d.%m.%Y',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%d %H:%M:%S',
    ]

    def validate(self, row: dict) -> dict | None:
        date_str = row.get('join_date', '')

        # Try standard string formats first
        for fmt in self.FORMATS:
            try:
                dt = datetime.strptime(date_str, fmt)
                row['join_date'] = dt.strftime('%Y-%m-%d')
                return row
            except ValueError:
                continue

        # Try Unix timestamp (integer or float)
        try:
            ts = float(date_str)
            dt = datetime.utcfromtimestamp(ts)
            row['join_date'] = dt.strftime('%Y-%m-%d')
            return row
        except (ValueError, OSError, OverflowError):
            pass

        return None


class JsonValidator(Validator):
    """Validate JSON and compact-serialize it."""

    def validate(self, row: dict) -> dict | None:
        raw = row.get('metadata', '')
        try:
            parsed = json.loads(raw)
            row['metadata'] = json.dumps(parsed, separators=(',', ':'))
            return row
        except Exception:
            return None
