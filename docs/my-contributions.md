# Contributions

This is an individual project: the first practical project of the PFL course at
FEUP, submitted by Lucas Tavares (`up202407709`).

## What the author wrote

- **`src/Main.hs`**, the submission: the `Prop` data type, the parser for the
  grammar of Task 1, the evaluator and truth-table helpers of Task 2, the
  `classify` function, and the `main` driver with its input handling.
- **The test harness**: `tests/run_tests.sh`, `tests/oracle.py`,
  `tests/ast_cases.tsv` and the golden files in `tests/golden/`. The oracle is
  an independent implementation in Python used for the differential test.

## What comes from elsewhere

- **`src/Parsing.hs`**, the parser combinator library from lecture 11, is
  provided by the course and must be reused unchanged.
- **`src/Calculator.hs`**, the arithmetic calculator from lecture 11, is the
  reference example the project is based on. It is included for reference and is
  not part of the submission.
- The project statement and the lecture material come from the PFL course at
  FEUP (Pedro Vasconcelos, DCC/FCUP; Jacome Cunha, DEI/FEUP).

## What this repository adds

Beyond the course deliverable, this repository adds English documentation, a
single runner for the test suites, an independent Python oracle for the
differential test, and continuous integration that installs GHC and runs the
whole harness on every change.
