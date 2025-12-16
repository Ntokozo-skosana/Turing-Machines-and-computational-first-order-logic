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
        self.children = children if children else []
        self.parent = parent

    def add_child(self, child: 'ExpressionTree'):
        self.children.append(child)
        child.parent = self

    @staticmethod
    def forall_expr(var: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.forall + var, [None], None)

    @staticmethod
    def exists_expr(var: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.exists + var, [None], None)

    @staticmethod
    def and_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.conjunction, [None, None], None)

    @staticmethod
    def imply_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.implication, [None, None], None)

    @staticmethod
    def equals_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.equality, [None, None], None)

    def get_child(self): return self.children[0]
    def set_child(self, val): self.children[0] = val; val.parent = self
    child = property(get_child, set_child)

    def get_left(self): return self.children[0]
    def set_left(self, val): self.children[0] = val; val.parent = self
    left = property(get_left, set_left)

    def get_right(self): return self.children[1]
    def set_right(self, val): self.children[1] = val; val.parent = self
    right = property(get_right, set_right)

    def arity(self): return len(self.children)

    def as_prefix_str(self) -> str:
        result = self.value
        if self.arity() > 0:
            result += Alphabet.descend_seperator
            result += ",".join(child.as_prefix_str() for child in self.children)
            result += Alphabet.ascend_seperator
        return result

def construct_cell_formula(M: TuringMachine) -> ExpressionTree:
    C_xy = ExpressionTree("C", [
        ExpressionTree("x", [], None),
        ExpressionTree("y", [], None)
    ], None)

    C_xz = ExpressionTree("C", [
        ExpressionTree("x", [], None),
        ExpressionTree("z", [], None)
    ], None)

    eq_zy = ExpressionTree.equals_expr()
    eq_zy.left = ExpressionTree("z", [], None)
    eq_zy.right = ExpressionTree("y", [], None)

    implication = ExpressionTree.imply_expr()
    implication.left = C_xz
    implication.right = eq_zy

    forall_z = ExpressionTree.forall_expr("z")
    forall_z.child = implication

    and_node = ExpressionTree.and_expr()
    and_node.left = C_xy
    and_node.right = forall_z

    exists_y = ExpressionTree.exists_expr("y")
    exists_y.child = and_node
    
    forall_x = ExpressionTree.forall_expr("x")
    forall_x.child = exists_y

    return forall_x

def main():
    try:
        input_data = input().strip()
        _ = json.loads(input_data)
        result = construct_cell_formula(TuringMachine())
        print(result.as_prefix_str())
    except:
        sys.exit(1)

if __name__ == "__main__":
    main()
