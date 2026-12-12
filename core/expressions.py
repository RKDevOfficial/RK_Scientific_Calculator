"""Bounded, allowlisted AST evaluator; never executes user Python code."""
import ast
import math
import operator
from core.scientific import functions


class ExpressionError(ValueError):
    pass


class ExpressionParser:
    OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub,
                 ast.Mult: operator.mul, ast.Div: operator.truediv,
                 ast.Pow: operator.pow, ast.Mod: operator.mod}
    UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
    MAX_LENGTH = 512
    MAX_NODES = 128
    MAX_EXPONENT = 1000

    def evaluate(self, expression: str, *, degrees=True, ans=0.0, memory=0.0, x=None):
        expression = expression.strip().translate(str.maketrans({'×':'*','÷':'/','−':'-','π':'pi','√':'sqrt'})).replace('^','**')
        if not expression or len(expression) > self.MAX_LENGTH:
            raise ExpressionError('Enter an expression of 1–512 characters.')
        try:
            tree = ast.parse(expression, mode='eval')
            if sum(1 for _ in ast.walk(tree)) > self.MAX_NODES:
                raise ExpressionError('Expression is too complex.')
            names = {'pi':math.pi, 'e':math.e, 'Ans':ans, 'ans':ans, 'M':memory}
            if x is not None:
                names['x'] = x
            return self._node(tree.body, functions(degrees), names)
        except ExpressionError:
            raise
        except ZeroDivisionError:
            raise ExpressionError('Cannot divide by zero.') from None
        except (SyntaxError, TypeError, RecursionError) as exc:
            raise ExpressionError('Invalid mathematical expression.') from None
        except OverflowError:
            raise ExpressionError('Result exceeds numerical limits.') from None
        except ValueError as exc:
            raise ExpressionError(str(exc)) from None

    @staticmethod
    def _finite(value):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ExpressionError('Only finite real-number results are supported.')
        return float(value)

    def _node(self, node, funcs, names):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return self._finite(node.value)
        if isinstance(node, ast.Name) and node.id in names:
            return self._finite(names[node.id])
        if isinstance(node, ast.BinOp) and type(node.op) in self.OPERATORS:
            left, right = self._node(node.left, funcs, names), self._node(node.right, funcs, names)
            if isinstance(node.op, ast.Pow) and abs(right) > self.MAX_EXPONENT:
                raise ExpressionError('Exponent exceeds allowed limits.')
            return self._finite(self.OPERATORS[type(node.op)](left, right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.UNARY_OPERATORS:
            return self._finite(self.UNARY_OPERATORS[type(node.op)](self._node(node.operand, funcs, names)))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in funcs and len(node.args) == 1 and not node.keywords:
            return self._finite(funcs[node.func.id](self._node(node.args[0], funcs, names)))
        raise ExpressionError('Unsupported mathematical expression.')
