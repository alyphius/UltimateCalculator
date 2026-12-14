# Ultimate Calculator

Two versions of the same multifunction calculator.

| Folder | What it is | Runs on |
|--------|-----------|---------|
| `desktop/` | Python + CustomTkinter app (scientific, programmer, graphing, matrix, stats, GPA, finance, health, converters, accent themes) | Windows / macOS / Linux |
| `index.html` | Single-file web app (scientific, graphing, matrix, equations, programmer, stats, converter, finance, health, GPA) | Any browser, phone friendly |

## Desktop
```bash
cd desktop
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python main.py
python -m unittest discover -s tests -t .      # run tests
```
Linux may need `sudo apt install python3-tk`.

## Web
Open `index.html` in a browser, or enable GitHub Pages (Settings, Pages, branch `main`, folder `/root`) to host it free.
