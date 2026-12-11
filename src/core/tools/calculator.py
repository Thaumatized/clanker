"""
Module for handling calculator-related tools.
"""
import math
import ast
import operator

# Create a dictionary of allowed math functions
math_dict = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}

# Define supported operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.BitXor: operator.xor,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
    ast.Not: operator.not_,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
}


def safe_eval(expr: str) -> str:
    """
    Safely evaluate a mathematical expression.
    """
    try:
        # Use ast.parse to check the expression tree
        tree = ast.parse(expr, mode='eval')

        def eval_node(node):
            if isinstance(node, ast.Num): # < 3.8
                return node.n
            elif isinstance(node, ast.Constant): # >= 3.8
                return node.value
            elif isinstance(node, ast.BinOp):
                return OPERATORS[type(node.op)](eval_node(node.left), eval_node(node.right))
            elif isinstance(node, ast.UnaryOp):
                return OPERATORS[type(node.op)](eval_node(node.operand))
            elif isinstance(node, ast.Call):
                # Resolve the function to call
                func = node.func
                func_to_call = None

                if isinstance(func, ast.Name):
                    # Handle direct calls like sqrt(16)
                    if func.id in math_dict:
                        func_to_call = math_dict[func.id]
                elif isinstance(func, ast.Attribute):
                    # Handle attribute calls like math.sqrt(16)
                    if isinstance(func.value, ast.Name) and func.value.id == 'math':
                        if func.attr in math_dict:
                            func_to_call = math_dict[func.attr]

                if func_to_call is None:
                    raise ValueError(f"Unsupported or unknown function: {ast.dump(func)}")

                # Evaluate all arguments and call the function
                args = [eval_node(arg) for arg in node.args]
                return func_to_call(*args)

            else:
                raise ValueError("Unsupported operation")

        result = eval_node(tree.body)
        return str(result)
    except Exception as e:
        return f"ERROR: Could not evaluate expression: {str(e)}"

def calculate(expression: str) -> str:
    """
    Evaluates a mathematical expression provided as a string.

    Args:
        expression: A string representing the math problem (e.g., "2 + 2", "sqrt(16)").
    """
    return safe_eval(expression)

calculate_config = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "Evaluates a mathematical expression provided as a string. The expression uses python syntax, for example exponent would be {\"expression\": \"2**3\"}",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The mathematical expression to evaluate."
                }
            },
            "required": ["expression"]
        }
    }
}
