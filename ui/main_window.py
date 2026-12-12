import sqlite3
from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QComboBox, QMessageBox, QSplitter, QFileDialog)
from core.calculator import Calculator
from core.expressions import ExpressionError
from database.history import History
from services.export_service import export_history


DARK = dict(bg='#101827', panel='#192538', field='#0d1522', text='#e7edf8', muted='#9baec8', border='#30435b', hover='#293d56', accent='#2563eb')
LIGHT = dict(bg='#eef2f7', panel='#ffffff', field='#ffffff', text='#17243a', muted='#52657e', border='#cbd5e1', hover='#dce8f7', accent='#2563eb')


def format_number(value):
    return format(value, '.15g')


class MainWindow(QMainWindow):
    def __init__(self, history_path):
        super().__init__()
        self.calc = Calculator()
        self.history = History(history_path)
        self.settings = QSettings(str(history_path.parent / 'settings.ini'), QSettings.Format.IniFormat)
        self.setWindowTitle('RK Scientific Calculator')
        self.resize(1000, 680)
        self.setMinimumSize(760, 540)
        root = QWidget(); self.setCentralWidget(root)
        outer = QVBoxLayout(root); outer.setContentsMargins(22, 22, 22, 16); outer.setSpacing(14)
        header = QHBoxLayout()
        title = QLabel('RK / Scientific Calculator'); title.setObjectName('heading')
        header.addWidget(title); header.addStretch()
        self.mode = QComboBox(); self.mode.addItems(['DEG', 'RAD'])
        self.mode.setCurrentText(self.settings.value('angle', 'DEG'))
        self.calc.degrees = self.mode.currentText() == 'DEG'
        self.mode.currentTextChanged.connect(self.set_mode); header.addWidget(self.mode)
        self.theme = QComboBox(); self.theme.addItems(['Dark', 'Light'])
        self.theme.setCurrentText(self.settings.value('theme', 'Dark'))
        self.theme.currentTextChanged.connect(self.apply_theme); header.addWidget(self.theme)
        outer.addLayout(header)
        tools = QHBoxLayout()
        for label, name in [('Equation solver','EquationDialog'), ('Function graph','GraphDialog'), ('Unit converter','ConverterDialog')]:
            button = QPushButton(label)
            button.clicked.connect(lambda checked=False, n=name: self.open_tool(n))
            tools.addWidget(button)
        export = QPushButton('Export history'); export.clicked.connect(self.export_history); tools.addWidget(export)
        outer.addLayout(tools)
        split = QSplitter(Qt.Orientation.Horizontal); outer.addWidget(split, 1)
        panel = QWidget(); left = QVBoxLayout(panel); left.setContentsMargins(0, 0, 10, 0); left.setSpacing(10)
        self.expression = QLineEdit(); self.expression.setPlaceholderText('Enter an expression, e.g. sin(30) + sqrt(81)'); self.expression.setMaxLength(512)
        self.expression.setObjectName('expression'); self.expression.returnPressed.connect(self.evaluate); left.addWidget(self.expression)
        self.result = QLineEdit('0'); self.result.setReadOnly(True); self.result.setAlignment(Qt.AlignmentFlag.AlignRight); self.result.setObjectName('result'); left.addWidget(self.result)
        self.feedback = QLabel('Ready  •  Real-number calculations'); self.feedback.setObjectName('muted'); self.feedback.setWordWrap(True); left.addWidget(self.feedback)
        grid = QGridLayout(); grid.setSpacing(7); left.addLayout(grid, 1)
        rows = [ ['sin','cos','tan','asin','acos','atan'], ['sqrt','x²','xʸ','log','ln','exp'], ['π','e','factorial','%','(',')'], ['MC','MR','M+','M−','Ans','AC'], ['7','8','9','÷','mod','⌫'], ['4','5','6','×','abs','1/x'], ['1','2','3','−','00','.'], ['0','+','='] ]
        for r, row in enumerate(rows):
            for c, key in enumerate(row):
                b = QPushButton(key); b.setMinimumHeight(39)
                if key == '=': b.setObjectName('equals')
                elif key in ['+','−','×','÷','AC','⌫']: b.setObjectName('operator')
                b.clicked.connect(lambda checked=False, k=key: self.handle(k))
                grid.addWidget(b, r, c, 1, 4 if key == '=' else 1)
            grid.setRowStretch(r, 1)
        for c in range(6): grid.setColumnStretch(c, 1)
        split.addWidget(panel)
        side = QWidget(); right = QVBoxLayout(side); right.setContentsMargins(10, 0, 0, 0)
        h = QHBoxLayout(); h.addWidget(QLabel('CALCULATION HISTORY')); h.addStretch()
        clear = QPushButton('Clear'); clear.clicked.connect(self.clear_history); h.addWidget(clear); right.addLayout(h)
        self.history_list = QListWidget(); self.history_list.itemDoubleClicked.connect(self.reuse); right.addWidget(self.history_list, 1)
        hint = QLabel('Double-click an entry to reuse its expression.'); hint.setWordWrap(True); hint.setObjectName('muted'); right.addWidget(hint)
        split.addWidget(side); split.setSizes([680, 290]); split.setStretchFactor(0, 3); split.setStretchFactor(1, 1)
        footer = QHBoxLayout(); note = QLabel('Enter: calculate   |   Esc: clear   |   %: divide by 100'); note.setObjectName('muted'); footer.addWidget(note); footer.addStretch(); version = QLabel('RK Developer Studio  /  v1.0'); version.setObjectName('muted'); footer.addWidget(version); outer.addLayout(footer)
        self.escape = QShortcut(QKeySequence('Esc'), self); self.escape.activated.connect(self.reset)
        self.apply_theme(self.theme.currentText()); self.refresh_history(); self.expression.setFocus()

    def apply_theme(self, theme):
        c = DARK if theme == 'Dark' else LIGHT
        self.setStyleSheet(f'''QWidget {{background:{c['bg']};color:{c['text']};font-family:Segoe UI, sans-serif;font-size:14px;}}
        QLabel#heading {{font-size:23px;font-weight:700;}} QLabel#muted {{color:{c['muted']};font-size:12px;}}
        QLineEdit,QListWidget,QComboBox {{background:{c['field']};border:1px solid {c['border']};border-radius:8px;padding:10px;selection-background-color:{c['accent']};}}
        QLineEdit#expression {{font-size:17px;}} QLineEdit#result {{font-size:36px;font-weight:600;padding:12px;}}
        QPushButton {{background:{c['panel']};border:1px solid {c['border']};border-radius:7px;padding:8px;font-weight:600;}}
        QPushButton:hover {{background:{c['hover']};}} QPushButton#operator {{background:{c['hover']};}} QPushButton#equals {{background:{c['accent']};color:white;border:none;}} QPushButton#equals:hover {{background:#1d4ed8;}}
        QListWidget::item {{padding:10px;border-bottom:1px solid {c['border']};}} QSplitter::handle {{background:{c['border']};width:1px;}}''')
        self.settings.setValue('theme', theme)

    def set_mode(self, mode):
        self.calc.degrees = mode == 'DEG'; self.settings.setValue('angle', mode)
        self.feedback.setText(f'Angle mode: {mode}')

    def reset(self):
        self.expression.clear(); self.result.setText('0'); self.feedback.setText('Ready'); self.expression.setFocus()

    def handle(self, key):
        if key == '=': self.evaluate(); return
        if key == 'AC': self.reset(); return
        if key == '⌫': self.expression.backspace(); self.expression.setFocus(); return
        if key == 'MC': self.calc.memory = 0; self.feedback.setText('Memory cleared'); return
        if key in ('M+', 'M−'):
            try:
                self.calc.change_memory(1 if key == 'M+' else -1)
                self.feedback.setText('Memory: ' + format_number(self.calc.memory))
            except ExpressionError as exc: self.feedback.setText(str(exc))
            return
        if key in ('%', '1/x'):
            text = self.expression.text().strip() or 'Ans'
            self.expression.setText(('percent' if key == '%' else 'reciprocal') + '(' + text + ')')
        else:
            mapping = {'x²':'^2','xʸ':'^','mod':'%','MR':'M','π':'pi'}
            funcs = {'sin','cos','tan','asin','acos','atan','sqrt','log','ln','exp','factorial','abs'}
            self.expression.insert(key+'(' if key in funcs else mapping.get(key,key))
        self.expression.setFocus()

    def evaluate(self):
        expression = self.expression.text()
        try:
            result = self.calc.calculate(expression)
        except ExpressionError as exc:
            self.feedback.setText(str(exc)); return
        self.result.setText(format_number(result)); self.feedback.setText('Calculation successful')
        try:
            self.history.add(expression, result, self.mode.currentText()); self.refresh_history()
        except sqlite3.Error as exc:
            self.feedback.setText(f'Calculated, but history could not be saved: {exc}')

    def refresh_history(self):
        self.history_list.clear()
        for expr, result, mode, date in self.history.recent():
            item = QListWidgetItem(f'{expr}\n= {format_number(result)}   [{mode}]')
            item.setData(Qt.ItemDataRole.UserRole, (expr, mode)); item.setToolTip(date)
            self.history_list.addItem(item)

    def reuse(self, item):
        expr, mode = item.data(Qt.ItemDataRole.UserRole)
        self.mode.setCurrentText(mode); self.expression.setText(expr); self.expression.setFocus()

    def clear_history(self):
        if QMessageBox.question(self, 'Clear history', 'Permanently delete all saved calculations?') == QMessageBox.StandardButton.Yes:
            try: self.history.clear(); self.refresh_history()
            except sqlite3.Error as exc: self.feedback.setText(str(exc))

    def open_tool(self, name):
        from ui import tools
        getattr(tools, name)(self).exec()

    def export_history(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Export calculation history', 'rk_history.csv', 'CSV files (*.csv)')
        if not path:
            return
        if not path.lower().endswith('.csv'):
            path += '.csv'
        try:
            export_history(path, self.history.all())
            self.feedback.setText('History exported successfully.')
        except (OSError, sqlite3.Error) as exc:
            self.feedback.setText(f'Export failed: {exc}')
