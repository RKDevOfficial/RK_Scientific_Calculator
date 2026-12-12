import math
from core.expressions import ExpressionParser, ExpressionError


def sample_graph(expression, start, end, *, degrees=False, count=501):
    if not all(map(math.isfinite,(start,end))) or not start<end or not math.isfinite(end-start):
        raise ValueError('Enter finite, increasing axis limits.')
    if not 2<=count<=2001:
        raise ValueError('Invalid sample count.')
    parser=ExpressionParser()
    xs=[start+(end-start)*(i/(count-1)) for i in range(count)]
    ys=[]
    for x in xs:
        try: ys.append(parser.evaluate(expression,degrees=degrees,x=x))
        except ExpressionError: ys.append(math.nan)
    if not any(map(math.isfinite,ys)):
        raise ValueError('No finite values in this interval. Check the expression and domain.')
    return xs,ys
