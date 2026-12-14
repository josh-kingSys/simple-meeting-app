import re
from pathlib import Path

pattern = re.compile(r'''<link\s+rel=["']stylesheet["']\s+href=["']\.?/?styles\.css["']\s*/?>''')
new = '''<link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">'''

for f in Path("templates").rglob("*.html"):
    text = f.read_text(encoding="utf-8")
    new_text = pattern.sub(new, text)
    if new_text != text:
        f.write_text(new_text, encoding="utf-8")
        print("updated", f)
