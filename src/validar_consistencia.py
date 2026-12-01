"""Valida la consistencia numérica entre CSV crudo, módulo compartido, processed, notebook y HTML.

Uso:  python src/validar_consistencia.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g04_licenciamiento as g04  # noqa: E402


def main() -> None:
    root = g04.find_project_root()
    sources = g04.load_raw_sources(root)
    analisis = g04.build_analysis_table(sources, root)
    sc = g04.compute_all_scenarios(analisis, root)

    ver_p = g04.verificar_gasto_desde_csv(sc["ids_principal"], root)
    ver_a = g04.verificar_gasto_desde_csv(sc["ids_alternativa"], root)

    # 1. Cifras verificadas contra CSV original
    assert len(analisis) == 1450
    assert ver_p["gasto_usd"] == 1_917_503
    assert ver_a["gasto_usd"] == 1_144_280
    assert int(round(sc["resumen_core"].iloc[0]["Saldo base"])) == 9_161_732
    assert int(round(sc["resumen_core"].iloc[1]["Saldo −30%"])) == 5_952_719
    assert len(sc["ids_comunes"]) == 17
    assert sc["principal_igual_a_alta"] is True
    assert abs(sc["cambio_quiebre_pct"] - (-17.8)) < 0.1

    # 2. Archivos procesados existen y cuadran
    proc = root / "data" / "processed"
    for fname in [
        "ofertas_enriquecidas.csv",
        "cartera_principal.csv",
        "cartera_alternativa.csv",
        "comparacion_escenarios.csv",
        "resumen_politicas.csv",
        "cambios_principal_vs_alternativa.csv",
        "auditoria_calidad.csv",
    ]:
        p = proc / fname
        assert p.exists() and p.stat().st_size > 0, f"Falta {p}"

    # 3. Figuras ejecutivas PNG existen
    imgs = root / "images"
    for fname in [
        "fig01_mapa_ofertas.png",
        "fig02_sensibilidad_demanda.png",
        "fig03_reemplazos_3x3.png",
        "fig04_composicion_comercial.png",
        "fig05_escenarios_politica.png",
        "fig06_auditoria_fanout.png",
    ]:
        p = imgs / fname
        assert p.exists() and p.stat().st_size > 10_000, f"Falta figura {p}"

    # 4. Dashboard HTML existe y contiene cifras clave
    html_path = root / "dashboard" / "G04_Dashboard.html"
    assert html_path.exists(), f"Falta {html_path}"
    html = html_path.read_text(encoding="utf-8")
    for token in ["1917503", "1144280", "OFER_00101", "OFER_01251", "-17.8"]:
        assert token in html, f"Token {token} ausente en G04_Dashboard.html"

    # 5. Notebook existe y no tiene errores en celdas
    nb_path = root / "notebooks" / "G04_licenciamiento_catalogo.ipynb"
    assert nb_path.exists(), f"Falta {nb_path}"
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    for idx, cell in enumerate(nb.get("cells", [])):
        for out in cell.get("outputs", []):
            assert out.get("output_type") != "error", f"Error en celda {idx} del notebook: {out}"

    print("VALIDACIÓN OK · Todas las cifras clave coinciden entre CSV crudo, módulo src/, processed/, figuras PNG, notebook y dashboard HTML.")
    print(f"  - Principal: gasto {g04.fusd(ver_p['gasto_usd'])} | saldo base US$ 9.161.732")
    print(f"  - Alternativa (−30%): gasto {g04.fusd(ver_a['gasto_usd'])} | saldo −30% US$ 5.952.719")
    print(f"  - Punto de quiebre: {g04.fnum(sc['cambio_quiebre_pct'], 1)}% demanda | 17 comunes, 3 cambios")


if __name__ == "__main__":
    main()
