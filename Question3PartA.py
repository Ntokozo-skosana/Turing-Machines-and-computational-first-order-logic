import re
import json
from typing import Literal, Set, Dict, Union, List

class TuringMachine:
    states: list[int]
    alphabet: list[int]
    transitions: list[tuple[int, int, int, int, int]]
    initial_state: int
    accept_state: int
    reject_state: int

    def __init__(self):
        self.states = [0, 1, 2]
        self.alphabet = [0, 1]
        self.transitions = []
        self.initial_state = 0
        self.accept_state = 1
        self.reject_state = 2

    def from_json(json_string: str) -> 'TuringMachine':
        pass

class Model:
    domain: List[object]
    interpretations: Dict[str, Union[List[str], str, Dict[str, str]]]

    def __init__(self):
        self.domain = []
        self.interpretations = {}

    def from_json(json_string: str) -> 'Model':
        pass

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

    def __init__(self, value: str, children=None, parent=None):
        self.value = value
        self.children = children or []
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

    def as_tree_str(self, depth=0) -> str:
        result = depth * "    " + self.value + "\n"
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

def parse_prefix_string(prefix_str: str) -> ExpressionTree:
    prefix_str = prefix_str.replace(" ", "")
    valid_chars = set("=|!&>@#(),") | set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789[]")
    if not all(c in valid_chars for c in prefix_str):
        raise SyntaxError("Error: character not valid")
    if prefix_str.count('(') != prefix_str.count(')'):
        raise SyntaxError("Error: Ensure balanced parentheses")

    def parse_expression(index: int):
        if index >= len(prefix_str):
            raise SyntaxError("Error: unexpected end")
        value = ""
        while index < len(prefix_str) and prefix_str[index] not in (
            Alphabet.descend_seperator, Alphabet.ascend_seperator, Alphabet.level_seperator
        ):
            value += prefix_str[index]
            index += 1
        node = ExpressionTree(value, [], None)
        if index < len(prefix_str) and prefix_str[index] == Alphabet.descend_seperator:
            index += 1
            while index < len(prefix_str):
                if prefix_str[index] == Alphabet.ascend_seperator:
                    index += 1
                    break
                child, index = parse_expression(index)
                node.add_child(child)
                if index < len(prefix_str) and prefix_str[index] == Alphabet.level_seperator:
                    index += 1
        return node, index

    root, final_index = parse_expression(0)
    if final_index != len(prefix_str):
        raise SyntaxError("Error: Extra characters")
    return root

def well_formed_expression_type(expression_str: str) -> Literal["Formula", "Term", "None"]:
    try:
        expression_str = expression_str.replace(" ", "")
        expr_tree = parse_prefix_string(expression_str)
        def is_term(node: ExpressionTree) -> bool:
            if re.fullmatch(r"[a-z]+(\[\d+\])?", node.value):
                return True
            if re.fullmatch(r"(?<!\[)\d+(?!\[)", node.value):
                return True
            if re.fullmatch(r"[a-z]+\[\d+\]", node.value):
                return all(is_term(child) for child in node.children)
            return False
        def is_formula(node: ExpressionTree) -> bool:
            if node.value == Alphabet.equality:
                return is_term(node.left) and is_term(node.right)
            if re.fullmatch(r"[A-Z]+(\[\d+\])?", node.value):
                return all(is_term(child) for child in node.children)
            if node.value == Alphabet.negation:
                return is_formula(node.child)
            if node.value in [Alphabet.conjunction, Alphabet.disjunction, Alphabet.implication]:
                return is_formula(node.left) and is_formula(node.right)
            if node.value.startswith(Alphabet.forall) or node.value.startswith(Alphabet.exists):
                return is_formula(node.child)
            return False
        if is_formula(expr_tree):
            return "Formula"
        if is_term(expr_tree):
            return "Term"
        return "None"
    except Exception:
        return "None"

def get_expression_signature_and_variables(expression: ExpressionTree, signature_and_vars: dict[str, Set[str]]):
    node_value = expression.value
    if node_value.startswith(Alphabet.forall) or node_value.startswith(Alphabet.exists):
        signature_and_vars["variables"].add(node_value[1:])
    elif re.fullmatch(r"[A-Z]+(\[\d+\])?", node_value):
        signature_and_vars["predicates"].add(node_value)
    elif re.fullmatch(r"[a-z]+(\[\d+\])?", node_value):
        if expression.arity() > 0:
            signature_and_vars["functions"].add(node_value)
        else:
            signature_and_vars["variables"].add(node_value)
    elif re.fullmatch(r"(?<!\[)\d+(?!\[)", node_value):
        signature_and_vars["constants"].add(node_value)
    for child_node in expression.children:
        get_expression_signature_and_variables(child_node, signature_and_vars)

def nnf_simplify(expression: ExpressionTree) -> ExpressionTree:
    
    if re.fullmatch(r"[A-Z]+(\[\d+\])?", expression.value) or expression.value == Alphabet.equality:
        return ExpressionTree(expression.value, [nnf_simplify(child) for child in expression.children], None)
    if re.fullmatch(r"[a-z]+(\[\d+\])?|(?![\[])\d+(?![\[])", expression.value) and expression.arity() == 0:
        return ExpressionTree(expression.value, [], None)

    if expression.value == Alphabet.implication:
        not_A = ExpressionTree.not_expr()
        not_A.child = nnf_simplify(expression.left)
        or_node = ExpressionTree.or_expr()
        or_node.left = nnf_simplify(not_A)
        or_node.right = nnf_simplify(expression.right)
        return or_node

    if expression.value == Alphabet.negation:
        child = expression.child
        
        if child.value == Alphabet.negation:
            return nnf_simplify(child.child)
        
        if child.value == Alphabet.conjunction:
            not_left = ExpressionTree.not_expr()
            not_left.child = nnf_simplify(child.left)
            not_right = ExpressionTree.not_expr()
            not_right.child = nnf_simplify(child.right)
            or_node = ExpressionTree.or_expr()
            or_node.left = nnf_simplify(not_left)
            or_node.right = nnf_simplify(not_right)
            return or_node
        
        if child.value == Alphabet.disjunction:
            not_left = ExpressionTree.not_expr()
            not_left.child = nnf_simplify(child.left)
            not_right = ExpressionTree.not_expr()
            not_right.child = nnf_simplify(child.right)
            and_node = ExpressionTree.and_expr()
            and_node.left = nnf_simplify(not_left)
            and_node.right = nnf_simplify(not_right)
            return and_node
        
        if child.value == Alphabet.implication:
            not_B = ExpressionTree.not_expr()
            not_B.child = nnf_simplify(child.right)
            and_node = ExpressionTree.and_expr()
            and_node.left = nnf_simplify(child.left)
            and_node.right = nnf_simplify(not_B)
            return and_node
    
        if child.value.startswith(Alphabet.forall):
            not_A = ExpressionTree.not_expr()
            not_A.child = nnf_simplify(child.child)
            exists_node = ExpressionTree.exists_expr(child.value[1:])
            exists_node.child = nnf_simplify(not_A)
            return exists_node
    
        if child.value.startswith(Alphabet.exists):
            not_A = ExpressionTree.not_expr()
            not_A.child = nnf_simplify(child.child)
            forall_node = ExpressionTree.forall_expr(child.value[1:])
            forall_node.child = nnf_simplify(not_A)
            return forall_node
        
        if re.fullmatch(r"[A-Z]+(\[\d+\])?", child.value) or child.value == Alphabet.equality:
            return ExpressionTree(Alphabet.negation, [ExpressionTree(child.value, [nnf_simplify(c) for c in child.children], None)], None)
        
        return ExpressionTree(Alphabet.negation, [nnf_simplify(child)], None)

    if expression.value == Alphabet.conjunction:
        and_node = ExpressionTree.and_expr()
        and_node.left = nnf_simplify(expression.left)
        and_node.right = nnf_simplify(expression.right)
        return and_node
    if expression.value == Alphabet.disjunction:
        or_node = ExpressionTree.or_expr()
        or_node.left = nnf_simplify(expression.left)
        or_node.right = nnf_simplify(expression.right)
        return or_node
    if expression.value.startswith(Alphabet.forall):
        forall_node = ExpressionTree.forall_expr(expression.value[1:])
        forall_node.child = nnf_simplify(expression.child)
        return forall_node
    if expression.value.startswith(Alphabet.exists):
        exists_node = ExpressionTree.exists_expr(expression.value[1:])
        exists_node.child = nnf_simplify(expression.child)
        return exists_node

    return ExpressionTree(expression.value, [nnf_simplify(child) for child in expression.children], None)

def evaluate_expression(model: Model, expression: ExpressionTree, assignments: dict[str, object] = {}) -> object:
    v = expression.value
    if v == Alphabet.negation:
        return not evaluate_expression(model, expression.child, assignments)
    elif v == Alphabet.conjunction:
        return evaluate_expression(model, expression.left, assignments) and evaluate_expression(model, expression.right, assignments)
    elif v == Alphabet.disjunction:
        return evaluate_expression(model, expression.left, assignments) or evaluate_expression(model, expression.right, assignments)
    elif v == Alphabet.implication:
        return (not evaluate_expression(model, expression.left, assignments)) or evaluate_expression(model, expression.right, assignments)
    elif v == Alphabet.equality:
        left = eval_term(expression.left, model, assignments)
        right = eval_term(expression.right, model, assignments)
        return left == right
    elif v.startswith(Alphabet.forall):
        variable = v[1:]
        for d in model.domain:
            assignments[variable] = d
            if not evaluate_expression(model, expression.child, assignments):
                return False
        return True
    elif v.startswith(Alphabet.exists):
        variable = v[1:]
        for d in model.domain:
            assignments[variable] = d
            if evaluate_expression(model, expression.child, assignments):
                return True
        return False
    elif v in model.interpretations and isinstance(model.interpretations[v], list):
        args = [eval_term(child, model, assignments) for child in expression.children]
        key = ",".join(args)
        return key in model.interpretations[v]
    return eval_term(expression, model, assignments)

def eval_term(expression: ExpressionTree, model: Model, assignments: dict[str, object]) -> object:
    v = expression.value
    if v in assignments:
        return assignments[v]
    elif v in model.interpretations:
        interp = model.interpretations[v]
        if isinstance(interp, str):  
            return interp
        elif isinstance(interp, dict):  
            args = [eval_term(child, model, assignments) for child in expression.children]
            key = ",".join(args)
            return interp.get(key)
    return v

def construct_empty_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_state_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_symbol_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_cell_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_transitions_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_halt_formula(M: TuringMachine) -> ExpressionTree:
    pass

def construct_machine_formula(M: TuringMachine) -> ExpressionTree:
    pass

if __name__ == "__main__":
    expr_input = input().strip()
    try:
        expr_tree = parse_prefix_string(expr_input)
        nnf_tree = nnf_simplify(expr_tree)
        print(nnf_tree.as_prefix_str())
    except:
        print("Invalid expression")
