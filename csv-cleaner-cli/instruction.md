# Benchmark Task: CSV Data Cleaner

## Objective
Write a Python command-line utility to clean a messy CSV file containing user data.

## Requirements

You are provided with a file called `environment/dirty_data.csv`.
Your script should read this file, process the records according to the rules below, and output a new file named `clean_data.csv` in the current working directory.

### Header
The CSV contains the following fields: `id,name,age,phone,email,join_date,metadata`.

### Cleaning Rules

1. **Whitespace**: Strip all leading and trailing whitespaces from all fields.
2. **Empty Rows**: Remove any completely empty rows.
3. **Duplicates**: Remove exact duplicate rows (keep only the first occurrence).
4. **Missing Values**: Drop the entire row if either `id`, `name`, `email` or `phone` is missing (empty string after stripping).
5. **Data Formatting & Validation**:
   - `name`: Must be properly capitalized (Title Case).
   - `age`: Must be a valid integer between `0` and `120`. If the age is missing, non-numeric (e.g., "twenty"), or out of this range, drop the entire row.
   - `phone`: Remove any non-numeric characters (e.g., `+`, `-`, `(`, `)`, spaces or letters). If the resulting strictly numeric string length is between 10 and 15 digits (inclusive), store this pure numeric string in the `phone` field. Otherwise, drop the entire row.
   - `email`: Must be a valid email format (at least containing an `@` symbol with both prefix and domain). Drop the row if invalid.
   - `join_date`: Must be output strictly in `YYYY-MM-DD` format. The input varies (e.g., `YYYY/MM/DD` or `DD-MM-YYYY`). You should attempt to parse it. If it is completely unparseable or represents an invalid date, drop the row.
   - `metadata`: Must be a valid JSON string. Try to parse it. If parsing fails, drop the row. If valid, format it compactly (without unnecessary whitespaces, e.g. `{"key":"value"}`) using standard JSON serialization and store it back.

## Execution
Your script should be able to run via a shell script `./solution/solve.sh`. 
There are no external dependencies allowed other than the standard Python 3.x library (e.g., `csv`, `datetime`, `re`, `json`). **Do not use pandas**.

## Expected Output
A well-formatted `clean_data.csv` file using standard comma separators, containing only the valid records that survived the cleaning process.
