
# tools.py

import ast
import operator
import requests

from config import API_BASE_URL

# --------------------------------
# 1. Safe Math Tool
# --------------------------------

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Mod: operator.mod
}

def evaluate_math(node):

    if isinstance(node, ast.Constant):

        if type(node.value) in (int, float):
            return node.value

        raise ValueError("Only numbers are allowed.")

    elif isinstance(node, ast.BinOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operator.")

        left = evaluate_math(node.left)
        right = evaluate_math(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Power is too large.")

        return operation(left, right)

    elif isinstance(node, ast.UnaryOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operator.")

        return operation(evaluate_math(node.operand))

    else:

        raise ValueError("Invalid mathematical expression.")

def math_tool(expression):

    try:

        tree = ast.parse(expression, mode="eval")

        result = evaluate_math(tree.body)

        return {
            "success": True,
            "result": result
        }

    except Exception as e:

        raise ValueError(f"Math error: {e}")

# --------------------------------
# 2. API Tool
# --------------------------------


def api_tool(post_id):

    if not isinstance(post_id, int) or isinstance(post_id, bool):
        raise ValueError("post_id must be an integer.")

    if post_id < 1:
        raise ValueError("post_id must be greater than zero.")

    url = f"{API_BASE_URL}/posts/{post_id}"

    response = requests.get(
        url,
        timeout=15
    )

    if response.status_code == 404:
        raise ValueError(
            f"Post {post_id} not found (404)."
        )

    response.raise_for_status()

    data = response.json()

    return {
        "success": True,
        "post_id": data["id"],
        "title": data["title"],
        "body": data["body"]
    }

# --------------------------------
# 3. Tool Registry
# --------------------------------

TOOLS = {

    "math_tool": math_tool,

    "api_tool": api_tool

}

# --------------------------------
# 4. Tool Dispatcher
# --------------------------------

def execute_tool(action, action_input):

    if action not in TOOLS:

        raise ValueError(
            f"Unknown tool: {action}"
        )

    tool = TOOLS[action]

    return tool(**action_input)