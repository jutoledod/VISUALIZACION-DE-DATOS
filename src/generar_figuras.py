"""Genera figuras ejecutivas en images/ a partir del módulo compartido src/g04_licenciamiento.py.

Todas las figuras usan la misma paleta accesible (WCAG AA), títulos activos
(mensaje de negocio), anotaciones directas y pie de fuente distinguiendo datos
simulados y metadatos no verificados.

Uso:  python src/generar_figuras.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-g04")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g04_licenciamiento as g04  # noqa: E402

P = g04.PALETTE


def _pie(fig, texto: str) -> None:
    fig.text(
        0.01,
        0.008,
        texto,
        fontsize=8,
        color=P["neutro"],
        ha="left",
        va="bottom",
    )


def fig01_mapa_ofertas(sc: dict, out_dir: Path) -> Path:
    df = sc["analisis"]
    comunes = df["oferta_id"].isin(sc["ids_comunes"])
    solo_p = df["oferta_id"].isin(sc["ids_principal"] - sc["ids_alternativa"])
    solo_a = df["oferta_id"].isin(sc["ids_alternativa"] - sc["ids_principal"])
    resto_pos = (~(comunes | solo_p | solo_a)) & (df["saldo_base_usd"] > 0)
    resto_neg = (~(comunes | solo_p | solo_a)) & (df["saldo_base_usd"] <= 0)

    n_pos = int(df["saldo_base_usd"].gt(0).sum())
    pct_pos = n_pos / len(df) * 100

    fig, ax = plt.subplots(figsize=(9.2, 5.4), dpi=160)
    ax.scatter(
        df.loc[resto_neg, "costo_usd"],
        df.loc[resto_neg, "ingreso_simulado_usd"],
        s=14,
        alpha=0.28,
        color=P["neutro"],
        edgecolors="none",
        label=f"Saldo base ≤ 0 ({int(resto_neg.sum()):,})".replace(",", "."),
    )
    ax.scatter(
        df.loc[resto_pos, "costo_usd"],
        df.loc[resto_pos, "ingreso_simulado_usd"],
        s=18,
        alpha=0.45,
        color=P["positivo"],
        edgecolors="none",
        label=f"Otras rentables ({int(resto_pos.sum())})",
    )
    ax.scatter(
        df.loc[comunes, "costo_usd"],
        df.loc[comunes, "ingreso_simulado_usd"],
        s=68,
        marker="o",
        color=P["principal"],
        edgecolors="#ffffff",
        linewidths=0.9,
        zorder=5,
        label="En ambas carteras (17)",
    )
    ax.scatter(
        df.loc[solo_p, "costo_usd"],
        df.loc[solo_p, "ingreso_simulado_usd"],
        s=92,
        marker="^",
        color=P["principal"],
        edgecolors=P["tinta"],
        linewidths=0.9,
        zorder=6,
        label="Solo Principal · salen en −30% (3)",
    )
    ax.scatter(
        df.loc[solo_a, "costo_usd"],
        df.loc[solo_a, "ingreso_simulado_usd"],
        s=92,
        marker="s",
        color=P["alternativa"],
        edgecolors=P["tinta"],
        linewidths=0.9,
        zorder=6,
        label="Solo Alternativa · entran en −30% (3)",
    )

    lo = min(df["costo_usd"].min(), df["ingreso_simulado_usd"].min()) * 0.85
    hi = max(df["costo_usd"].max(), df["ingreso_simulado_usd"].max()) * 1.15
    ax.plot([lo, hi], [lo, hi], "--", color=P["tinta"], lw=1.2, alpha=0.75, label="Punto de equilibrio (ingreso = costo)")

    ax.set(
        xscale="log",
        yscale="log",
        xlim=(lo, hi),
        ylim=(lo, hi),
        xlabel="Costo total de licencia simulado (USD, escala log)",
        ylabel="Ingreso atribuible proyectado simulado (USD, escala log)",
    )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: g04.fusd(x, 0) if x >= 1000 else ""))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: g04.fusd(y, 0) if y >= 1000 else ""))
    ax.grid(True, which="major", alpha=0.3)
    ax.legend(loc="lower right", fontsize=8.5, ncol=2, facecolor="#ffffff", framealpha=0.9, frameon=True, edgecolor=P["borde"])

    fig.suptitle(
        f"Solo {n_pos} de 1.450 ofertas ({g04.fnum(pct_pos, 1)}%) generan saldo simulado positivo",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=13.5,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.92,
        "Ambas carteras comparten 17 títulos de alto retorno; la Alternativa (−30%) sustituye 3 películas caras por 3 licencias de menor costo.",
        fontsize=9.3,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: ofertas_licenciamiento_simuladas.csv (n = 1.450, valores SIM/ficticios). Ejes logarítmicos solo para visualización; optimización en USD reales.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    path = out_dir / "fig01_mapa_ofertas.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def fig02_sensibilidad_demanda(sc: dict, out_dir: Path) -> Path:
    curva = sc["curva_sensibilidad"]
    fq = sc["factor_quiebre"]
    q_pct = sc["cambio_quiebre_pct"]

    p_df = curva[curva["Cartera"] == "Principal"]
    a_df = curva[curva["Cartera"] == "Alternativa (−30%)"]
    saldo_q = float(p_df.loc[(p_df["Factor"] - fq).abs().idxmin(), "Saldo_usd"]) / 1e6

    fig, ax = plt.subplots(figsize=(9.0, 5.1), dpi=160)
    ax.axvspan(-35, q_pct, color=P["alternativa"], alpha=0.07, label="Zona favorable a Alternativa (< −17,8%)")
    ax.axvspan(q_pct, 35, color=P["principal"], alpha=0.05, label="Zona favorable a Principal (> −17,8%)")

    ax.plot(
        p_df["Cambio_pct"],
        p_df["Saldo_usd"] / 1e6,
        color=P["principal"],
        lw=2.5,
        marker="o",
        markevery=[1, 7, 13],
        label="Principal (costo US$ 1,92 M)",
    )
    ax.plot(
        a_df["Cambio_pct"],
        a_df["Saldo_usd"] / 1e6,
        color=P["alternativa"],
        lw=2.5,
        ls="--",
        marker="s",
        markevery=[1, 7, 13],
        label="Alternativa −30% (costo US$ 1,14 M)",
    )

    ax.axvline(q_pct, color=P["tinta"], ls=":", lw=1.3)
    ax.scatter([q_pct], [saldo_q], color=P["tinta"], s=55, zorder=6)
    ax.annotate(
        f"Punto de quiebre\n{g04.fnum(q_pct, 1)}% demanda\n({g04.fusd_m(saldo_q * 1e6, 2)})",
        xy=(q_pct, saldo_q),
        xytext=(q_pct + 7, saldo_q - 1.3),
        fontsize=8.8,
        fontweight="bold",
        color=P["tinta"],
        arrowprops={"arrowstyle": "->", "color": P["tinta"], "lw": 1.1},
        bbox={"boxstyle": "round,pad=0.35", "fc": "#ffffff", "ec": P["borde"]},
    )

    # Anotaciones en los 3 escenarios oficiales
    comp = sc["comparacion"].pivot(index="Escenario", columns="Cartera", values="Saldo simulado")
    for x_val, esc in [(-30, "Demanda −30%"), (0, "Demanda base"), (30, "Demanda +30%")]:
        sp = comp.loc[esc, "Principal"] / 1e6
        sa = comp.loc[esc, "Alternativa (−30%)"] / 1e6
        ax.scatter([x_val, x_val], [sp, sa], color=[P["principal"], P["alternativa"]], s=45, zorder=5)

    ax.annotate(
        f"−30%: Alternativa\n+{g04.fusd(sc['ventaja_saldo_baja_alt'], 0)}",
        xy=(-30, comp.loc["Demanda −30%", "Alternativa (−30%)"] / 1e6),
        xytext=(-29, 7.6),
        fontsize=8.5,
        color=P["alternativa"],
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "color": P["alternativa"], "lw": 1.0},
    )
    ax.annotate(
        f"Base: Principal\n{g04.fusd_m(comp.loc['Demanda base', 'Principal'], 2)} vs {g04.fusd_m(comp.loc['Demanda base', 'Alternativa (−30%)'], 2)}",
        xy=(0, comp.loc["Demanda base", "Principal"] / 1e6),
        xytext=(-8, 10.6),
        fontsize=8.5,
        color=P["principal"],
        fontweight="bold",
        arrowprops={"arrowstyle": "->", "color": P["principal"], "lw": 1.0},
    )

    ax.set(
        xlim=(-33, 33),
        xticks=[-30, -17.8, 0, 30],
        xticklabels=["−30%", "−17,8%", "Base (0%)", "+30%"],
        xlabel="Variación proporcional de la demanda respecto de la referencia",
        ylabel="Saldo simulado total (millones de USD)",
    )
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"US$ {g04.fnum(y, 1)} M"))
    ax.grid(axis="y", alpha=0.35)
    ax.legend(loc="lower right", fontsize=8.3, frameon=True, facecolor="#ffffff", edgecolor=P["borde"])

    fig.suptitle(
        "La recomendación cambia si la demanda cae más de 17,8%",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=13.5,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.915,
        "Principal lidera en Base y +30%; Alternativa ahorra US$ 773 mil y domina si la demanda cae más de 17,8%.",
        fontsize=9.2,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: optimización MILP exacta sobre ofertas_licenciamiento_simuladas.csv (costos fijos; ingresos ajustados proporcionalmente a la demanda).")
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    path = out_dir / "fig02_sensibilidad_demanda.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def fig03_reemplazos_3x3(sc: dict, out_dir: Path) -> Path:
    cambios = sc["cambios"].copy()
    cambios["etiqueta"] = cambios["titulo"] + " (" + cambios["oferta_id"] + ")"
    # Orden y=0..2: ENTRAN (abajo); y=3..5: SALEN (arriba)
    cambios["orden_grp"] = cambios["Cambio"].map(lambda c: 1 if "Sale" in c else 0)
    cambios = cambios.sort_values(["orden_grp", "costo_usd"], ascending=[True, True]).reset_index(drop=True)

    y = np.arange(len(cambios))
    h = 0.34

    fig, ax = plt.subplots(figsize=(9.4, 5.1), dpi=160)
    colores_costo = [
        P["principal"] if "Sale" in c else P["alternativa"] for c in cambios["Cambio"]
    ]
    b1 = ax.barh(y + h / 2, cambios["costo_usd"] / 1000, height=h, color=colores_costo, label="Costo de licencia (azul: sale · naranja: entra)")
    b2 = ax.barh(
        y - h / 2,
        cambios["saldo_baja_usd"] / 1000,
        height=h,
        color=P["positivo"],
        alpha=0.82,
        label="Saldo simulado en demanda −30%",
    )

    for bar in b1:
        w = bar.get_width()
        ax.text(w + 6, bar.get_y() + bar.get_height() / 2, f"US$ {g04.fnum(w, 0)}k", va="center", fontsize=8.5, color=P["tinta"], fontweight="bold")
    for bar in b2:
        w = bar.get_width()
        ax.text(w + 6, bar.get_y() + bar.get_height() / 2, f"US$ {g04.fnum(w, 0)}k", va="center", fontsize=8.5, color=P["positivo"])

    ax.axhline(2.5, color=P["tinta"], ls="--", lw=1.0, alpha=0.6)
    ax.text(468, 3.15, "SALEN de Principal\n(costo alto: US$ 214k–400k)", ha="right", va="center", fontsize=8.7, fontweight="bold", color=P["principal"], bbox={"boxstyle": "round,pad=0.3", "fc": "#edf4fa", "ec": "none"})
    ax.text(468, 1.0, "ENTRAN en Alternativa (−30%)\n(costo bajo: US$ 30k–48k)\nAlerta: Little Daughters tiene 0 votos", ha="right", va="center", fontsize=8.6, fontweight="bold", color=P["alternativa"], bbox={"boxstyle": "round,pad=0.3", "fc": "#fdf4ec", "ec": "none"})

    ax.set_yticks(y)
    ax.set_yticklabels(cambios["etiqueta"], fontsize=9.2)
    ax.set_xlim(0, 480)
    ax.set_xlabel("Miles de USD (valores simulados)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"US$ {int(x)}k"))
    ax.grid(axis="x", alpha=0.3)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.01), ncol=2, fontsize=8.6, frameon=False)

    fig.suptitle(
        "Solo 3 reemplazos explican el ahorro de US$ 773.223 en la Alternativa",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=13.5,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.915,
        "Al caer la demanda 30%, las 3 películas más caras pierden margen rápidamente y ceden su cupo a 3 licencias de costo fijo bajo.",
        fontsize=9.2,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: comparación exacta MILP entre Principal y Alternativa (−30%). Alerta de calidad: OFER_01251 (Little Daughters) registra 0 votos fuente.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.87))
    path = out_dir / "fig03_reemplazos_3x3.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def fig04_composicion_comercial(sc: dict, out_dir: Path) -> Path:
    terr = sc["territorios"].sort_values("Principal", ascending=True).reset_index(drop=True)
    res = sc["resumen_core"].set_index("Cartera")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.6), dpi=160, gridspec_kw={"width_ratios": [1.15, 1.0]})

    # Panel izquierdo: territorios
    y = np.arange(len(terr))
    h = 0.36
    ax1.barh(y + h / 2, terr["Principal"], height=h, color=P["principal"], label="Principal")
    ax1.barh(y - h / 2, terr["Alternativa (−30%)"], height=h, color=P["alternativa"], label="Alternativa (−30%)")
    for idx, row in terr.iterrows():
        ax1.text(row["Principal"] + 0.18, idx + h / 2, str(int(row["Principal"])), va="center", fontsize=8.8, color=P["principal"], fontweight="bold")
        ax1.text(row["Alternativa (−30%)"] + 0.18, idx - h / 2, str(int(row["Alternativa (−30%)"])), va="center", fontsize=8.8, color=P["alternativa"], fontweight="bold")
    ax1.set_yticks(y)
    ax1.set_yticklabels(terr["territorio"])
    ax1.set_xlim(0, 12)
    ax1.set_xlabel("Número de licencias (total = 20)")
    ax1.set_title("Cobertura por territorio contractual", loc="left", fontsize=11)
    ax1.grid(axis="x", alpha=0.3)
    ax1.legend(loc="lower right", fontsize=8.5)

    # Panel derecho: atributos comerciales (Riesgo, Exclusividad, Sin votos)
    metricas = ["Riesgo bajo", "Riesgo medio", "Riesgo alto", "Exclusivas", "Sin votos fuente"]
    vals_p = [int(res.loc["Principal", m]) for m in metricas]
    vals_a = [int(res.loc["Alternativa (−30%)", m]) for m in metricas]
    x = np.arange(len(metricas))
    w = 0.36
    ax2.bar(x - w / 2, vals_p, width=w, color=P["principal"], label="Principal")
    ax2.bar(x + w / 2, vals_a, width=w, color=P["alternativa"], label="Alternativa (−30%)")
    for xi, (vp, va) in enumerate(zip(vals_p, vals_a)):
        ax2.text(xi - w / 2, vp + 0.25, str(vp), ha="center", fontsize=8.8, color=P["principal"], fontweight="bold")
        ax2.text(xi + w / 2, va + 0.25, str(va), ha="center", fontsize=8.8, color=P["alternativa"], fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Riesgo\nbajo", "Riesgo\nmedio", "Riesgo\nalto", "Exclusivas", "0 votos\nfuente"], fontsize=8.8)
    ax2.set_ylim(0, 12.2)
    ax2.set_ylabel("Cantidad de licencias")
    ax2.set_title("Perfil de riesgo, exclusividad y calidad fuente", loc="left", fontsize=11)
    ax2.grid(axis="y", alpha=0.3)

    fig.suptitle(
        "Iberoamérica y Latinoamérica concentran 70–80%; ambas suman 5 ofertas de riesgo alto",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=12.4,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.915,
        "Ambas carteras incluyen solo 3 exclusivas (15%) y 5 contratos de riesgo alto (25%); además, la Alternativa incorpora 1 título sin votos.",
        fontsize=9.1,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: cruce 1:1 ofertas_licenciamiento_simuladas.csv × catalogo_audiovisual_2_0.csv. Territorios son etiquetas contractuales simuladas.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.89))
    path = out_dir / "fig04_composicion_comercial.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def fig05_escenarios_politica(sc: dict, out_dir: Path) -> Path:
    pol = sc["resumen_politicas"].copy()
    pol = pol.iloc[::-1].reset_index(drop=True)  # Principal arriba

    y = np.arange(len(pol))
    h = 0.26

    fig, ax = plt.subplots(figsize=(9.6, 5.2), dpi=160)
    ax.barh(y + h, pol["Saldo base"] / 1e6, height=h, color=P["principal"], label="Saldo en demanda base")
    ax.barh(y, pol["Saldo −30%"] / 1e6, height=h, color=P["alternativa"], label="Saldo en demanda −30%")
    ax.barh(y - h, pol["Gasto"] / 1e6, height=h, color=P["neutro"], alpha=0.75, label="Costo total comprometido")

    for idx, row in pol.iterrows():
        ax.text(row["Saldo base"] / 1e6 + 0.12, idx + h, f"{g04.fusd_m(row['Saldo base'], 2)}", va="center", fontsize=8.3, color=P["principal"], fontweight="bold")
        ax.text(row["Saldo −30%"] / 1e6 + 0.12, idx, f"{g04.fusd_m(row['Saldo −30%'], 2)}", va="center", fontsize=8.3, color=P["alternativa"])
        ax.text(row["Gasto"] / 1e6 + 0.12, idx - h, f"{g04.fusd_m(row['Gasto'], 2)} (ROI {g04.fpct(row['ROI base'], 0)})", va="center", fontsize=8.1, color=P["neutro"])

    ax.set_yticks(y)
    ax.set_yticklabels(pol["Cartera"], fontsize=9.2)
    ax.set_xlim(0, 11.2)
    ax.set_xlabel("Millones de USD (valores simulados)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"US$ {g04.fnum(x, 0)} M"))
    ax.grid(axis="x", alpha=0.3)
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.01), ncol=3, fontsize=8.6, frameon=False)

    fig.suptitle(
        "Duplicar exclusividad cuesta solo 2,7% del saldo; eliminar el riesgo alto cuesta US$ 1,86 M",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.915,
        "Comparación de 5 políticas óptimas (20 licencias, tope US$ 8 M). Evitar ofertas con 0 votos en −30% casi no altera el saldo (−US$ 1.654).",
        fontsize=9.0,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: optimizador MILP exacto bajo restricciones comerciales alternativas (todas cumplen 20 ofertas y gasto ≤ US$ 8 M).")
    fig.tight_layout(rect=(0, 0.03, 1, 0.86))
    path = out_dir / "fig05_escenarios_politica.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def fig06_auditoria_fanout(root: Path, out_dir: Path) -> Path:
    src = g04.load_raw_sources(root)
    of = src["ofertas"]
    gen = src["contenido_genero"]
    pais = src["contenido_pais"]

    costo_real = of["costo_licencia_total_SIM_usd"].sum() / 1e6
    j_gen = of.merge(gen, on="contenido_id", how="left")
    j_pais = of.merge(pais, on="contenido_id", how="left")
    costo_gen = j_gen["costo_licencia_total_SIM_usd"].sum() / 1e6
    costo_pais = j_pais["costo_licencia_total_SIM_usd"].sum() / 1e6

    etiquetas = [
        "Tabla base controlada\n(ofertas × catálogo 1:1)",
        "Cruce ingenuo con\ncontenido_pais (1:N)",
        "Cruce ingenuo con\ncontenido_genero (1:N)",
    ]
    filas = [len(of), len(j_pais), len(j_gen)]
    costos = [costo_real, costo_pais, costo_gen]
    colores = [P["positivo"], P["alternativa"], P["riesgo"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.0, 4.3), dpi=160)
    x = np.arange(len(etiquetas))
    ax1.bar(x, filas, width=0.55, color=colores)
    for xi, v in enumerate(filas):
        extra = "" if xi == 0 else f" (+{(v/filas[0]-1)*100:.0f}%)"
        ax1.text(xi, v + 70, f"{g04.fnum(v, 0)}{extra}", ha="center", fontsize=8.8, fontweight="bold", color=colores[xi])
    ax1.set_xticks(x)
    ax1.set_xticklabels(etiquetas, fontsize=8.5)
    ax1.set_ylim(0, 3600)
    ax1.set_ylabel("Número de filas")
    ax1.set_title("Multiplicación de filas (fan-out)", loc="left", fontsize=11)
    ax1.grid(axis="y", alpha=0.3)

    ax2.bar(x, costos, width=0.55, color=colores)
    for xi, v in enumerate(costos):
        extra = "" if xi == 0 else f" (+{(v/costos[0]-1)*100:.0f}%)"
        ax2.text(xi, v + 12, f"US$ {g04.fnum(v, 1)} M{extra}", ha="center", fontsize=8.8, fontweight="bold", color=colores[xi])
    ax2.set_xticks(x)
    ax2.set_xticklabels(etiquetas, fontsize=8.5)
    ax2.set_ylim(0, 560)
    ax2.set_ylabel("Suma aparente de costos (millones USD)")
    ax2.set_title("Distorsión si se suman costos tras un join 1:N", loc="left", fontsize=11)
    ax2.grid(axis="y", alpha=0.3)

    fig.suptitle(
        "Unir tablas puente sin controlar cardinalidad inflaría el costo total hasta en +112%",
        x=0.015,
        y=0.97,
        ha="left",
        fontsize=12.8,
        fontweight="bold",
        color=P["tinta"],
    )
    fig.text(
        0.015,
        0.91,
        "Evidencia de auditoría: por eso la tabla financiera se mantiene estrictamente 1:1 por oferta_id (validate='many_to_one').",
        fontsize=9.1,
        color=P["neutro"],
    )
    _pie(fig, "Fuente: prueba directa sobre ofertas_licenciamiento_simuladas.csv, contenido_pais.csv y contenido_genero.csv.")
    fig.tight_layout(rect=(0, 0.03, 1, 0.88))
    path = out_dir / "fig06_auditoria_fanout.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def main() -> None:
    g04.setup_matplotlib()
    root = g04.find_project_root()
    out_dir = root / "images"
    out_dir.mkdir(parents=True, exist_ok=True)
    sc = g04.compute_all_scenarios(root=root)

    generadas = [
        fig01_mapa_ofertas(sc, out_dir),
        fig02_sensibilidad_demanda(sc, out_dir),
        fig03_reemplazos_3x3(sc, out_dir),
        fig04_composicion_comercial(sc, out_dir),
        fig05_escenarios_politica(sc, out_dir),
        fig06_auditoria_fanout(root, out_dir),
    ]
    for p in generadas:
        print("OK:", p.name)


if __name__ == "__main__":
    main()
