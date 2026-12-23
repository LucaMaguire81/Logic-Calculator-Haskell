# Logic Calculator (Haskell)

[![CI](https://github.com/LucaMaguire81/Logic-Calculator-Haskell/actions/workflows/ci.yml/badge.svg)](https://github.com/LucaMaguire81/Logic-Calculator-Haskell/actions/workflows/ci.yml)

A logical calculator in Haskell: it reads logical propositions from standard
input and classifies each one as a **tautology**, a **contradiction** or
**contingent**, for the first practical project of the Functional and Logic
Programming (PFL) course at FEUP.

## Sample output

![Logic Calculator classifying propositions](img/hero.png)

```text
$ ./proj
T          -> TAUTOLOGY
a&F        -> CONTRADICTION
a          -> CONTINGENT
a|!a       -> TAUTOLOGY
!p&!!p     -> CONTRADICTION
p&T|p      -> CONTINGENT
p|!p&q     -> CONTINGENT
p&!p&p     -> CONTRADICTION
!(p&q)|p   -> TAUTOLOGY
```

The first column is the input line, the second the printed classification.

## Features

- **Task 1, a parser for `Prop`**: turns a string into a proposition tree, with
  the precedence and associativity of the grammar (`&` binds tighter than `|`,
  `!` is right recursive, `T`/`F` are constants and `x`, `y`, `p`, `q` are
  variables).
- **Task 2, a classifier**: for each input line, prints `TAUTOLOGY`,
  `CONTRADICTION` or `CONTINGENT` by evaluating the tree over every assignment
  of its variables.
- **Whitespace tolerant**: accepts `a & ( b | c )`, which never changes the
  result of a valid input.
- **Robust input handling**: reads bytes independently of the locale, and
  copes with a UTF-8 byte order mark and Windows line endings.
- **A test harness** with golden tests, parser AST tests and a differential
  oracle of more than 6000 cases.

## Tech stack

- [Haskell](https://www.haskell.org/) with [GHC 9.10.3](https://www.haskell.org/ghc/)
- The parser combinator library from the course (lecture 11), used unchanged.

## How to run

```bash
cd src
ghc -o proj Main.hs
./proj            # type one proposition per line, then Ctrl-D
```

You can also pipe a file: `./proj < input.txt`. Compile only `Main.hs`; the
folder also holds a reference calculator with its own `module Main`, so a
wildcard build such as `ghc *.hs` would clash.

## Tests

GHC and Python 3 are required.

```bash
./tests/run_tests.sh
```

The script builds `src/Main.hs` and runs three suites:

- **Golden tests** compare the program output against fixed expected files
  (`tests/golden/`).
- **Parser AST tests** check the `Prop` tree for known inputs
  (`tests/ast_cases.tsv`).
- **Differential oracle** (`tests/oracle.py`) is an independent parser,
  evaluator and classifier in Python. It feeds thousands of random
  propositions, plain and spaced, to the compiled program and compares the
  classifications.

## Project structure

```text
Logic-Calculator-Haskell/
├── src/
│   ├── Main.hs          # the submission: parser, evaluator, classifier, main
│   ├── Parsing.hs       # parser combinator library (provided, unchanged)
│   └── Calculator.hs    # reference arithmetic calculator (provided)
├── tests/
│   ├── run_tests.sh     # builds and runs every suite
│   ├── oracle.py        # independent implementation (differential test)
│   ├── ast_cases.tsv    # input -> expected Prop tree
│   └── golden/          # input/expected pairs
├── docs/                # English documentation
├── img/                 # images for this README
└── .github/workflows/ci.yml
```

## Design decisions and trade-offs

- **No left recursion.** The grammar is written with `propCont`/`termCont`
  continuations carrying an accumulator, the same trick the reference
  calculator uses for `+` and `*`. A production like `prop ::= prop '|' term`
  would loop forever, because the parser would recurse before consuming input.
- **Precedence from the call order, not from code.** `prop` handles `|`,
  `term` handles `&`, `factor` handles `!` and parentheses. Since each side of a
  `|` is a whole `term`, every `&` on that side is absorbed first, so `a|b&c`
  parses as `a|(b&c)`.
- **Left associativity from the accumulator.** `termCont acc` returns
  `termCont (And acc f)`, so the previous tree stays on the left and `a&b&c`
  becomes `And (And a b) c`.
- **Whitespace is tolerated** even though the grammar does not mention it. The
  statement does not define a result for invalid lines, so accepting spaces can
  never break a valid test, and it avoids failing an input formatted as
  `a | b`. Spaces inside a token are still an error (`a b` is not `a&b`).
- **Variables are ASCII lowercase only.** `satisfy isAsciiLower` is used
  instead of `isLower`, which would also accept `e`, `n` or `a` with accents,
  and `T`/`F` are the only capitals.
- **The whole input must be consumed.** A line is accepted only if the parser
  returns a single result whose leftover is empty, so `TT` is an error instead
  of a tautology.
- **`Nothing -> False` in `eval`.** The environments are built from exactly the
  variables that occur in the proposition, so this branch is never hit in
  practice; returning `False` avoids a crash if it ever is.
- **A `nub` in `table`.** Without it the classification would still be correct,
  but the number of environments would be `2^(occurrences)` instead of
  `2^(distinct variables)`: `p&p&...&p` with 30 occurrences would build `2^30`
  rows instead of 2.
- **`classify` builds the truth table twice on purpose.** Sharing it between the
  two guards keeps the whole list alive and reached about 1.3 GB of peak memory
  with 20 variables, against about 8 MB when the two constructions are
  separate. It is not slower, because `all` and `any` short circuit.
- **`vars` uses an accumulator.** The direct `vars p ++ vars q` is quadratic on
  left-leaning trees; the accumulator makes it linear and returns the same list
  in the same order.
- **Reading in `char8`.** `hSetEncoding stdin char8` maps each byte to one
  `Char`, so no input raises a decoding exception under any locale, and a byte
  order mark or `\r\n` is handled by a small `trim`.

The main trade-off is that the classifier uses brute force over all assignments,
which is exponential in the number of distinct variables. This is fine for the
sizes the project deals with, and keeps the code simple and easy to explain.

## What I learned

Transcribing a grammar into combinators without left recursion, why precedence
falls out of the call hierarchy, how to build a truth table from small
reusable pieces, and why small decisions such as `nub`, an accumulator and not
sharing a lazy list matter for memory and time.

## Attribution

- `src/Parsing.hs`, `src/Calculator.hs` and the project statement come from the
  **PFL course at FEUP** (Pedro Vasconcelos, DCC/FCUP; Jacome Cunha, DEI/FEUP).
- The submission (`src/Main.hs`) and the test harness are the author's own work.

## Author

Lucas Tavares (`LucaMaguire81`), `up202407709`.

## License

Released under the MIT License. See [LICENSE](LICENSE). The parsing library and
the reference calculator come from the course material and remain under their
own terms.

## Documentation

- [Architecture](docs/architecture.md): the three pipeline phases and the
  harness.
- [Features](docs/features.md): the parser contract and the classifier.
- [Contributions](docs/my-contributions.md): what the author wrote.
- [Quality](docs/quality.md): the checks that run on every change.
