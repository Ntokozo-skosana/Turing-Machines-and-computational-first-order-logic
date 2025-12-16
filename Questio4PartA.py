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
         """
            TODO: Parse the following JSON structure as a string into the TuringMachine 
            {
                // Always will have initial, accept and reject states
                "states": [ 0, 1, 2, ... ],
                // Always will have blank symbol as the first symbol, but does not need to be 0
                // Always will have end-of-tape symbol as the second symbol, but does not need to be 1
                "alphabet": [ 0, 1, ... ], 
                "transitions": [
                    // [ current state, read symbol, next state, write symbol, direction ]
                    // direction: L = -1, R = 1
                    [ 0, 0, 0, 0, 1 ],
                    [ 0, 1, 0, 0, -1 ],
                    ...
                ],
                "initial_state": 0, // Is an index into "states", will always exist in states, but does not need to be 0
                "accept_state": 1,  // Is an index into "states", will always exist in states, but does not need to be 1
                "reject_state": 2,  // Is an index into "states", will always exist in states, but does not need to be 2
            }
         """
         pass

class Model:
    domain: List[object]
    interpretations: Dict[str, Union[List[str], str, Dict[str, str]]]

    def __init__(self):
        self.domain = []
        self.interpretations = {}

    def from_json(json_string: str) -> 'Model':
        """
            TODO: Parse the following JSON structure as a string into the model
            {
                "domain": [ "0", "1", "2", ... ],
                "interpretations": {
                    "s": { "0":"1", "1":"2", ... } // A function is a JSON map
                    "P": [ "0,1", "0,2", "1,2", ... ] // A predicate is a JSON array
                    // A function / predicate with arity greater than 1
                    // have the different domain elements as one string seperated by a comma
                    // Unary: "a"
                    // Binary: "a,b"
                    // Ternary: "a,b,c"
                    // etc...
                    "0": "0" // A constant is a one-to-one lookup
                }
            }
        """
        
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

    # Helper Function
    # Replace Node A with Node B including the subtrees
    def replace(A: 'ExpressionTree', B: 'ExpressionTree'):
        B.parent = A.parent
        A.parent.children[A.parent.children.index(A)] = B

    # Helper Function
    # Only use left if self was created by _expr() methods
    # If you try use .left without populating the children array, it will throw an exception
    def get_left(self) -> 'ExpressionTree':
        return self.children[0]
    def set_left(self, value: 'ExpressionTree'):
        self.children[0] = value
        value.parent = self
    left = property(get_left, set_left)

    # Helper Function
    # Only call if self was created by _expr() methods
    # If you try use .right without populating the children array, it will throw an exception
    def get_right(self) -> 'ExpressionTree':
        return self.children[1]
    def set_right(self, value: 'ExpressionTree'):
        self.children[1] = value
        value.parent = self
    right = property(get_right, set_right)

    # Helper Function
    # Only call if self was created by _expr() methods
    # If you try use .child without populating the children array, it will throw an exception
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
                 result += child.as_prefix_str() + Alphabet.level_seperator + " "  # <-- added space here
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

#TODO: PartA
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

#Question1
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


#Question2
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

#Question3


#Question4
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


#TODO: PartB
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
    import json
    model_input = input().strip()
    model = Model()
    model_data = json.loads(model_input)
    model.domain = model_data["domain"]
    model.interpretations = model_data["interpretations"]

    while True:
        line = input().strip()
        if line.lower() == "done":
            break
        try:
            expr_tree = parse_prefix_string(line)
            result = evaluate_expression(model, expr_tree, {})
            print("T" if result else "F")
        except:
            print("F")
