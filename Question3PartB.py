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
        
        for t in tm.transitions:
            if len(t) != 5:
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
    level_seperator = ", "

class ExpressionTree:
    value: str
    children: list['ExpressionTree']
    parent: 'ExpressionTree'

    def __init__(self, value: str, children=None, parent=None):
        self.value = value
        self.children = children or []
        self.parent = parent

    def equals_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.equality, [None, None])
    def not_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.negation, [None])
    def and_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.conjunction, [None, None])
    def or_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.disjunction, [None, None])
    def imply_expr() -> 'ExpressionTree':
        return ExpressionTree(Alphabet.implication, [None, None])
    def forall_expr(variable: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.forall + variable, [None])
    def exists_expr(variable: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.exists + variable, [None])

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
            for child in self.children[:-1]:
                result += child.as_prefix_str() + Alphabet.level_seperator
            result += self.children[-1].as_prefix_str() + Alphabet.ascend_seperator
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

def construct_symbol_formula(M: TuringMachine) -> ExpressionTree:
    forall_x = ExpressionTree.forall_expr("x")
    forall_y = ExpressionTree.forall_expr("y")
    forall_x.child = forall_y

    disjuncts = []
    for a in M.alphabet:
        Sa_xy = ExpressionTree(f"S[{a}]", [
            ExpressionTree("x"), ExpressionTree("y")
        ])

        negated_others = []
        for b in M.alphabet:
            if b != a:
                not_Sb = ExpressionTree.not_expr()
                Sb_xy = ExpressionTree(f"S[{b}]", [
                    ExpressionTree("x"), ExpressionTree("y")
                ])
                not_Sb.child = Sb_xy
                negated_others.append(not_Sb)

        if negated_others:
            and_node = ExpressionTree.and_expr()
            and_node.left = Sa_xy
            and_node.right = build_conjunction(negated_others)
            disjuncts.append(and_node)
        else:
            disjuncts.append(Sa_xy)

    forall_y.child = build_disjunction(disjuncts)
    return forall_x

def process_turing_machine_json(json_input: str) -> str:
    tm = TuringMachine.from_json(json_input)
    symbol_formula = construct_symbol_formula(tm)
    return symbol_formula.as_prefix_str()

if __name__ == "__main__":
    try:
        input_json = input().strip()
        if not input_json:
            sys.exit(1)
        output = process_turing_machine_json(input_json)
        print(output)
    except:
        sys.exit(1)
