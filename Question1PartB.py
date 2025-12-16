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
        
        if not (tm.initial_state in tm.states and tm.accept_state in tm.states and tm.reject_state in tm.states):
            raise ValueError("Invalid state configuration")
        
        for transition in tm.transitions:
            if len(transition) != 5:
                raise ValueError("Invalid transition format")
        
        return tm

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
    def __init__(self, value: str, children=None, parent=None):
        self.value = value
        self.children = children if children else []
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

    def get_left(self): return self.children[0]
    def set_left(self, value): self.children[0] = value; value.parent = self
    left = property(get_left, set_left)

    def get_right(self): return self.children[1]
    def set_right(self, value): self.children[1] = value; value.parent = self
    right = property(get_right, set_right)

    def get_child(self): return self.children[0]
    def set_child(self, value): self.children[0] = value; value.parent = self
    child = property(get_child, set_child)

    def as_prefix_str(self) -> str:
        result = self.value
        if self.arity() > 0:
            result += Alphabet.descend_seperator
            result += ",".join(child.as_prefix_str() for child in self.children)
            result += Alphabet.ascend_seperator
        return result

def build_conjunction(nodes: list[ExpressionTree]) -> ExpressionTree:
    if len(nodes) == 1:
        return nodes[0]
    conj = ExpressionTree.and_expr()
    conj.left = build_conjunction(nodes[:-1])
    conj.right = nodes[-1]
    return conj

def build_disjunction(nodes: list[ExpressionTree]) -> ExpressionTree:
    if len(nodes) == 1:
        return nodes[0]
    disj = ExpressionTree.or_expr()
    disj.left = build_disjunction(nodes[:-1])
    disj.right = nodes[-1]
    return disj

def construct_empty_formula(M: TuringMachine) -> ExpressionTree:
    q0 = ExpressionTree(f"Q[{M.initial_state}]", [ExpressionTree("0", [], None)], None)

    c = ExpressionTree("C", [ExpressionTree("0", [], None), ExpressionTree("1", [], None)], None)

    and1 = ExpressionTree.and_expr()
    and1.left = q0
    and1.right = c

    s1 = ExpressionTree(f"S[1]", [ExpressionTree("0", [], None), ExpressionTree("0", [], None)], None)

    not_eq = ExpressionTree.not_expr()
    eq = ExpressionTree.equals_expr()
    eq.left = ExpressionTree("x", [], None)
    eq.right = ExpressionTree("0", [], None)
    not_eq.child = eq

    s0 = ExpressionTree(f"S[0]", [ExpressionTree("0", [], None), ExpressionTree("x", [], None)], None)

    imply = ExpressionTree.imply_expr()
    imply.left = not_eq
    imply.right = s0

    forall_x = ExpressionTree.forall_expr("x")
    forall_x.child = imply

    and2 = ExpressionTree.and_expr()
    and2.left = s1
    and2.right = forall_x

    final_and = ExpressionTree.and_expr()
    final_and.left = and1
    final_and.right = and2

    return final_and

def main():
    try:
        json_input = input().strip()
        if not json_input:
            sys.exit(1)
        tm = TuringMachine.from_json(json_input)
        phi_epsilon = construct_empty_formula(tm)
        print(phi_epsilon.as_prefix_str())
    except:
        sys.exit(1)

if __name__ == "__main__":
    main()
