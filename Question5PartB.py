from typing import Literal
import json
import sys

class TuringMachine:
    states: list[int]
    alphabet: list[int]
    transitions: list[tuple[int, int, int, int, int]]
    initial_state: int
    accept_state: int
    reject_state: int

    def __init__(self):
        self.states = []
        self.alphabet = []
        self.transitions = []
        self.initial_state = 0
        self.accept_state = 0
        self.reject_state = 0

    def from_json(json_string: str) -> 'TuringMachine':
        tm = TuringMachine()
        data = json.loads(json_string)
        
        tm.states = data["states"]
        tm.alphabet = data["alphabet"]
        tm.transitions = [tuple(t) for t in data["transitions"]]
        tm.initial_state = data["initial_state"]
        tm.accept_state = data["accept_state"]
        tm.reject_state = data["reject_state"]
        
        if not (tm.initial_state in tm.states and
                tm.accept_state in tm.states and
                tm.reject_state in tm.states):
            raise ValueError("Invalid state configuration")
        
        return tm

class Model:
    domain: list[object]
    interpretations: dict[str, list[str] | str | dict[str, str]]

    def __init__(self):
        self.domain = []
        self.interpretations = {}

    def from_json(json_string: str) -> 'Model':
        model = Model()
        data = json.loads(json_string)
        
        model.domain = data["domain"]
        model.interpretations = data["interpretations"]
        
        if not all(isinstance(x, str) for x in model.domain):
            raise ValueError("Domain elements must be strings")
        
        for key, value in model.interpretations.items():
            if isinstance(value, dict):
                if not all(k in model.domain and v in model.domain for k, v in value.items()):
                    raise ValueError(f"Function {key} has invalid domain elements")
            elif isinstance(value, list):
                for tuple_str in value:
                    elements = tuple_str.split(",")
                    if not all(e in model.domain for e in elements):
                        raise ValueError(f"Predicate {key} has invalid domain elements")
            elif isinstance(value, str):
                if value not in model.domain:
                    raise ValueError(f"Constant {key} not in domain")
            else:
                raise ValueError(f"Invalid interpretation for {key}")
        
        return model
    
class Alphabet:
    equality = "="
    negation = "!"
    conjunction = "&"
    disjunction = "|"
    implication = ">"
    forall = "@"
    exists = "#"
    descend_seperator = "("
    ascend_seperator = ")"
    level_seperator = ","

class ExpressionTree:
    value: str
    children: list['ExpressionTree']
    parent: 'ExpressionTree'

    def __init__(self, value: str, children: list['ExpressionTree'], parent: 'ExpressionTree'):
        self.value = value
        self.children = children
        self.parent = parent

    def equals_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.equality, [None, None], None)
    def not_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.negation, [None], None) 
    def and_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.conjunction, [None, None], None)
    def or_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.disjunction, [None, None], None)
    def imply_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.implication, [None, None], None)
    def forall_expr(variable: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.forall + variable, [None], None)
    def exists_expr(variable: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.exists + variable, [None], None)

    def arity(self) -> int:
        return len(self.children)

    def add_child(self, new_expr: 'ExpressionTree'):
        self.children.append(new_expr)
        new_expr.parent = self

    def replace(A: 'ExpressionTree', B: 'ExpressionTree'):
        B.parent = A.parent
        if A.parent:
            A.parent.children[A.parent.children.index(A)] = B

    def get_left(self) -> 'ExpressionTree':
        return self.children[0]
    def set_left(self, value: 'ExpressionTree'):
        self.children[0] = value
        value.parent = self
    left = property(get_left, set_left)

    def get_right(self) -> 'ExpressionTree':
        return self.children[1]
    def set_right(self, value: 'ExpressionTree'):
        self.children[1] = value
        value.parent = self
    right = property(get_right, set_right)

    def get_child(self) -> 'ExpressionTree':
        return self.children[0]
    def set_child(self, value: 'ExpressionTree'):
        self.children[0] = value
        value.parent = self
    child = property(get_child, set_child)

    def as_tree_str(self, depth = 0) -> str:
        result = depth * "    " +  self.value + "\n"
        if self.arity() > 0:
            for child in self.children:
                result += child.as_tree_str(depth + 1)
        return result 

    def as_prefix_str(self) -> str:
        result = self.value
        if self.arity() > 0:
            result += Alphabet.descend_seperator
            for child in self.children[:-1]:
                result += child.as_prefix_str() + Alphabet.level_seperator
            result += self.children[-1].as_prefix_str() + Alphabet.ascend_seperator
        return result 
        
    def as_postfix_str(self) -> str:
        result = ""
        if self.arity() > 0:
            result += Alphabet.descend_seperator
            for child in self.children[:-1]:
                result += child.as_postfix_str() + Alphabet.level_seperator + " "
            result += self.children[-1].as_postfix_str() + Alphabet.ascend_seperator
        result += self.value
        return result 

    def as_standard_str(self) -> str:
        if self.value in [Alphabet.equality, Alphabet.conjunction, Alphabet.disjunction, Alphabet.implication]:
            result = Alphabet.descend_seperator + self.left.as_standard_str()
            result += " " + self.value + " "
            result += self.right.as_standard_str() + Alphabet.ascend_seperator
        else:
            result = self.value
            if self.arity() > 0:
                result += Alphabet.descend_seperator
                for child in self.children[:-1]:
                    result += child.as_standard_str() + Alphabet.level_seperator + " "
                result += self.children[-1].as_standard_str() + Alphabet.ascend_seperator
        return result

def build_conjunction(terms: list[ExpressionTree]) -> ExpressionTree:
    """Recursively build left-associative conjunction of terms."""
    if not terms:
        return ExpressionTree("true", [], None)
    if len(terms) == 1:
        return terms[0]
    and_node = ExpressionTree.and_expr()
    and_node.left = build_conjunction(terms[:-1])
    and_node.right = terms[-1]
    return and_node

def construct_transitions_formula(M: TuringMachine) -> ExpressionTree:
    if not M.states or not M.alphabet:
        false_node = ExpressionTree.not_expr()
        false_node.child = ExpressionTree("true", [], None)
        return false_node

    transitions = M.transitions
    if not transitions:
        return ExpressionTree("true", [], None)

    max_symbol = max(max(M.alphabet, default=0), max([t[1] for t in transitions] + [t[3] for t in transitions], default=0))
    symbol_range = list(range(max_symbol + 1))

    clauses = []

    for current, read, nxt, write, direction in transitions:
        forall_x = ExpressionTree.forall_expr("x")
        forall_y = ExpressionTree.forall_expr("y")
        implication = ExpressionTree.imply_expr()

        qi_x = ExpressionTree(f"Q[{current}]", [ExpressionTree("x", [], None)], None)
        c_xy = ExpressionTree("C", [ExpressionTree("x", [], None), ExpressionTree("y", [], None)], None)
        sm_xy = ExpressionTree(f"S[{read}]", [ExpressionTree("x", [], None), ExpressionTree("y", [], None)], None)

        left_and = ExpressionTree.and_expr()
        inner_left = ExpressionTree.and_expr()
        inner_left.left = qi_x
        inner_left.right = c_xy
        left_and.left = inner_left
        left_and.right = sm_xy

        forall_z = ExpressionTree.forall_expr("z")
        neq = ExpressionTree.not_expr()
        eq = ExpressionTree.equals_expr()
        eq.left = ExpressionTree("z", [], None)
        eq.right = ExpressionTree("y", [], None)
        neq.child = eq

        implications = []
        for k in symbol_range:
            left_sk = ExpressionTree(f"S[{k}]", [ExpressionTree("x", [], None), ExpressionTree("z", [], None)], None)
            right_sk = ExpressionTree(f"S[{k}]", [ExpressionTree("s(x)", [], None), ExpressionTree("z", [], None)], None)
            impl = ExpressionTree.imply_expr()
            impl.left = left_sk
            impl.right = right_sk
            implications.append(impl)

        sym_preserve = build_conjunction(implications)
        preserve_clause = ExpressionTree.imply_expr()
        preserve_clause.left = neq
        preserve_clause.right = sym_preserve
        forall_z.child = preserve_clause

        if direction == 1:
            qj_sx = ExpressionTree(f"Q[{nxt}]", [ExpressionTree("s(x)", [], None)], None)
            c_sx_sy = ExpressionTree("C", [ExpressionTree("s(x)", [], None), ExpressionTree("s(y)", [], None)], None)
            sl_sx_y = ExpressionTree(f"S[{write}]", [ExpressionTree("s(x)", [], None), ExpressionTree("y", [], None)], None)

            inner = ExpressionTree.and_expr()
            inner.left = qj_sx
            inner.right = c_sx_sy
            right = ExpressionTree.and_expr()
            right.left = inner
            right.right = sl_sx_y
        elif direction == -1:
            qj_sx = ExpressionTree(f"Q[{nxt}]", [ExpressionTree("s(x)", [], None)], None)
            sl_sx_y = ExpressionTree(f"S[{write}]", [ExpressionTree("s(x)", [], None), ExpressionTree("y", [], None)], None)

            exists_v = ExpressionTree.exists_expr("v")
            eq_sv_y = ExpressionTree.equals_expr()
            eq_sv_y.left = ExpressionTree("s(v)", [], None)
            eq_sv_y.right = ExpressionTree("y", [], None)
            c_sx_v = ExpressionTree("C", [ExpressionTree("s(x)", [], None), ExpressionTree("v", [], None)], None)

            and_inner = ExpressionTree.and_expr()
            and_inner.left = eq_sv_y
            and_inner.right = c_sx_v
            exists_v.child = and_inner

            combined = ExpressionTree.and_expr()
            combined.left = qj_sx
            combined.right = exists_v

            right = ExpressionTree.and_expr()
            right.left = combined
            right.right = sl_sx_y
        else:
            qj_x = ExpressionTree(f"Q[{nxt}]", [ExpressionTree("x", [], None)], None)
            c_x_sy = ExpressionTree("C", [ExpressionTree("x", [], None), ExpressionTree("s(y)", [], None)], None)
            sl_x_y = ExpressionTree(f"S[{write}]", [ExpressionTree("x", [], None), ExpressionTree("y", [], None)], None)

            inner = ExpressionTree.and_expr()
            inner.left = qj_x
            inner.right = c_x_sy
            right = ExpressionTree.and_expr()
            right.left = inner
            right.right = sl_x_y

        final_right = ExpressionTree.and_expr()
        final_right.left = right
        final_right.right = forall_z

        implication.left = left_and
        implication.right = final_right
        forall_y.child = implication
        forall_x.child = forall_y

        clauses.append(forall_x)

    return build_conjunction(clauses)

def main():
    tm_input = input().strip()
    try:
        tm = TuringMachine.from_json(tm_input)
    except (json.JSONDecodeError, ValueError):
        print()
        return
    
    phi_delta_tree = construct_transitions_formula(tm)
    print(phi_delta_tree.as_prefix_str())

if __name__ == "__main__":
    main()
