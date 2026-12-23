# Features

The project has two tasks, both implemented in `src/Main.hs`.

## Task 1: a parser for `Prop`

The parser turns a string into a `Prop` tree. It follows the grammar from the
statement exactly, including its precedence and associativity:

- `|` (disjunction) is the weakest operator;
- `&` (conjunction) binds tighter than `|`;
- `!` (negation) binds tightest, and is right recursive, so `!!a` is `Not (Not a)`;
- `T` and `F` are the boolean constants; variable names are single lowercase
  letters (`x`, `y`, `p`, `q`, ...).

Examples, straight from the statement:

| Input | Value |
| --- | --- |
| `a&b` | `And (Var 'a') (Var 'b')` |
| `a&b&c` | `And (And (Var 'a') (Var 'b')) (Var 'c')` |
| `a&b\|c` | `Or (And (Var 'a') (Var 'b')) (Var 'c')` |
| `a&(b\|c)` | `And (Var 'a') (Or (Var 'b') (Var 'c'))` |
| `!a\|a` | `Or (Not (Var 'a')) (Var 'a')` |
| `T&!b` | `And (Const True) (Not (Var 'b'))` |

The parser also tolerates whitespace between tokens (`a & ( b | c )`), which the
grammar does not mention but which never changes the result of a valid input.

## Task 2: a classifier

The program reads one proposition per line from standard input and prints, for
each line, one of three words:

| Output | Meaning |
| --- | --- |
| `TAUTOLOGY` | true for every assignment of the variables |
| `CONTRADICTION` | false for every assignment of the variables |
| `CONTINGENT` | depends on the assignment |

A line that is not a valid proposition, or that has trailing text after a valid
proposition, prints `parse error; try again`.

## Robustness

Reading is done with `hSetEncoding stdin char8`, so each byte maps to one `Char`
in the range 0 to 255 and no input can raise a decoding exception, whatever the
locale or the encoding. A UTF-8 byte order mark and Windows line endings
(`\r\n`) are handled by a small `trim` so that the first and last lines still
parse correctly.

## The test harness

- **Golden tests** compare the compiled program's output against fixed expected
  files, including the statement's example and edge cases.
- **Parser AST tests** check the `Prop` tree produced for known inputs.
- **Differential oracle** (`tests/oracle.py`) is an independent parser,
  evaluator and classifier written in Python. It generates thousands of random
  propositions, in plain and in spaced form, and compares the classifications
  produced by the compiled Haskell program.
