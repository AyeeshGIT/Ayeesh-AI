
def occurs(variable, expression):
    if variable == expression:
        return True

    if expression.islower() and len(expression) == 1:
        return False

    if "(" not in expression:
        return False

    args = expression[expression.index("(") + 1:-1].split(",")

    for arg in args:
        if occurs(variable, arg.strip()):
            return True

    return False


def apply_substitution(expression, theta):
    for variable in theta:
        expression = expression.replace(variable, theta[variable])

    return expression


def unify(expr1, expr2):
    theta = {}
    equations = [(expr1, expr2)]

    while equations:
        s, t = equations.pop(0)

        s = apply_substitution(s, theta)
        t = apply_substitution(t, theta)

        if s == t:
            continue

        if s.islower() and len(s) == 1:
            if occurs(s, t):
                return None

            theta[s] = t

        elif t.islower() and len(t) == 1:
            if occurs(t, s):
                return None

            theta[t] = s

        elif "(" in s and "(" in t:
            name1 = s[:s.index("(")]
            name2 = t[:t.index("(")]

            if name1 != name2:
                return None

            args1 = s[s.index("(") + 1:-1].split(",")
            args2 = t[t.index("(") + 1:-1].split(",")

            if len(args1) != len(args2):
                return None

            for a, b in zip(args1, args2):
                equations.append((a.strip(), b.strip()))

        else:
            return None

    return theta


expr1 = input("Expression 1: ")
expr2 = input("Expression 2: ")

result = unify(expr1, expr2)

if result is None:
    print("Unification Failed")
else:
    substitutions = ", ".join(
        f"{key} / {value}" for key, value in result.items()
    )

    print("MGU: θ = {" + substitutions + "}")
