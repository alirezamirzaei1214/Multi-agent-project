"""Calculator tool — safe math evaluation for exact numbers (percent, average...).
Uses Python's ast module: only numbers and + - * / ** % ( ) are allowed."""
import ast
import operator

from tools.registry import register_tool

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}
_ALLOWED_UNARYOPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        return _ALLOWED_BINOPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        return _ALLOWED_UNARYOPS[type(node.op)](_eval_node(node.operand))
    raise ValueError(f"not allowed: {type(node).__name__}")


def calculate(expression: str) -> dict:
    """Evaluate a math expression safely. Example: '(120/1500)*100' -> 8.0"""
    try:
        tree = ast.parse(expression, mode="eval")
        value = _eval_node(tree)
        rounded = round(value, 4)
        return {"expression": expression, "result": rounded, "ok": True}
    except Exception as e:
        return {"expression": expression, "result": None, "ok": False, "error": str(e)}


register_tool(
    "calculate",
    "safe math evaluation; input: expression (e.g. '(120/1500)*100'), output: result",
    calculate,
)
