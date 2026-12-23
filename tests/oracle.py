#!/usr/bin/env python3
"""Differential oracle for the Haskell logic calculator.

This script is an independent implementation of the PFL project grammar. It has
its own parser, evaluator and classifier, written from scratch so that it shares
no code with the Haskell submission. It then generates thousands of random
propositions, runs the compiled Haskell program on all of them in a single batch
and compares the classifications.

Agreement across thousands of random cases checks the parser's precedence,
associativity and negation, and the classifier, at once.

Usage:
    python3 tests/oracle.py path/to/proj
"""

import itertools
import random
import subprocess
import sys

# ---------------------------------------------------------------------------
# Abstract syntax tree. Nodes are tuples:
#   ('const', bool) ('var', 'a') ('not', p) ('and', p, q) ('or', p, q)
# ---------------------------------------------------------------------------


class ParseError(Exception):
    """Raised when a string is not a valid proposition."""


class Parser:
    """A recursive descent parser for the project grammar.

        prop     ::= term propCont
        propCont ::= '|' term propCont | epsilon
        term     ::= factor termCont
        termCont ::= '&' factor termCont | epsilon
        factor   ::= '!' factor | name | constant | '(' prop ')'
    """

    def __init__(self, s):
        self.s = s
        self.i = 0

    def skip_ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def parse(self):
        p = self.prop()
        self.skip_ws()
        if self.i != len(self.s):
            raise ParseError
        return p

    def prop(self):
        self.skip_ws()
        return self.prop_cont(self.term())

    def prop_cont(self, acc):
        save = self.i
        self.skip_ws()
        if self.peek() == "|":
            self.i += 1
            self.skip_ws()
            return self.prop_cont(("or", acc, self.term()))
        self.i = save
        return acc

    def term(self):
        return self.term_cont(self.factor())

    def term_cont(self, acc):
        save = self.i
        self.skip_ws()
        if self.peek() == "&":
            self.i += 1
            self.skip_ws()
            return self.term_cont(("and", acc, self.factor()))
        self.i = save
        return acc

    def factor(self):
        c = self.peek()
        if c == "!":
            self.i += 1
            self.skip_ws()
            return ("not", self.factor())
        if c == "(":
            self.i += 1
            p = self.prop()
            self.skip_ws()
            if self.peek() != ")":
                raise ParseError
            self.i += 1
            return p
        if c and c.isascii() and c.islower():
            self.i += 1
            return ("var", c)
        if c in ("T", "F"):
            self.i += 1
            return ("const", c == "T")
        raise ParseError


def parse(text):
    return Parser(text).parse()


# ---------------------------------------------------------------------------
# Evaluation and classification
# ---------------------------------------------------------------------------


def variables(p, acc):
    kind = p[0]
    if kind == "const":
        return acc
    if kind == "var":
        return acc + [p[1]]
    if kind == "not":
        return variables(p[1], acc)
    return variables(p[2], variables(p[1], acc))


def evaluate(p, env):
    kind = p[0]
    if kind == "const":
        return p[1]
    if kind == "var":
        return env[p[1]]
    if kind == "not":
        return not evaluate(p[1], env)
    if kind == "and":
        return evaluate(p[1], env) and evaluate(p[2], env)
    return evaluate(p[1], env) or evaluate(p[2], env)


def classify(p):
    names = sorted(set(variables(p, [])))
    results = [
        evaluate(p, dict(zip(names, row)))
        for row in itertools.product((False, True), repeat=len(names))
    ]
    if all(results):
        return "TAUTOLOGY"
    if not any(results):
        return "CONTRADICTION"
    return "CONTINGENT"


# ---------------------------------------------------------------------------
# Rendering (to generate the random strings the program is fed)
# ---------------------------------------------------------------------------

PREC = {"or": 1, "and": 2, "not": 3, "var": 4, "const": 4}


def render(p, min_prec=0):
    """Render a tree to a string, adding parentheses only where needed."""
    kind = p[0]
    if kind == "var":
        s = p[1]
    elif kind == "const":
        s = "T" if p[1] else "F"
    elif kind == "not":
        inner = render(p[1], 3)
        s = "!" + (("(" + inner + ")") if PREC[p[1][0]] < 3 else inner)
    else:
        op = "&" if kind == "and" else "|"
        left = render(p[1], PREC[kind])
        right = render(p[2], PREC[kind] + 1)
        s = left + op + right
    return "(" + s + ")" if PREC[kind] < min_prec else s


def spaced(text):
    """Same proposition with optional whitespace around the operators."""
    return text.replace("!", "! ").replace("&", " & ").replace("|", " | ")


def random_prop(depth, names):
    if depth <= 0 or random.random() < 0.3:
        if random.random() < 0.8:
            return ("var", random.choice(names))
        return ("const", random.random() < 0.5)
    r = random.random()
    if r < 0.3:
        return ("not", random_prop(depth - 1, names))
    if r < 0.65:
        return ("and", random_prop(depth - 1, names), random_prop(depth - 1, names))
    return ("or", random_prop(depth - 1, names), random_prop(depth - 1, names))


# ---------------------------------------------------------------------------
# Fixed cases
# ---------------------------------------------------------------------------

FIXED = [
    "T", "F", "a", "!a", "a|!a", "a&!a", "a&F", "p&T|p", "p|!p&q",
    "p&!p&p", "!(p&q)|p", "!T|T", "!a&!b|a|b", "a|T&F", "F&a|T",
    "((((a))))", "!!!q", "(a|b)&!(a|b)", "x|y&z", "a & ( b | c )",
]

# Inputs that must be rejected. Their expected output is the error message.
INVALID = ["a&", "TT", "A", "(", ")", "a b", "", "a|", "&a", "!", "()", "t?"]


def run(binary, lines):
    data = "\n".join(lines)
    proc = subprocess.run(
        [binary], input=data, capture_output=True, text=True
    )
    if proc.returncode != 0:
        raise SystemExit("program exited with code %d\n%s" % (proc.returncode, proc.stderr))
    if proc.stderr.strip():
        raise SystemExit("program wrote to stderr:\n%s" % proc.stderr)
    out = proc.stdout.splitlines()
    if len(out) != len(lines):
        raise SystemExit("expected %d output lines, got %d" % (len(lines), len(out)))
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: oracle.py path/to/proj")
    binary = sys.argv[1]

    random.seed(20261113)

    cases = []          # (input string, expected output)
    for text in FIXED:
        cases.append((text, classify(parse(text))))
    for text in INVALID:
        cases.append((text, "parse error; try again"))

    n_random = 3000
    for _ in range(n_random):
        tree = random_prop(depth=5, names="abcd")
        plain = render(tree)
        expected = classify(tree)
        cases.append((plain, expected))
        cases.append((spaced(plain), expected))

    inputs = [c[0] for c in cases]
    expected = [c[1] for c in cases]
    actual = run(binary, inputs)

    mismatches = [
        (i, inputs[i], expected[i], actual[i])
        for i in range(len(cases))
        if expected[i] != actual[i]
    ]
    if mismatches:
        print("FAIL %d/%d cases differ" % (len(mismatches), len(cases)))
        for i, inp, exp, got in mismatches[:20]:
            print("  line %d: %r -> expected %s, got %s" % (i + 1, inp, exp, got))
        sys.exit(1)

    print(
        "PASS %d cases (%d random, %d fixed, %d invalid)"
        % (len(cases), 2 * n_random, len(FIXED), len(INVALID))
    )


if __name__ == "__main__":
    main()
