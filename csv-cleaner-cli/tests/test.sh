#!/bin/bash

echo "Starting evaluation process..."

# 1. Run the solution
echo "Executing solution (./solution/solve.sh)..."
bash ./solution/solve.sh
SOLVE_EXIT=$?

if [ $SOLVE_EXIT -ne 0 ]; then
    echo "[X] script execution failed with exit code $SOLVE_EXIT."
    echo ""
    echo "Exit code: $SOLVE_EXIT"
    exit $SOLVE_EXIT
fi

echo "[✓] Solution executed successfully."
echo ""

# 2. Run the validator to ensure data fidelity
echo "Running data validation tests (tests/test_logic.py)..."
python3 tests/test_logic.py
VALIDATE_EXIT=$?

if [ $VALIDATE_EXIT -eq 0 ]; then
    echo "[✓] Evaluation Passed!"
else
    echo "[X] Evaluation Failed due to logical flaws."
fi

echo ""
echo "Exit code: $VALIDATE_EXIT"
exit $VALIDATE_EXIT
