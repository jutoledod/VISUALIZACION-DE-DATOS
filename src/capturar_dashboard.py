"""Captura pantallazos del dashboard autocontenido HTML (o Streamlit) usando Playwright.

Por defecto captura dashboard/G04_Dashboard.html directamente vía file:// sin necesitar servidor,
y opcionalmente captura una instancia viva de Streamlit si se pasa --url http://localhost:8599.

Uso:
    python src/capturar_dashboard.py
    python src/capturar_dashboard.py --url http://localhost:8599
"""
from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "images"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=None, help="URL opcional de Streamlit (si se omite usa G04_Dashboard.html).")
    args = parser.parse_args()

    target = args.url or (ROOT / "dashboard" / "G04_Dashboard.html").resolve().as_uri()
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 960})
        page.goto(target, wait_until="networkidle")
        page.wait_for_timeout(1200)

        if args.url is None:
            # Captura vista 1 (Base)
            page.screenshot(path=str(IMG_DIR / "dashboard_tab1_base.png"), full_page=True)
            # Captura vista 1 en escenario -30%
            page.click('button[data-demand="-30"]')
            page.wait_for_timeout(500)
            page.screenshot(path=str(IMG_DIR / "dashboard_tab1_menos30.png"), full_page=True)
            # Volver a Base y capturar Tab 2 (Políticas) y Tab 4 (Explorador)
            page.click('button[data-demand="0"]')
            page.click("#tab-2")
            page.wait_for_timeout(600)
            page.screenshot(path=str(IMG_DIR / "dashboard_tab2_politicas.png"), full_page=True)
            page.click("#tab-4")
            page.wait_for_timeout(700)
            page.screenshot(path=str(IMG_DIR / "dashboard_tab4_explorar.png"), full_page=True)
            print("Capturas HTML guardadas en images/dashboard_tab*.png")
        else:
            page.screenshot(path=str(IMG_DIR / "dashboard_streamlit.png"), full_page=True)
            print("Captura Streamlit guardada en images/dashboard_streamlit.png")

        browser.close()


if __name__ == "__main__":
    main()
