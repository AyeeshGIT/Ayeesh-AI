
import re

# ==========================================
# TOKENIZER
# ==========================================

def tokenize(expression):
    pattern = r'forall|exists|[A-Za-z_]\w*|[¬~!∧&∨|→↔()¬,]'
    tokens = re.findall(pattern, expression)
    return tokens


# ==========================================
# PARSER
# ==========================================

class Parser:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse(self):
        return self.parse_iff()

    def parse_iff(self):
        left = self.parse_implies()

        while self.peek() == '↔':
            self.consume()
            right = self.parse_implies()
            left = ('iff', left, right)

        return left

    def parse_implies(self):
        left = self.parse_or()

        if self.peek() == '→':
            self.consume()
            right = self.parse_implies()
            return ('implies', left, right)

        return left

    def parse_or(self):
        left = self.parse_and()

        while self.peek() in ('∨', '|'):
            self.consume()
            right = self.parse_and()
            left = ('or', left, right)

        return left

    def parse_and(self):
        left = self.parse_unary()

        while self.peek() in ('∧', '&'):
            self.consume()
            right = self.parse_unary()
            left = ('and', left, right)

        return left

    def parse_unary(self):
        token = self.peek()

        if token in ('¬', '~', '!'):
            self.consume()
            return ('not', self.parse_unary())

        if token in ('forall', 'exists'):
            quantifier = self.consume()
            variable = self.consume()

            if self.peek() == '.':
                self.consume()

            return (
                quantifier,
                variable,
                self.parse_unary()
            )

        if token == '(':
            self.consume()
            expression = self.parse()
            if self.consume() != ')':
                raise ValueError("Missing closing parenthesis")
            return expression

        return self.parse_atom()

    def parse_atom(self):
        name = self.consume()

        if name is None or name in ('→', '↔', '∧', '∨', ')'):
            raise ValueError("Invalid predicate")

        if self.peek() == '(':
            self.consume()
            args = []

            while self.peek() != ')':
                args.append(self.consume())

                if self.peek() == ',':
                    self.consume()
                elif self.peek() != ')':
                    raise ValueError("Invalid predicate arguments")

            self.consume()
            return ('atom', name, *[('var', x) for x in args])

        return ('atom', name)


# ==========================================
# ELIMINATE IMPLICATIONS
# ==========================================

def eliminate_implications(f):
    op = f[0]

    if op == 'implies':
        a = eliminate_implications(f[1])
        b = eliminate_implications(f[2])
        return ('or', ('not', a), b)

    if op == 'iff':
        a = eliminate_implications(f[1])
        b = eliminate_implications(f[2])

        return (
            'and',
            ('or', ('not', a), b),
            ('or', ('not', b), a)
        )

    if op in ('and', 'or'):
        return (
            op,
            eliminate_implications(f[1]),
            eliminate_implications(f[2])
        )

    if op == 'not':
        return ('not', eliminate_implications(f[1]))

    if op in ('forall', 'exists'):
        return (op, f[1], eliminate_implications(f[2]))

    return f


# ==========================================
# MOVE NEGATIONS INWARD
# ==========================================

def move_negations_inward(f, neg=False):
    op = f[0]

    if op == 'not':
        return move_negations_inward(f[1], not neg)

    if op in ('forall', 'exists'):
        new_op = op

        if neg:
            new_op = 'exists' if op == 'forall' else 'forall'

        return (
            new_op,
            f[1],
            move_negations_inward(f[2], neg)
        )

    if op in ('and', 'or'):
        new_op = op

        if neg:
            new_op = 'or' if op == 'and' else 'and'

        return (
            new_op,
            move_negations_inward(f[1], neg),
            move_negations_inward(f[2], neg)
        )

    if op == 'atom':
        return ('not', f) if neg else f

    return f


# ==========================================
# STANDARDIZE VARIABLES APART
# ==========================================

def substitute_term(t, old, new):
    if not isinstance(t, tuple):
        return new if t == old else t

    if t[0] == 'var':
        return new if t[1] == old else t

    return t


def substitute(f, old, new):
    op = f[0]

    if op == 'atom':
        return (
            'atom', f[1],
            *[substitute_term(t, old, new) for t in f[2:]]
        )

    if op == 'not':
        return ('not', substitute(f[1], old, new))

    if op in ('and', 'or'):
        return (
            op,
            substitute(f[1], old, new),
            substitute(f[2], old, new)
        )

    if op in ('forall', 'exists'):
        if f[1] == old:
            return f

        return (op, f[1], substitute(f[2], old, new))

    return f


def standardize_variables_apart(f):
    counter = 0

    def rename(expr, env):
        nonlocal counter
        op = expr[0]

        if op in ('forall', 'exists'):
            counter += 1
            old = expr[1]
            new = f'v{counter}'

            new_env = env.copy()
            new_env[old] = ('var', new)

            return (op, new, rename(expr[2], new_env))

        if op == 'atom':
            return (
                'atom', expr[1],
                *[
                    env.get(t[1], t) if isinstance(t, tuple)
                    and t[0] == 'var' else t
                    for t in expr[2:]
                ]
            )

        if op == 'not':
            return ('not', rename(expr[1], env))

        if op in ('and', 'or'):
            return (op, rename(expr[1], env),
                    rename(expr[2], env))

        return expr

    return rename(f, {})


# ==========================================
# MOVE QUANTIFIERS TO FRONT
# ==========================================

def move_quantifiers_to_front(f):
    op = f[0]

    if op in ('forall', 'exists'):
        prefix, matrix = move_quantifiers_to_front(f[2])
        return [(op, f[1])] + prefix, matrix

    if op in ('and', 'or'):
        p1, m1 = move_quantifiers_to_front(f[1])
        p2, m2 = move_quantifiers_to_front(f[2])
        return p1 + p2, (op, m1, m2)

    return [], f


# ==========================================
# SKOLEMIZATION
# ==========================================

def skolemize(prefix, matrix):
    universal = []
    counter = 0

    for quantifier, variable in prefix:

        if quantifier == 'forall':
            universal.append(variable)

        else:
            counter += 1

            if not universal:
                skolem = ('const', f'Sk{counter}')
            else:
                skolem = (
                    'func',
                    f'Sk{counter}',
                    *[('var', x) for x in universal]
                )

            matrix = substitute(matrix, variable, skolem)

    return matrix


# ==========================================
# DISTRIBUTE OR OVER AND
# ==========================================

def distribute_or_over_and(f):
    op = f[0]

    if op not in ('and', 'or'):
        return f

    a = distribute_or_over_and(f[1])
    b = distribute_or_over_and(f[2])

    if op == 'and':
        return ('and', a, b)

    if a[0] == 'and':
        return distribute_or_over_and((
            'and',
            ('or', a[1], b),
            ('or', a[2], b)
        ))

    if b[0] == 'and':
        return distribute_or_over_and((
            'and',
            ('or', a, b[1]),
            ('or', a, b[2])
        ))

    return ('or', a, b)


# ==========================================
# PRINT CNF
# ==========================================

def format_term(t):
    if t[0] in ('var', 'const'):
        return t[1]

    if t[0] == 'func':
        return t[1] + '(' + ', '.join(
            format_term(x) for x in t[2:]
        ) + ')'

    return str(t)


def format_formula(f):
    op = f[0]

    if op == 'atom':
        args = [format_term(x) for x in f[2:]]

        if args:
            return f"{f[1]}({', '.join(args)})"

        return f[1]

    if op == 'not':
        return '¬' + format_formula(f[1])

    if op == 'and':
        return '(' + format_formula(f[1]) + ' ∧ ' + format_formula(f[2]) + ')'

    if op == 'or':
        return '(' + format_formula(f[1]) + ' ∨ ' + format_formula(f[2]) + ')'

    if op in ('forall', 'exists'):
        symbol = '∀' if op == 'forall' else '∃'
        return symbol + f[1] + ' ' + format_formula(f[2])

    return str(f)


# ==========================================
# COMPLETE CNF CONVERSION
# ==========================================

def convert_to_cnf(formula):

    f = eliminate_implications(formula)
    f = move_negations_inward(f)
    f = standardize_variables_apart(f)

    prefix, matrix = move_quantifiers_to_front(f)

    matrix = skolemize(prefix, matrix)

    matrix = distribute_or_over_and(matrix)

    return matrix


# ==========================================
# MAIN PROGRAM
# ==========================================

print("=" * 50)
print(" FIRST ORDER LOGIC TO CNF CONVERTER")
print("=" * 50)

print("\nOperators:")
print("¬ = NOT")
print("∧ = AND")
print("∨ = OR")
print("→ = IMPLIES")
print("↔ = BICONDITIONAL")
print("forall = Universal quantifier")
print("exists = Existential quantifier")

try:
    expression = input("\nEnter First Order Logic Expression: ")

    tokens = tokenize(expression)

    parser = Parser(tokens)
    formula = parser.parse()

    if parser.peek() is not None:
        raise ValueError("Unexpected input after formula")

    print("\nOriginal Expression:", expression)

    cnf = convert_to_cnf(formula)

    print("\nFinal CNF:", format_formula(cnf))

except Exception as e:
    print("\nInvalid Expression:", e)
