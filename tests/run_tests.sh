#!/usr/bin/env bash
#
# Build the calculator and run every test suite:
#   1. golden tests (fixed input files compared against expected output)
#   2. parser AST tests (the Prop tree produced for known inputs)
#   3. differential oracle (an independent implementation in Python)
#
# The script exits non-zero if anything fails.

set -u

# Always run from the repository root, wherever the script is invoked from.
cd "$(dirname "$0")/.."

ghc_bin=${GHC:-ghc}
fail=0

# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
outdir=$(mktemp -d)
trap 'rm -rf "$outdir"' EXIT

echo "== Building src/Main.hs =="
if ! "$ghc_bin" -isrc -outputdir "$outdir" -o "$outdir/proj" src/Main.hs; then
  echo "BUILD FAILED"
  exit 1
fi
proj="$outdir/proj"
echo

# ---------------------------------------------------------------------------
# 1. Golden tests
# ---------------------------------------------------------------------------
echo "== Golden tests =="
for input in tests/golden/*.in; do
  base=${input%.in}
  name=$(basename "$base")
  expected=$(cat "$base.out")
  actual=$("$proj" < "$input")
  if [ "$actual" = "$expected" ]; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    diff -u "$base.out" <(printf '%s\n' "$actual") || true
    fail=1
  fi
done
echo

# ---------------------------------------------------------------------------
# 2. Parser AST tests
# ---------------------------------------------------------------------------
echo "== Parser AST tests =="
inputs=$(awk -F'\t' 'NF { printf "\"%s\",", $1 }' tests/ast_cases.tsv)
expr="mapM_ (putStrLn . show . fst . head . (\\s -> parse prop s)) [${inputs%,}]"
expected=$(awk -F'\t' 'NF { print $2 }' tests/ast_cases.tsv)
actual=$("$ghc_bin" -isrc -e "$expr" src/Main.hs 2>/dev/null)
if [ "$actual" = "$expected" ]; then
  echo "PASS ast_cases ($(printf '%s\n' "$expected" | wc -l | tr -d ' ') cases)"
else
  echo "FAIL ast_cases"
  diff -u <(printf '%s\n' "$expected") <(printf '%s\n' "$actual") || true
  fail=1
fi
echo

# ---------------------------------------------------------------------------
# 3. Differential oracle
# ---------------------------------------------------------------------------
echo "== Differential oracle =="
if ! python3 tests/oracle.py "$proj"; then
  fail=1
fi
echo

if [ "$fail" -ne 0 ]; then
  echo "TESTS FAILED"
  exit 1
fi
echo "ALL TESTS PASSED"
