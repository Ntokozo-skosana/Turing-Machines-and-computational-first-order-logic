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
        self.children = children if children is not None else []
        self.parent = parent

    def equals_expr():
        return ExpressionTree(Alphabet.equality, [None, None], None)
    
    def not_expr():
        return ExpressionTree(Alphabet.negation, [None], None)
    
    def and_expr():
        return ExpressionTree(Alphabet.conjunction, [None, None], None)
    
    def or_expr():
        return ExpressionTree(Alphabet.disjunction, [None, None], None)
    
    def imply_expr():
        return ExpressionTree(Alphabet.implication, [None, None], None)
    
    def forall_expr(var: str):
        return ExpressionTree(Alphabet.forall + var, [None], None)
    
    def exists_expr(var: str):
        return ExpressionTree(Alphabet.exists + var, [None], None)

    def arity(self):
        return len(self.children)

    def get_child(self):
        return self.children[0]

    def set_child(self, value):
        self.children[0] = value
        value.parent = self

    child = property(get_child, set_child)

    def get_left(self):
        return self.children[0]

    def set_left(self, value):
        self.children[0] = value
        value.parent = self

    left = property(get_left, set_left)

    def get_right(self):
        return self.children[1]

    def set_right(self, value):
        self.children[1] = value
        value.parent = self

    right = property(get_right, set_right)

    def as_prefix_str(self) -> str:
        result = self.value
        if self.arity() > 0:
            result += Alphabet.descend_seperator
            result += ",".join(child.as_prefix_str() for child in self.children)
            result += Alphabet.ascend_seperator
        return result

def construct_halt_formula(M: TuringMachine) -> ExpressionTree:
    exists_x = ExpressionTree.exists_expr("x")

    q_accept = ExpressionTree(f"Q[{M.accept_state}]", [ExpressionTree("x", [], None)], None)
    q_reject = ExpressionTree(f"Q[{M.reject_state}]", [ExpressionTree("x", [], None)], None)

    disjunction = ExpressionTree.or_expr()
    disjunction.left = q_accept
    disjunction.right = q_reject

    exists_x.child = disjunction
    return exists_x

if __name__ == "__main__":
    try:
        json_input = input().strip()
        tm = TuringMachine.from_json(json_input)
        phi_halt = construct_halt_formula(tm)
        print(phi_halt.as_prefix_str())
    except:
        sys.exit(1)
