
import re

# ==========================================
# 1. PARSE PREDICATES
# ==========================================

def parse_atom(expression):
    expression = expression.strip()

    match = re.fullmatch(
        r'([A-Za-z_]\w*)\s*\((.*?)\)',
        expression
    )

    if not match:
        raise ValueError("Invalid predicate: " + expression)

    predicate = match.group(1)
    args = match.group(2).strip()

    if args:
        arguments = tuple(x.strip() for x in args.split(','))
    else:
        arguments = ()

    return (predicate, arguments)


# ==========================================
# 2. PARSE RULES
# ==========================================

def parse_rule(rule_text):
    if '→' in rule_text:
        left, right = rule_text.split('→', 1)
    elif '->' in rule_text:
        left, right = rule_text.split('->', 1)
    else:
        raise ValueError("Rule must contain → or ->")

    premises = re.split(r'[∧&]', left)

    premises = [
        parse_atom(p.strip()) for p in premises
    ]

    conclusion = parse_atom(right.strip())

    return {
        'premises': premises,
        'conclusion': conclusion
    }


# ==========================================
# 3. CHECK WHETHER A TERM IS A VARIABLE
# ==========================================

def is_variable(term):
    return bool(re.fullmatch(r'[a-z][A-Za-z0-9_]*', term))


# ==========================================
# 4. APPLY SUBSTITUTION
# ==========================================

def apply_substitution(term, substitution):

    if is_variable(term):
        while term in substitution:
            new_term = substitution[term]

            if new_term == term:
                break

            term = new_term

    return term


def apply_to_atom(atom, substitution):

    predicate, arguments = atom

    new_arguments = tuple(
        apply_substitution(arg, substitution)
        for arg in arguments
    )

    return (predicate, new_arguments)


# ==========================================
# 5. UNIFICATION
# ==========================================

def unify_terms(x, y, substitution):

    x = apply_substitution(x, substitution)
    y = apply_substitution(y, substitution)

    if x == y:
        return substitution

    if is_variable(x):
        substitution[x] = y
        return substitution

    if is_variable(y):
        substitution[y] = x
        return substitution

    return None


def unify(atom1, atom2, substitution=None):

    if substitution is None:
        substitution = {}

    predicate1, args1 = atom1
    predicate2, args2 = atom2

    if predicate1 != predicate2:
        return None

    if len(args1) != len(args2):
        return None

    substitution = substitution.copy()

    for x, y in zip(args1, args2):

        substitution = unify_terms(
            x, y, substitution
        )

        if substitution is None:
            return None

    return substitution


# ==========================================
# 6. FIND MATCHES FOR RULE PREMISES
# ==========================================

def find_matches(premises, known_facts):

    substitutions = [({}, [])]

    for premise in premises:

        updated_substitutions = []

        for substitution, matched_facts in substitutions:

            updated_premise = apply_to_atom(
                premise, substitution
            )

            for fact in known_facts:

                new_substitution = unify(
                    updated_premise,
                    fact,
                    substitution
                )

                if new_substitution is not None:

                    updated_substitutions.append(
                        (
                            new_substitution,
                            matched_facts + [fact]
                        )
                    )

        substitutions = updated_substitutions

        if not substitutions:
            return []

    return substitutions


# ==========================================
# 7. FORMAT FACTS
# ==========================================

def format_atom(atom):

    predicate, arguments = atom

    return predicate + "(" + ", ".join(arguments) + ")"


def format_substitution(substitution):

    if not substitution:
        return "{}"

    values = []

    for variable, value in substitution.items():
        value = apply_substitution(value, substitution)

        values.append(f"{variable} / {value}")

    return "{ " + ", ".join(values) + " }"


# ==========================================
# 8. FORWARD CHAINING ALGORITHM
# ==========================================

def forward_chain(facts, rules, query):

    known_facts = list(facts)
    derived_steps = []

    print("\nInitial Facts:")

    for fact in known_facts:
        print("  ", format_atom(fact))

    print("\nQuery:", format_atom(query))

    iteration = 1

    # Check whether query is already known
    if query in known_facts:
        print("\nQuery is already present in the knowledge base.")
        print("RESULT: PROVED")
        return True

    # Forward chaining
    while True:

        new_fact_added = False

        print(f"\n========== ITERATION {iteration} ==========")

        for index, rule in enumerate(rules):

            rule_name = f"R{index + 1}"

            matches = find_matches(
                rule['premises'],
                known_facts
            )

            for substitution, matched_facts in matches:

                conclusion = apply_to_atom(
                    rule['conclusion'],
                    substitution
                )

                # Do not add duplicate facts
                if conclusion not in known_facts:

                    print(f"\nApplying Rule {rule_name}:")

                    for premise, fact in zip(
                        rule['premises'], matched_facts
                    ):
                        print(
                            "  Match:",
                            format_atom(premise),
                            "with",
                            format_atom(fact)
                        )

                    print(
                        "  Substitution:",
                        format_substitution(substitution)
                    )

                    print(
                        "  Derived Fact:",
                        format_atom(conclusion)
                    )

                    known_facts.append(conclusion)

                    derived_steps.append(
                        (conclusion, rule_name, substitution)
                    )

                    new_fact_added = True

                    # Check whether query is proved
                    if unify(conclusion, query) is not None:

                        print("\nQuery found in Knowledge Base!")
                        print("\nDerived Facts:")

                        for fact in known_facts:
                            print("  ", format_atom(fact))

                        print("\nRESULT: PROVED")
                        print("Query:", format_atom(query))

                        return True

        # Check whether any new facts were generated
        if not new_fact_added:
            break

        iteration += 1

    # Final query check
    for fact in known_facts:

        if unify(fact, query) is not None:

            print("\nQuery found in Knowledge Base!")
            print("\nRESULT: PROVED")
            return True

    print("\nNo more new facts can be derived.")

    print("\nDerived Facts:")

    for fact in known_facts:
        print("  ", format_atom(fact))

    print("\nRESULT: NOT PROVED")
    print("Query:", format_atom(query))

    return False


# ==========================================
# 9. MAIN PROGRAM - USER INPUT
# ==========================================

print("=" * 55)
print(" FORWARD REASONING USING FIRST ORDER LOGIC")
print("=" * 55)

print("\nEnter facts one by one.")
print("Press ENTER on an empty line when finished.")

facts = []

while True:

    text = input("Fact: ").strip()

    if not text:
        break

    facts.append(parse_atom(text))


print("\nEnter rules one by one.")
print("Use → or -> for implication.")
print("Use ∧ or & for AND.")
print("Press ENTER on an empty line when finished.")

rules = []

while True:

    text = input("Rule: ").strip()

    if not text:
        break

    rules.append(parse_rule(text))


print("\nEnter the query to prove.")

query_text = input("Query: ").strip()

try:

    query = parse_atom(query_text)

    print("\n" + "=" * 55)
    print(" FORWARD REASONING / PROOF")
    print("=" * 55)

    forward_chain(facts, rules, query)

except ValueError as error:

    print("\nInvalid Input:", error)
