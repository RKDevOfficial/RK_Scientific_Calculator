from core.expressions import ExpressionParser, ExpressionError
import math


class Calculator:
    def __init__(self):
        self.parser = ExpressionParser()
        self.last_result = None
        self.degrees = True
        self.memory = 0.0

    def calculate(self, expression):
        result = self.parser.evaluate(expression, degrees=self.degrees,
                                      ans=self.last_result or 0.0, memory=self.memory)
        self.last_result = result
        return result

    def get_last_result(self):
        return self.last_result

    def clear(self):
        self.last_result = None

    def change_memory(self, sign):
        if self.last_result is None:
            raise ExpressionError('Calculate a result first.')
        value = self.memory + sign * self.last_result
        if not math.isfinite(value):
            raise ExpressionError('Memory exceeds numerical limits.')
        self.memory = value
