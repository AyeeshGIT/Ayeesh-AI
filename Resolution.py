import itertools
import re


class LogicParser:
  """Parses propositional logic formulas into an Abstract Syntax Tree (AST)."""

  def __init__(self, expr):
    expr = expr.replace('¬', '~').replace('!', '~')
    expr = re.sub(r'\bNOT\b', '~', expr, flags=re.IGNORECASE)

    expr = expr.replace('∧', '&').replace('^', '&')
    expr = re.sub(r'\bAND\b', '&', expr, flags=re.IGNORECASE)

    expr = expr.replace('∨', '|')
    expr = re.sub(r'\bOR\b', '|', expr, flags=re.IGNORECASE)

    expr = expr.replace('↔', '<->')
    expr = re.sub(r'\bIFF\b', '<->', expr, flags=re.IGNORECASE)

    expr = expr.replace('→', '->')
    expr = re.sub(r'\bIMPLIES\b', '->', expr, flags=re.IGNORECASE)

    self.tokens = re.findall(r'<->|->|[~&|()]|[A-Za-z_][A-Za-z0-9_]*', expr)
    self.pos = 0

  def peek(self):
    return self.tokens[self.pos] if self.pos < len(self.tokens) else None

  def consume(self, expected=None):
    token = self.peek()
    if expected and token != expected:
      raise ValueError(f"Expected '{expected}', got '{token}'")
    self.pos += 1
    return token

  def parse(self):
    if not self.tokens:
      raise ValueError('Empty expression')
    node = self.parse_iff()
    if self.peek() is not None:
      raise ValueError(f'Unexpected token: {self.peek()}')
    return node

  def parse_iff(self):
    left = self.parse_implies()
    while self.peek() == '<->':
      self.consume('<->')
      right = self.parse_implies()
      left = ('IFF', left, right)
    return left

  def parse_implies(self):
    left = self.parse_or()
    if self.peek() == '->':
      self.consume('->')
      right = self.parse_implies()
      return ('IMPLIES', left, right)
    return left

  def parse_or(self):
    left = self.parse_and()
    while self.peek() == '|':
      self.consume('|')
      right = self.parse_and()
      left = ('OR', left, right)
    return left

  def parse_and(self):
    left = self.parse_not()
    while self.peek() == '&':
      self.consume('&')
      right = self.parse_not()
      left = ('AND', left, right)
    return left

  def parse_not(self):
    if self.peek() == '~':
      self.consume('~')
      return ('NOT', self.parse_not())
    return self.parse_atom()

  def parse_atom(self):
    token = self.peek()
    if token == '(':
      self.consume('(')
      node = self.parse_iff()
      self.consume(')')
      return node
    elif token and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', token):
      self.consume()
      return ('SYMBOL', token)
    raise ValueError(f'Unexpected token: {token}')


# ==========================================
# CNF Conversion Helpers
# ==========================================
def eliminate_iff_and_implies(node):
  """Step 1 & 2 of CNF: Eliminate <-> and ->."""
  op = node[0]
  if op == 'SYMBOL':
    return node
  elif op == 'NOT':
    return ('NOT', eliminate_iff_and_implies(node[1]))
  elif op in ('AND', 'OR'):
    return (
        op,
        eliminate_iff_and_implies(node[1]),
        eliminate_iff_and_implies(node[2]),
    )
  elif op == 'IMPLIES':
    # A -> B  ===  ~A | B
    a = eliminate_iff_and_implies(node[1])
    b = eliminate_iff_and_implies(node[2])
    return ('OR', ('NOT', a), b)
  elif op == 'IFF':
    # A <-> B  ===  (~A | B) & (~B | A)
    a = eliminate_iff_and_implies(node[1])
    b = eliminate_iff_and_implies(node[2])
    return ('AND', ('OR', ('NOT', a), b), ('OR', ('NOT', b), a))


def move_not_inwards(node):
  """Step 3 of CNF: Apply De Morgan's Laws and Double Negation Elimination."""
  op = node[0]
  if op == 'SYMBOL':
    return node
  elif op == 'NOT':
    inner = node[1]
    inner_op = inner[0]
    if inner_op == 'SYMBOL':
      return node
    elif inner_op == 'NOT':
      # ~~A === A
      return move_not_inwards(inner[1])
    elif inner_op == 'AND':
      # ~(A & B) === ~A | ~B
      return (
          'OR',
          move_not_inwards(('NOT', inner[1])),
          move_not_inwards(('NOT', inner[2])),
      )
    elif inner_op == 'OR':
      # ~(A | B) === ~A & ~B
      return (
          'AND',
          move_not_inwards(('NOT', inner[1])),
          move_not_inwards(('NOT', inner[2])),
      )
  elif op in ('AND', 'OR'):
    return (op, move_not_inwards(node[1]), move_not_inwards(node[2]))


def distribute_or_over_and(node):
  """Step 4 of CNF: Distribute OR over AND to produce Conjunctive Normal Form."""
  op = node[0]
  if op in ('SYMBOL', 'NOT'):
    return node
  elif op == 'AND':
    return (
        'AND',
        distribute_or_over_and(node[1]),
        distribute_or_over_and(node[2]),
    )
  elif op == 'OR':
    left = distribute_or_over_and(node[1])
    right = distribute_or_over_and(node[2])
    # A | (B & C) === (A | B) & (A | C)
    if right[0] == 'AND':
      return (
          'AND',
          distribute_or_over_and(('OR', left, right[1])),
          distribute_or_over_and(('OR', left, right[2])),
      )
    # (A & B) | C === (A | C) & (B | C)
    if left[0] == 'AND':
      return (
          'AND',
          distribute_or_over_and(('OR', left[1], right)),
          distribute_or_over_and(('OR', left[2], right)),
      )
    return ('OR', left, right)


def is_tautology(clause):
  """Returns True if clause contains both L and ~L."""
  for lit in clause:
    neg_lit = lit[1:] if lit.startswith('~') else f'~{lit}'
    if neg_lit in clause:
      return True
  return False


def extract_clauses(cnf_node):
  """Extracts a set of frozenset clauses from a CNF AST."""
  if cnf_node[0] == 'AND':
    return extract_clauses(cnf_node[1]) | extract_clauses(cnf_node[2])

  # Collect literals inside a single disjunction
  literals = set()

  def collect_disjuncts(n):
    if n[0] == 'OR':
      collect_disjuncts(n[1])
      collect_disjuncts(n[2])
    elif n[0] == 'SYMBOL':
      literals.add(n[1])
    elif n[0] == 'NOT' and n[1][0] == 'SYMBOL':
      literals.add(f'~{n[1][1]}')

  collect_disjuncts(cnf_node)
  clause = frozenset(literals)
  return set() if is_tautology(clause) else {clause}


def convert_to_cnf(ast_node):
  """Converts any propositional logic AST into a set of CNF clauses."""
  step1 = eliminate_iff_and_implies(ast_node)
  step2 = move_not_inwards(step1)
  step3 = distribute_or_over_and(step2)
  return extract_clauses(step3)


# ==========================================
# Resolution Inference Engine
# ==========================================
def complement(literal):
  """Returns the negation of a literal string."""
  return literal[1:] if literal.startswith('~') else f'~{literal}'


def resolve(c1, c2):
  """Applies the binary resolution rule to clauses C1 and C2."""
  resolvents = set()
  for lit in c1:
    comp = complement(lit)
    if comp in c2:
      # R <- (C1 without L) U (C2 without NOT L)
      r = (c1 - {lit}) | (c2 - {comp})
      if not is_tautology(r):
        resolvents.add(r)
  return resolvents


def resolution_prove(kb_strings, query_string):
  """Proves whether KB |= Query using resolution refutation."""
  clauses = set()

  # 1. Convert every statement in KB to CNF
  for stmt in kb_strings:
    ast = LogicParser(stmt).parse()
    clauses |= convert_to_cnf(ast)

  # 2. Negate the query and convert to CNF
  query_ast = LogicParser(query_string).parse()
  negated_query_ast = ('NOT', query_ast)
  clauses |= convert_to_cnf(negated_query_ast)

  # Check if empty clause already exists (e.g., contradictory KB or tautological query)
  if frozenset() in clauses:
    print('PROVED')
    return True

  # 3. Iterative resolution loop
  while True:
    new_clauses = set()
    for c1, c2 in itertools.combinations(clauses, 2):
      resolvents = resolve(c1, c2)
      for r in resolvents:
        if len(r) == 0:  # Empty clause (□) derived
          print('PROVED')
          return True
        if r not in clauses:
          new_clauses.add(r)

    if not new_clauses:
      print('NOT PROVED')
      return False

    clauses |= new_clauses


if __name__ == '__main__':
  print('Input:')
  kb_raw = input('KB: ').strip()
  query_raw = input('Query: ').strip()

  kb_cleaned = kb_raw.strip('{}').strip()
  kb_list = [s.strip() for s in kb_cleaned.split(',') if s.strip()]

  print('\nOutput:')
  resolution_prove(kb_list, query_raw)