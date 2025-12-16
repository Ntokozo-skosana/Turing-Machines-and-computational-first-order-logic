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
            and_node.right = build_conjunction(negated_others)
            disjuncts.append(and_node)
        else:
            disjuncts.append(qk)

    root.child = build_disjunction(disjuncts)
    return root

def construct_symbol_formula(M: TuringMachine) -> ExpressionTree:
    forall_x = ExpressionTree.forall_expr("x")
    forall_y = ExpressionTree.forall_expr("y")
    forall_x.child = forall_y

    disjuncts = []
    for a in M.alphabet:
        Sa_xy = ExpressionTree(f"S[{a}]", [
            ExpressionTree("x", [], None),
            ExpressionTree("y", [], None)
        ], None)

        negated_others = []
        for b in M.alphabet:
            if b != a:
                not_Sb = ExpressionTree.not_expr()
                Sb_xy = ExpressionTree(f"S[{b}]", [
                    ExpressionTree("x", [], None),
                    ExpressionTree("y", [], None)
                ], None)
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

def construct_halt_formula(M: TuringMachine) -> ExpressionTree:
    exists_x = ExpressionTree.exists_expr("x")

    q_accept = ExpressionTree(f"Q[{M.accept_state}]", [ExpressionTree("x", [], None)], None)
    q_reject = ExpressionTree(f"Q[{M.reject_state}]", [ExpressionTree("x", [], None)], None)

    disjunction = ExpressionTree.or_expr()
    disjunction.left = q_accept
    disjunction.right = q_reject

    exists_x.child = disjunction
    return exists_x

def construct_machine_formula(M: TuringMachine) -> ExpressionTree:
    phi_epsilon = construct_empty_formula(M)
    phi_Q = construct_state_formula(M)
    phi_Delta = construct_symbol_formula(M)
    phi_C = construct_cell_formula(M)
    phi_delta = construct_transitions_formula(M)
    phi_HALT = construct_halt_formula(M)

    conj1 = ExpressionTree.and_expr()
    conj1.left = phi_epsilon
    conj1.right = phi_Q

    conj2 = ExpressionTree.and_expr()
    conj2.left = conj1
    conj2.right = phi_Delta

    conj3 = ExpressionTree.and_expr()
    conj3.left = conj2
    conj3.right = phi_C

    conj4 = ExpressionTree.and_expr()
    conj4.left = conj3
    conj4.right = phi_delta

    implication = ExpressionTree.imply_expr()
    implication.left = conj4
    implication.right = phi_HALT

    return implication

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
        phi_M = construct_machine_formula(tm)
        print(phi_M.as_prefix_str())
    except:
        sys.exit(1)

if __name__ == "__main__":
    main()
