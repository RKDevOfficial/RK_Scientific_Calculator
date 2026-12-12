import csv
import math
import pytest
from core.converter import convert
from core.equations import solve_equation
from core.expressions import ExpressionError
from core.graph import sample_graph
from services.export_service import export_history
from database.history import History

@pytest.mark.parametrize('value,category,source,target,expected',[
    (1,'Length','km','m',1000),(1,'Mass','lb','kg',.45359237),
    (32,'Temperature','°F','°C',0),(0,'Temperature','°C','K',273.15),
    (1,'Data (decimal/binary)','KiB','B',1024),(90,'Angle','deg','rad',math.pi/2),
    (36,'Speed','km/h','m/s',10),(1,'Volume','US gal','L',3.785411784),
    (1,'Area','hectare','m²',10000),(2,'Time','h','s',7200)])
def test_convert(value,category,source,target,expected):
    assert convert(value,category,source,target)==pytest.approx(expected)

@pytest.mark.parametrize('args',[(-1,'Temperature','K','°C'),(float('inf'),'Length','m','km'),(1,'Length','kg','m')])
def test_bad_convert(args):
    with pytest.raises(ValueError): convert(*args)

@pytest.mark.parametrize('equation,expected', [('x^2-5*x+6=0',[2,3]),('2*x=6',[3]),('x^2+1=0',[-1j,1j]),('x^3-x=0',[-1,0,1]),('x^4-5*x^2+4=0',[-2,-1,1,2]),('(x-2)/2=3',[8])])
def test_equations(equation,expected):
    assert solve_equation(equation)==pytest.approx(expected)

@pytest.mark.parametrize('equation',['x^5=0','1=2','x=x','__import__("os")','1/x=0','2x=0','x=','x=1=2'])
def test_bad_equations(equation):
    with pytest.raises(ExpressionError): solve_equation(equation)

def test_graph():
    xs,ys=sample_graph('x^2',-2,2,count=5)
    assert xs==[-2,-1,0,1,2] and ys==[4,1,0,1,4]

def test_graph_domain():
    _,ys=sample_graph('1/x',-1,1,count=3)
    assert math.isnan(ys[1])

@pytest.mark.parametrize('args',[('x',2,1),('unknown(x)',0,1),('x',0,float('inf'))])
def test_bad_graph(args):
    with pytest.raises(ValueError): sample_graph(*args)

def test_csv(tmp_path):
    history=History(tmp_path/'history.db'); history.add('-1+2',1,'DEG')
    path=tmp_path/'out.csv'; export_history(path,history.all())
    with path.open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))
    assert rows[1][:3]==["'-1+2",'1.0','DEG']
