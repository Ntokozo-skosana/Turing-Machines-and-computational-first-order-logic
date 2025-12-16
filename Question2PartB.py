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
            raise ValueError("Initial, accept, or reject state not found in state list.")
        
        for transition in tm.transitions:
            if len(transition) != 5:
                raise ValueError("Invalid transition format")
        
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

        for key, val in model.interpretations.items():
            if isinstance(val, list):
                for entry in val:
                    if not all(e in model.domain for e in entry.split(",")):
                        raise ValueError(f"Invalid predicate values for {key}")
            elif isinstance(val, dict):
                if not all(k in model.domain and v in model.domain for k, v in val.items()):
                    raise ValueError(f"Invalid function map for {key}")
            elif isinstance(val, str):
                if val not in model.domain:
                    raise ValueError(f"Constant {key} not in domain")
            else:
                raise ValueError(f"Invalid interpretation format for {key}")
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

    def forall_expr(var: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.forall + var, [None], None)

    def exists_expr(var: str) -> 'ExpressionTree':
        return ExpressionTree(Alphabet.exists + var, [None], None)

    def arity(self) -> int:
        return len(self.children)

    def add_child(self, expr: 'ExpressionTree'):
        self.children.append(expr)
        expr.parent = self

    def replace(A: 'ExpressionTree', B: 'ExpressionTree'):
        B.parent = A.parent
        if A.parent:
            A.parent.children[A.parent.children.index(A)] = B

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
            for c in self.children[:-1]:
                result += c.as_prefix_str() + Alphabet.level_seperator
            result += self.children[-1].as_prefix_str() + Alphabet.ascend_seperator
        return result

def build_and(clauses: list[ExpressionTree]) -> ExpressionTree:
    if len(clauses) == 1:
        return clauses[0]
    conj = ExpressionTree.and_expr()
    conj.left = build_and(clauses[:-1])
    conj.right = clauses[-1]
    return conj

def build_or(clauses: list[ExpressionTree]) -> ExpressionTree:
    if len(clauses) == 1:
        return clauses[0]
    disj = ExpressionTree.or_expr()
    disj.left = build_or(clauses[:-1])
    disj.right = clauses[-1]
    return disj

def construct_state_formula(M: TuringMachine) -> ExpressionTree:
    root = ExpressionTree.forall_expr("x")
    disjuncts = []

    for state_k in M.states:
        qk = ExpressionTree(f"Q[{state_k}]", [ExpressionTree("x", [], None)], None)
        negated_others = []

        for state_j in M.states:
            if state_j != state_k:
                qj = ExpressionTree(f"Q[{state_j}]", [ExpressionTree("x", [], None)], None)
                not_qj = ExpressionTree.not_expr()
                not_qj.child = qj
                negated_others.append(not_qj)

        if negated_others:
            and_node = ExpressionTree.and_expr()
            and_node.left = qk
            and_node.right = build_and(negated_others)
            disjuncts.append(and_node)
        else:
            disjuncts.append(qk)

    root.child = build_or(disjuncts)
    return root

def process_turing_machine_json(json_input: str) -> str:
    machine = TuringMachine.from_json(json_input)
    phi = construct_state_formula(machine)
    return phi.as_prefix_str()

if __name__ == "__main__":
    try:
        raw_json = input().strip()
        if not raw_json:
            sys.exit(1)
        formula = process_turing_machine_json(raw_json)
        print(formula)
    except Exception:
        sys.exit(1)
