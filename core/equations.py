"""Restricted polynomial parser and approximate roots, degree 1–4."""
import ast
import math
import numpy as np
from core.expressions import ExpressionError


def solve_equation(expression):
    s = expression.strip().translate(str.maketrans({'×':'*','÷':'/','−':'-'})).replace('^','**')
    if not s or len(s)>256 or s.count('=')>1:
        raise ExpressionError('Enter one equation, up to 256 characters.')
    left, _, right = s.partition('=')
    if '=' not in s:
        right = '0'
    def parse(text):
        tree = ast.parse(text.strip(), mode='eval')
        if sum(1 for _ in ast.walk(tree)) > 100:
            raise ExpressionError('Equation is too complex.')
        return node(tree.body)
    def checked(p):
        p = np.trim_zeros(p, 'b')
        if len(p)>5 or not np.all(np.isfinite(p)) or np.any(np.abs(p)>1e100):
            raise ExpressionError('Polynomial exceeds degree or coefficient limits.')
        return p if len(p) else np.array([0.])
    def node(n):
        if isinstance(n, ast.Constant) and type(n.value) in (int,float):
            return checked(np.array([float(n.value)]))
        if isinstance(n, ast.Name) and n.id=='x':
            return np.array([0.,1.])
        if isinstance(n, ast.UnaryOp) and isinstance(n.op,(ast.UAdd,ast.USub)):
            return node(n.operand)*(-1 if isinstance(n.op,ast.USub) else 1)
        if isinstance(n, ast.BinOp):
            a,b=node(n.left),node(n.right)
            if isinstance(n.op,ast.Add): return checked(np.polynomial.polynomial.polyadd(a,b))
            if isinstance(n.op,ast.Sub): return checked(np.polynomial.polynomial.polysub(a,b))
            if isinstance(n.op,ast.Mult): return checked(np.convolve(a,b))
            if isinstance(n.op,ast.Div) and len(b)==1 and b[0]!=0: return checked(a/b[0])
            if isinstance(n.op,ast.Pow) and len(b)==1 and b[0] in (0,1,2,3,4):
                p=np.array([1.])
                for _ in range(int(b[0])): p=checked(np.convolve(p,a))
                return p
        raise ExpressionError('Use x, numbers, +, -, *, division by constants, and powers 0–4. Use explicit multiplication.')
    try:
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            p=checked(np.polynomial.polynomial.polysub(parse(left),parse(right)))
            if len(p)==1:
                raise ExpressionError('Infinitely many solutions.' if p[0]==0 else 'No solutions.')
            roots=np.roots(p[::-1])
            if not np.all(np.isfinite(roots)):
                raise ExpressionError('Roots exceed numerical limits.')
            return sorted((complex(r) for r in roots),key=lambda r:(r.real,r.imag))
    except (SyntaxError, OverflowError, FloatingPointError, np.linalg.LinAlgError, RecursionError):
        raise ExpressionError('Invalid or numerically unstable equation.') from None
