import itertools
import re


class LogicParser:
  """Recursive-descent parser for propositional logic expressions.

  Supports: NOT (~, !, ¬), AND (&, ^, ∧), OR (|, ∨), IMPLIES (->, →), IFF (<->,
  ↔)
  """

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


def extract_propositional_symbols(kb, query):
  symbols = set()

  def collect(node):
    op = node[0]
    if op == 'SYMBOL':
      symbols.add(node[1])
    elif op == 'NOT':
      collect(node[1])
    else:
      collect(node[1])
      collect(node[2])

  for sentence in kb:
    collect(sentence)
  collect(query)
  return sorted(symbols)


def generate_all_truth_assignments(symbols):
  return [
      dict(zip(symbols, values))
      for values in itertools.product([True, False], repeat=len(symbols))
  ]


def evaluate(expression, assignment):
  op = expression[0]
  if op == 'SYMBOL':
    return assignment[expression[1]]
  elif op == 'NOT':
    return not evaluate(expression[1], assignment)
  elif op == 'AND':
    return evaluate(expression[1], assignment) and evaluate(
        expression[2], assignment
    )
  elif op == 'OR':
    return evaluate(expression[1], assignment) or evaluate(
        expression[2], assignment
    )
  elif op == 'IMPLIES':
    return (not evaluate(expression[1], assignment)) or evaluate(
        expression[2], assignment
    )
  elif op == 'IFF':
    return evaluate(expression[1], assignment) == evaluate(
        expression[2], assignment
    )


def evaluate_kb(kb, assignment):
  return all(evaluate(statement, assignment) for statement in kb)


def check_entailment(kb_strings, query_string):
  kb = [LogicParser(s).parse() for s in kb_strings]
  query = LogicParser(query_string).parse()

  symbols = extract_propositional_symbols(kb, query)
  assignments = generate_all_truth_assignments(symbols)

  for assignment in assignments:
    if evaluate_kb(kb, assignment):
      if not evaluate(query, assignment):
        print('NOT ENTAILED')
        formatted_ce = ', '.join(
            f'{k} = {str(v).upper()}' for k, v in assignment.items()
        )
        print(f'Counterexample: {formatted_ce}')
        return False

  print('ENTAILED')
  return True


if __name__ == '__main__':
  print('Input:')
  kb_raw = input('KB: ').strip()
  query_raw = input('Query: ').strip()

  # Strip outer { } if provided and split statements by comma
  kb_cleaned = kb_raw.strip('{}').strip()
  kb_list = [s.strip() for s in kb_cleaned.split(',') if s.strip()]

  print('\nOutput:')
  check_entailment(kb_list, query_raw)