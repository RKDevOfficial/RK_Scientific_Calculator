"""Whitelisted real-number scientific functions."""
import math


def functions(degrees: bool):
    angle = math.radians if degrees else lambda x: x
    output_angle = math.degrees if degrees else lambda x: x

    def factorial(x):
        if x < 0 or x > 170 or x != int(x):
            raise ValueError('Factorial requires an integer from 0 to 170.')
        return math.factorial(int(x))

    def tangent(x):
        a = angle(x)
        if abs(math.cos(a)) < 1e-15:
            raise ValueError('Tangent is undefined at this angle.')
        return math.tan(a)

    return {
        'sin': lambda x: math.sin(angle(x)),
        'cos': lambda x: math.cos(angle(x)),
        'tan': tangent,
        'asin': lambda x: output_angle(math.asin(x)),
        'acos': lambda x: output_angle(math.acos(x)),
        'atan': lambda x: output_angle(math.atan(x)),
        'sqrt': math.sqrt, 'log': math.log10, 'ln': math.log,
        'exp': math.exp, 'abs': abs, 'factorial': factorial,
        'percent': lambda x: x / 100, 'reciprocal': lambda x: 1/x,
    }
