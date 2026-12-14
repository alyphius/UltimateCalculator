# Ultimate Calculator

A multifunctional desktop calculator built with **Python** and **CustomTkinter**.

## Features
| Page | What it does |
|------|--------------|
| Scientific | Trig (DEG/RAD), inverse trig, ln/log, roots, powers, factorial, nCr/nPr, memory, Ans, live result preview, history. Accepts `2π`, `5%`, `3!`, `2(3+4)`, `√9` |
| Programmer | HEX / DEC / OCT / BIN input and output, BYTE/WORD/DWORD/QWORD word sizes, AND OR XOR NOT, shifts, MOD, signed value, grouped bits |
| Graphing | Up to 4 functions of x, custom range, DEG/RAD, zoom/pan toolbar, asymptote handling |
| Matrix & Equations | A±B, A×B, det, inverse, transpose, rank, trace, eigenvalues, RREF, Aⁿ; linear systems typed as equations; polynomial / quadratic roots (complex too) |
| Statistics | Mean, median, mode, quartiles, variance, std. dev., CV, geometric mean + linear regression with R² |
| GPA | Semester GPA and CGPA, Ethiopia (4.0) and US (4.0) grading scales |
| Financial | Loan (extra payments, CSV export), mortgage (tax, insurance, HOA), compound interest with contributions |
| Health | BMI (metric/imperial), BMR + daily calories, exact age calculator |
| Converters | 10 unit categories (length, mass, area, volume, speed, time, data, energy, pressure, temperature); date tools incl. **Gregorian ⇄ Ethiopian calendar**, date difference, add/subtract days |

## Run
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Linux/macOS: source venv/bin/activate)
pip install -r requirements.txt
python main.py
```
Linux may also need Tk: `sudo apt install python3-tk`.

## Tests
```bash
python -m unittest discover -s tests -t .
```

## Build a Windows .exe
```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --collect-all customtkinter --name UltimateCalculator main.py
```

## Project layout
```
main.py            entry point
core/              pure-Python logic (no GUI) – fully unit tested
  safe_eval.py     AST-based safe expression evaluator
  programmer.py  matrix.py  stats.py  gpa.py  finance.py  health.py  converters.py
ui/                CustomTkinter pages (one file per page) + app.py shell
tests/             unittest suite
PROMPT.md          full prompt to regenerate / extend this project with an AI assistant
```
