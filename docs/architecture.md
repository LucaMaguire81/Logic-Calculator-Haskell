# Architecture

The project is a small pipeline in three phases: parse text into a tree,
evaluate the tree over every possible environment, and read the resulting truth
table to pick a classification word.

```text
   text            tree              values             word
"p&!q"   parse    And (Var 'p')     truth table  classify  "CONTINGENT"
                  (Not (Var 'q'))   (all envs)
```

## Repository layout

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
│   └── golden/          # input/expected pairs for the compiled program
├── docs/
└── .github/workflows/ci.yml
```

## The submission

`Main.hs` holds the whole project and is the only file handed in on Codex. It
contains four parts:

- **The `Prop` data type**: a proposition is a tree whose leaves are variables
  (`Var Char`) or constants (`Const Bool`), and whose nodes are `Not`, `And` and
  `Or`.
- **The parser** (`prop`, `term`, `factor` and the `Cont` continuations): a
  direct transcription of the grammar, using the combinators from `Parsing.hs`.
- **The interpreter and classifier** (`eval`, `vars`, `booleans`,
  `environments`, `table`, `classify`): evaluate the tree over every assignment
  of the variables and read the results.
- **The driver** (`main`, `calculator`, `classifyLine`, `trim`): read standard
  input line by line and print one word per line.

## The parser combinators

`Parsing.hs` is the library from lecture 11 and must stay exactly as delivered,
because Codex compiles it together with the student's `Main.hs`. A parser is:

```haskell
newtype Parser a = P (String -> [(a, String)])
```

It maps an input string to a list of `(result, leftover)` pairs: an empty list
means failure, a single pair means success. The combinators used are `char`,
`satisfy`, the alternative `(<|>)` and the `Monad` instance (for `do` notation).

## The grammar

```text
prop     ::= term propCont
propCont ::= '|' term propCont | epsilon
term     ::= factor termCont
termCont ::= '&' factor termCont | epsilon
factor   ::= '!' factor | name | constant | '(' prop ')'
```

The `Cont` continuations carry an accumulator and encode left associativity
without left recursion, exactly as the reference calculator does for `+` and
`*`. Precedence comes from the call order: `|` is handled in `prop`, `&` in
`term`, and `!` and parentheses in `factor`.

## Classification

The truth table is built from small pieces: `vars` collects the variables,
`booleans` enumerates every sequence of `n` booleans, `environments` pairs names
with values, and `table` evaluates the proposition in each environment. Then:

- every row `True` : `TAUTOLOGY`;
- no row `True` : `CONTRADICTION`;
- otherwise : `CONTINGENT`.

## Continuous integration

`.github/workflows/ci.yml` runs three jobs: Markdown lint, a link check, and a
Haskell job that installs GHC and runs `tests/run_tests.sh`.
