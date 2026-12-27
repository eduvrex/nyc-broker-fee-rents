"""Optional: turn MEMO.md into a one-page MEMO.pdf. Needs the 'markdown' package and Google Chrome."""
import subprocess, sys, tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
STYLE = """@page { size: letter; margin: 0.35in 0.65in; }
body { font: 9.2pt/1.3 Helvetica, Arial, sans-serif; color: #191919; }
h1 { font-size: 17pt; margin: 0 0 2pt; } h1 + p { color: #666; margin-top: 0; }
p { margin: 0 0 5pt; } img { width: 60%; display: block; margin: 0 auto; }
table { border-collapse: collapse; width: 100%; margin: 0 0 7pt; }
th, td { text-align: left; padding: 1pt 6pt; border-bottom: 1px solid #ddd; }"""

body = markdown.markdown((ROOT / "MEMO.md").read_text(), extensions=["tables"])
with tempfile.TemporaryDirectory() as tmp:
    page = Path(tmp) / "memo.html"
    page.write_text(f"<!doctype html><meta charset='utf-8'><title>Did New York's broker fee law raise rents?</title>"
                    f"<base href='{ROOT.as_uri()}/'><style>{STYLE}</style>{body}")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={tmp}/profile",
                    f"--print-to-pdf={ROOT / 'MEMO.pdf'}", page.as_uri()], check=True, capture_output=True, timeout=60)
print("Wrote MEMO.pdf")
