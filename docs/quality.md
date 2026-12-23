# Quality

This document describes the checks that run on every change and the known
limitations.

## Continuous integration

`.github/workflows/ci.yml` runs three jobs:

| Job | Tool | Scope |
| --- | --- | --- |
| Markdown lint | `markdownlint-cli2` | All Markdown files |
| Link check | `lychee` | All Markdown files |
| Haskell build and tests | GHC 9.10.3 | `tests/run_tests.sh` |

The Haskell job installs GHC and runs `tests/run_tests.sh`, which builds
`src/Main.hs` and runs every suite. The script exits non-zero if the build fails
or any case fails.

## Tests

`tests/run_tests.sh` runs three suites:

- **Golden tests**: the compiled program is run on each `tests/golden/*.in` and
  its output is compared against the matching `.out` (the statement's example,
  spacing and constants, and invalid inputs).
- **Parser AST tests**: a single `ghc -e` call parses `tests/ast_cases.tsv` and
  prints the resulting `Prop` trees, which are compared against the expected
  ones.
- **Differential oracle**: `tests/oracle.py` is an independent implementation
  (its own parser, evaluator and classifier) that generates 3000 random
  propositions, each written plainly and with extra spaces, and compares the
  classifications with the compiled program over more than 6000 cases.

## Repository hygiene

- The course statement and the lecture material (PDF) are not published; the
  `.gitignore` excludes the `Docs/` directory so they cannot be added by
  accident.
- GHC build artefacts (`.hi`, `.o`, `dist/`) and the compiled executable are
  ignored.
- The personal repository has a clean history and does not include any external
  repository's history.

## Known limitations

- The behaviour on invalid lines is not defined by the statement; the program
  prints `parse error; try again`, the message used by the reference
  calculator.
- The program uses brute force over all variable assignments, which is
  exponential in the number of distinct variables. This is fine for the sizes
  the project deals with, and the `nub` in `table` keeps `p&p&...&p` at two
  environments.
- The parser is hand written with combinators, so it is not a benchmark for
  parser performance on very long inputs.
