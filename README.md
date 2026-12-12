# RK Scientific Calculator â€” v1.0 source release

An offline Windows-oriented desktop scientific calculator with a PySide6 interface and SQLite history. The calculator and graph parser use a bounded AST allowlist, not unrestricted `eval`.

## Features
- Real-number arithmetic, trigonometry, logarithms, factorial, memory, Ans, DEG/RAD, dark/light themes and keyboard entry.
- Persistent local calculation history, history reuse and CSV export (formula-like expressions are prefixed with an apostrophe for spreadsheet safety).
- Approximate polynomial equation solver, degrees 1â€“4, including complex roots. Use explicit multiplication, e.g. `x^2-5*x+6=0`.
- Single-function graphing with adjustable bounds, degree/radian mode, zoom, pan and image save via Matplotlib. Finite sampling may miss discontinuities.
- Nine unit categories including temperature, mass, length, speed, area, volume, time, angles and data size.

## Run on Windows
From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip check
python -m pytest tests -q
python main.py
```

Existing requirements include PySide6, Matplotlib, pytest and PyInstaller. NumPy is required by Matplotlib and the equation solver. If missing, install using `python -m pip install PySide6 matplotlib numpy pytest pyinstaller`. The existing virtual environment, requirements and data need not be replaced by this update.

## Build a standalone distribution
Close the running calculator and execute:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_windows.ps1
```

The policy bypass applies only to this script invocation. Run only after inspecting the script. The output is `dist\RK_Scientific_Calculator\RK_Scientific_Calculator.exe`; distribute the entire folder, including `_internal`, not just the executable. The build script stops if tests fail. This is a portable application directory, not an installer.

Source execution keeps history and settings in `data/` beside main.py. Packaged execution creates its own `data/` beside the executable, requiring a writable directory. Copy history manually only while both applications are closed. Do not publish personal history to GitHub.

## Limitations and verification
Double precision floating point, not exact symbolic arithmetic; solver limited to polynomial equations. `%` typed directly means modulo, while the percent button wraps an expression in `percent(...)`. Graphs sample 501 points and do not guarantee detection of asymptotes. `Ans` and `M` are session-dependent. Core automated tests passed and all source files compiled in the development environment. Qt GUI and Windows packaging must be tested on Windows before tagging a release. No executable is included in the source archive.

## Application Demo

### Scientific Calculator
![Calculator](demo/screenshots/01-scientific-calculator.png)

### Equation Solver
![Equation Solver](demo/screenshots/04-equation-solver.png)

### Interactive Graph Plotting
![Graph Plotting](demo/screenshots/graph-plotting.png)

### Unit Converter
![Unit Converter](demo/screenshots/06-unit-converter.png)

### Calculation History
![History](demo/screenshots/calculation-history.png)

### Light Theme
![Light Theme](demo/screenshots/light-theme.png)

