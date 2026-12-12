from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QPlainTextEdit)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
from core.converter import UNITS, convert
from core.equations import solve_equation
from core.graph import sample_graph


class ToolDialog(QDialog):
    def __init__(self, parent, title, width=500, height=350):
        super().__init__(parent)
        self.setWindowTitle(title); self.resize(width,height)
        self.setStyleSheet(parent.styleSheet())
        self.layout = QVBoxLayout(self)
        self.form = QFormLayout(); self.layout.addLayout(self.form)
        self.status = QLabel(''); self.status.setWordWrap(True)

    def finish_form(self, label, action):
        button=QPushButton(label); button.clicked.connect(action)
        self.layout.addWidget(button); self.layout.addWidget(self.status)


class ConverterDialog(ToolDialog):
    def __init__(self,parent):
        super().__init__(parent,'RK / Unit converter')
        self.category=QComboBox(); self.category.addItems(list(UNITS))
        self.source=QComboBox(); self.target=QComboBox()
        self.value=QLineEdit('1'); self.result=QLineEdit(); self.result.setReadOnly(True)
        for label,field in [('Category',self.category),('Value',self.value),('From',self.source),('To',self.target),('Result',self.result)]:
            self.form.addRow(label,field)
        self.category.currentTextChanged.connect(self.update_units)
        self.finish_form('Convert',self.run); self.layout.addStretch()
        self.value.returnPressed.connect(self.run); self.update_units(self.category.currentText())

    def update_units(self,category):
        for combo in (self.source,self.target):
            combo.clear(); combo.addItems(list(UNITS[category]))
        self.target.setCurrentIndex(1); self.result.clear(); self.status.clear()

    def run(self):
        try:
            result=convert(self.value.text(),self.category.currentText(),self.source.currentText(),self.target.currentText())
            self.result.setText(format(result,'.15g')); self.status.setText('Conversion successful.')
        except (ValueError,OverflowError) as exc:
            self.result.clear(); self.status.setText(str(exc))


class EquationDialog(ToolDialog):
    def __init__(self,parent):
        super().__init__(parent,'RK / Polynomial equation solver')
        self.expression=QLineEdit('x^2 - 5*x + 6 = 0'); self.expression.setMaxLength(256)
        self.form.addRow('Equation',self.expression)
        self.layout.addWidget(QLabel('Degree 1–4 · Explicit multiplication (2*x) · Approximate real or complex roots'))
        self.finish_form('Solve equation',self.run)
        self.results=QPlainTextEdit(); self.results.setReadOnly(True); self.layout.addWidget(self.results,1)
        self.expression.returnPressed.connect(self.run)

    def run(self):
        try:
            roots=solve_equation(self.expression.text())
            self.results.setPlainText('\n'.join(f'x{i+1} ≈ '+(format(z.real,'.12g') if z.imag==0 else f'{z.real:.12g}{z.imag:+.12g}i') for i,z in enumerate(roots)))
            self.status.setText('Approximate roots; repeated or ill-conditioned roots may lose precision.')
        except ValueError as exc:
            self.results.clear(); self.status.setText(str(exc))


class GraphDialog(ToolDialog):
    def __init__(self,parent):
        super().__init__(parent,'RK / Function plotter',850,650)
        self.expression=QLineEdit('sin(x)'); self.expression.setMaxLength(512)
        self.start=QLineEdit('-10'); self.end=QLineEdit('10')
        self.mode=QComboBox(); self.mode.addItems(['RAD','DEG'])
        for label,field in [('f(x)',self.expression),('x minimum',self.start),('x maximum',self.end),('Angle mode',self.mode)]:
            self.form.addRow(label,field)
        self.finish_form('Plot function',self.run)
        self.figure=Figure(figsize=(7,4),layout='tight'); self.canvas=FigureCanvasQTAgg(self.figure)
        self.layout.addWidget(NavigationToolbar2QT(self.canvas,self)); self.layout.addWidget(self.canvas,1)
        self.expression.returnPressed.connect(self.run); self.run()

    def run(self):
        try:
            xs,ys=sample_graph(self.expression.text(),float(self.start.text()),float(self.end.text()),degrees=self.mode.currentText()=='DEG')
            self.figure.clear(); ax=self.figure.add_subplot(111)
            ax.plot(xs,ys,color='#2563eb',linewidth=1.7); ax.axhline(0,color='gray',linewidth=.7); ax.axvline(0,color='gray',linewidth=.7)
            ax.grid(alpha=.25); ax.set_xlabel('x'); ax.set_ylabel('f(x)'); ax.set_title('Function graph',parse_math=False)
            self.canvas.draw_idle(); self.status.setText('501 samples. Undefined samples are omitted; discontinuities may be approximated inaccurately.')
        except (ValueError,OverflowError) as exc:
            self.status.setText(str(exc))
