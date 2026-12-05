#!/usr/bin/env python3
"""Wrap a body HTML file, pre-render KaTeX, and print it to PDF."""
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/agent/repos/zeynep/phy1001")
CSS = ROOT / "src" / "study.css"
CHROME = "google-chrome"
RENDER_JS = ROOT / "src" / "render-math.js"

WRAPPER = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="file:///tmp/katex/katex/katex.min.css">
<link rel="stylesheet" href="file://{css}">
</head>
<body>
{body}
</body>
</html>
"""


def build(body_name: str, pdf_name: str, title: str) -> None:
    body = (ROOT / "src" / body_name).read_text(encoding="utf-8")
    html = (
        WRAPPER.replace("{title}", title)
        .replace("{css}", str(CSS))
        .replace("{body}", body)
    )
    raw_path = ROOT / "src" / (pathlib.Path(body_name).stem + ".raw.html")
    html_path = ROOT / "src" / (pathlib.Path(body_name).stem + ".full.html")
    raw_path.write_text(html, encoding="utf-8")
    subprocess.run(
        ["node", str(RENDER_JS), str(raw_path), str(html_path)],
        check=True,
    )
    pdf_path = ROOT / "pdf" / pdf_name
    profile = f"/tmp/chrome-phy-{pdf_name}"
    cmd = [
        "timeout",
        "60",
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--no-first-run",
        "--allow-file-access-from-files",
        f"--user-data-dir={profile}",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if not pdf_path.exists() or pdf_path.stat().st_size < 1000:
        sys.stderr.write(result.stderr[-2000:])
        raise SystemExit(f"PDF failed for {pdf_name}, chrome exit {result.returncode}")
    print(f"wrote {pdf_path} ({pdf_path.stat().st_size} bytes), chrome {result.returncode}")


if __name__ == "__main__":
    jobs = [
        ("01_harita.body.html", "01_Calisma_Haritasi.pdf", "PHY1001 Çalışma Haritası"),
        ("02_konu.body.html", "02_Konu_Anlatimi.pdf", "PHY1001 Konu Anlatımı"),
        ("03_formul.body.html", "03_Formul_Kagidi.pdf", "PHY1001 Formül Kağıdı"),
        ("04_sorular.body.html", "04_Soru_Cozumleri.pdf", "PHY1001 Soru Çözümleri"),
    ]
    only = sys.argv[1:] 
    for body, pdf, title in jobs:
        if only and body not in only and pdf not in only and body.split("_")[0] not in only:
            continue
        build(body, pdf, title)
