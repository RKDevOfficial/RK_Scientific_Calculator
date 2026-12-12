import math
import pytest
from core.calculator import Calculator
from core.expressions import ExpressionError
from database.history import History

@pytest.mark.parametrize('expression, expected', [('10+5',15),('20-8',12),('7*6',42),('100/4',25),('2^10',1024),('20+5*3',35),('(20+5)*3',75),('-15+20',5),('10%3',1),('0.1+0.2',.3),('5×4',20),('20÷4',5),('sin(30)',.5),('cos(60)',.5),('tan(45)',1),('asin(0.5)',30),('sqrt(144)',12),('log(1000)',3),('ln(e)',1),('factorial(5)',120),('percent(250)',2.5),('reciprocal(4)',.25),('π',math.pi),('exp(0)',1)])
def test_values(expression, expected):
    assert Calculator().calculate(expression) == pytest.approx(expected)

@pytest.mark.parametrize('expression',['10/0','','5+','hello',"__import__('os')",'2//3','2^1001','(-1)^0.5','1e309','True','sqrt(-1)','factorial(171)','factorial(2.5)','tan(90)','sin(1,2)','(1).__class__','log(0)','2^999^999'])
def test_invalid(expression):
    with pytest.raises(ExpressionError): Calculator().calculate(expression)

def test_state():
    c = Calculator(); c.degrees = False
    assert c.calculate('sin(pi/2)') == pytest.approx(1)
    c.calculate('10+5'); c.change_memory(1)
    assert c.calculate('Ans+M') == 30
    c.clear(); assert c.get_last_result() is None

def test_history(tmp_path):
    path = tmp_path / 'history.sqlite3'; h = History(path)
    h.add('2+2', 4, 'DEG'); h.add('sin(0)', 0, 'RAD')
    assert History(path).recent()[0][:3] == ('sin(0)', 0, 'RAD')
    h.clear(); assert h.recent() == []
