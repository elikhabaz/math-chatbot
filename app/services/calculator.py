"""Bounded arithmetic for the teacher's calculator; never executes Python code."""

import ast
import operator
import re
from fractions import Fraction


DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫×÷−", "01234567890123456789.*/-")
OPERATIONS = {ast.Add: operator.add, ast.Sub: operator.sub,
              ast.Mult: operator.mul, ast.Div: operator.truediv}


def calculate(expression: str) -> str:
    text = expression.translate(DIGITS).strip()
    if not text or len(text) > 160 or not re.fullmatch(r"[0-9.\s()+*/-]+", text):
        raise ValueError("فقط عدد و جمع، تفریق، ضرب، تقسیم و پرانتز مجاز است.")
    try:
        tree = ast.parse(text, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 80:
            raise ValueError("عبارت خیلی طولانی است.")

        def visit(node):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                result = Fraction(ast.get_source_segment(text, node))
            elif isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
                result = OPERATIONS[type(node.op)](visit(node.left), visit(node.right))
            elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                result = visit(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
            else:
                raise ValueError("این عملیات پشتیبانی نمی‌شود.")
            if abs(result.numerator) > 10**18 or result.denominator > 10**18:
                raise ValueError("عدد خارج از محدوده است.")
            return result

        result = visit(tree.body)
    except (SyntaxError, ZeroDivisionError, OverflowError, RecursionError) as error:
        raise ValueError("عبارت نامعتبر است یا تقسیم بر صفر دارد.") from error
    return str(result)


CALCULATOR_TOOL = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "محاسبه دقیق جمع، تفریق، ضرب، تقسیم و کسرها. برای محاسبات از این ابزار استفاده کن. درصد را به تقسیم بر ۱۰۰ تبدیل کن.",
        "parameters": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
            "additionalProperties": False,
        },
    },
}
