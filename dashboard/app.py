"""StreamView Analytics · EFT Caso 4 (G04) — Dashboard Interactivo para Compras y Dirección Comercial.

Ejecutar desde la raíz de EFT_G04_Licenciamiento:
    streamlit run dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import g04_licenciamiento as g04  # noqa: E402

P = g04.PALETTE

st.set_page_config(
    page_title="G04 · Adquisición y Licenciamiento",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Estilo limpio y sobrio (WCAG AA)
st.markdown(
    f"""
    <style>
    .block-container {{ padding-top: 1.4rem; padding-bottom: 2.2rem; max-width: 1320px; }}
    .eyebrow {{ font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: {P['principal']}; margin-bottom: 0.15rem; }}
    .subhead {{ font-size: 0.96rem; color: {P['neutro']}; margin-top: -0.35rem; margin-bottom: 0.9rem; }}
    .banner-sim {{ background: #eef4f8; border-left: 4px solid {P['principal']}; padding: 0.55rem 0.9rem; border-radius: 6px; font-size: 0.85rem; color: {P['tinta']}; margin-bottom: 1rem; }}
    .kpi-card {{ background: {P['tarjeta']}; border: 1px solid {P['borde']}; border-radius: 10px; padding: 0.85rem 1rem; height: 100%; }}
    .kpi-label {{ font-size: 0.77rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: {P['neutro']}; }}
    .kpi-val {{ font-size: 1.55rem; font-weight: 750; color: {P['tinta']}; line-height: 1.2; margin: 0.25rem 0; font-variant-numeric: tabular-nums; }}
    .kpi-sub {{ font-size: 0.80rem; color: {P['neutro']}; }}
    .rec-box {{ border-radius: 10px; padding: 0.95rem 1.15rem; margin-bottom: 1rem; border: 1px solid {P['borde']}; }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def cargar_datos():
    sources = g04.load_raw_sources(ROOT)
    analisis = g04.build_analysis_table(sources, ROOT)
    sc = g04.compute_all_scenarios(analisis, ROOT)
    aud = g04.audit_data_quality(sources, analisis, ROOT)
    planes = g04.audit_planes_context(sources, ROOT)
    ver_p = g04.verificar_gasto_desde_csv(sc["ids_principal"], ROOT)
    return sources, analisis, sc, aud, planes, ver_p


def layout_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=42, b=24),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        font=dict(family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif", size=12, color=P["tinta"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        hoverlabel=dict(bgcolor="#ffffff", bordercolor=P["borde"], font_color=P["tinta"]),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#edf1f5", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#edf1f5", zeroline=False)
    return fig


sources, analisis, sc, auditoria, planes_ctx, ver_p = cargar_datos()

# ── Barra lateral: Controles de escenario y simulador ────────────────────────
with st.sidebar:
    st.markdown("### Escenario de demanda")
    cambio_demanda_pct = st.slider(
        "Variación proporcional de demanda (%)",
        min_value=-30,
        max_value=30,
        value=0,
        step=5,
        help="Multiplica ingresos y reproducciones proyectadas manteniendo los costos fijos. Punto de quiebre: −17,8%.",
    )
    factor_demanda = 1.0 + cambio_demanda_pct / 100.0
    st.caption(
        f"Factor actual: **{factor_demanda:.2f}×** · Punto de quiebre Principal ↔ Alternativa: **−17,8%**."
    )

    st.divider()
    st.markdown("### Simulador de política (MILP)")
    st.caption("Aplica restricciones comerciales en tiempo real sobre las 1.450 ofertas (pestaña 2).")
    presup_m = st.slider("Tope presupuestario (US$ M)", 1.0, 8.0, 8.0, 0.5)
    max_alto_opt = st.selectbox(
        "Máximo licencias de riesgo Alto",
        options=["Sin tope (20)", "Máximo 3", "Máximo 2", "0 (prohibir riesgo Alto)"],
        index=0,
    )
    max_alto_map = {
        "Sin tope (20)": None,
        "Máximo 3": 3,
        "Máximo 2": 2,
        "0 (prohibir riesgo Alto)": 0,
    }
    min_excl = st.slider("Mínimo de licencias exclusivas", 0, 10, 0, 1)
    excluir_0_votos = st.checkbox(
        "Excluir ofertas con 0 votos fuente (199)",
        value=False,
        help="Evita títulos sin votos registrados en el catálogo original (ej. OFER_01251).",
    )

    st.divider()
    st.markdown("### Filtros del universo (pestaña 4)")
    territorios_all = sorted(analisis["territorio"].unique().tolist())
    sel_terr = st.multiselect("Territorio contractual", territorios_all, default=territorios_all)
    tipos_all = sorted(analisis["tipo_es"].unique().tolist())
    sel_tipo = st.multiselect("Tipo de contenido", tipos_all, default=tipos_all)
    riesgos_all = ["Bajo", "Medio", "Alto"]
    sel_riesgo = st.multiselect("Riesgo de renovación", riesgos_all, default=riesgos_all)
    solo_excl = st.checkbox("Solo ofertas exclusivas", value=False)
    solo_rent = st.checkbox("Solo saldo positivo en demanda actual", value=False)

# ── Encabezado ───────────────────────────────────────────────────────────────
st.markdown('<div class="eyebrow">EFT ADY1104 · CASO 4 (G04) · COMPRAS Y DIRECCIÓN COMERCIAL</div>', unsafe_allow_html=True)
st.title("Adquisición y Licenciamiento: Selección de 20 Ofertas bajo US$ 8 M")
st.markdown(
    '<div class="subhead">Integración de 1.450 ofertas simuladas con el Catálogo Audiovisual 2.0 (32.471 registros) · Optimización exacta MILP y sensibilidad ±30%.</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="banner-sim"><strong>Trazabilidad de datos:</strong> Costos, ingresos atribuibles y reproducciones corresponden a <strong>escenarios simulados (SIM)</strong>; los metadatos del catálogo provienen de un archivo fuente no verificado y no acreditan disponibilidad en plataformas reales.</div>',
    unsafe_allow_html=True,
)

# ── KPIs dinámicos según demanda actual ──────────────────────────────────────
p_sel = sc["carteras_core"]["Principal"]
a_sel = sc["carteras_core"]["Alternativa (−30%)"]
kpi_p = g04.summarize_portfolio(p_sel, "Principal", factor_demanda)
kpi_a = g04.summarize_portfolio(a_sel, "Alternativa (−30%)", factor_demanda)

conviene_alt = factor_demanda < sc["factor_quiebre"]
activa = kpi_a if conviene_alt else kpi_p
otra = kpi_p if conviene_alt else kpi_a
ventaja_activa = activa["Saldo en demanda actual"] - otra["Saldo en demanda actual"]
color_activa = P["alternativa"] if conviene_alt else P["principal"]

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.markdown(
        f'<div class="kpi-card" style="border-top:4px solid {color_activa};">'
        f'<div class="kpi-label">Recomendación ({cambio_demanda_pct:+d}%)</div>'
        f'<div class="kpi-val" style="color:{color_activa};">{activa["Cartera"]}</div>'
        f'<div class="kpi-sub">+{g04.fusd(ventaja_activa, 0)} de saldo vs. {otra["Cartera"]}</div></div>',
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Gasto comprometido</div>'
        f'<div class="kpi-val">{g04.fusd(activa["Gasto"], 0)}</div>'
        f'<div class="kpi-sub">{g04.fpct(activa["Uso presupuesto (%)"])} del tope · sobran {g04.fusd_m(activa["Presupuesto disponible"], 2)}</div></div>',
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Saldo simulado ({cambio_demanda_pct:+d}%)</div>'
        f'<div class="kpi-val">{g04.fusd(activa["Saldo en demanda actual"], 0)}</div>'
        f'<div class="kpi-sub">ROI conjunto: {g04.fpct(activa["ROI en demanda actual"])} · {g04.fusd(activa["Costo por reproducción base"], 2)}/repro base</div></div>',
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Ahorro de caja Alternativa</div>'
        f'<div class="kpi-val">{g04.fusd(sc["ahorro_gasto_alt"], 0)}</div>'
        f'<div class="kpi-sub">17 ofertas comunes · solo cambian 3 licencias</div></div>',
        unsafe_allow_html=True,
    )
with c5:
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-label">Perfil comercial activo</div>'
        f'<div class="kpi-val">{activa["Exclusivas"]} excl. · {activa["Riesgo alto"]} alto</div>'
        f'<div class="kpi-sub">{activa["Películas"]} películas · {activa["Series"]} series · {activa["Sin votos fuente"]} sin votos</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# ── Pestañas ejecutivas ──────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1 · Decisión y sensibilidad (±30%)",
        "2 · Simulador de política comercial",
        "3 · Detalle de carteras (20 ofertas)",
        "4 · Explorar 1.450 ofertas y auditoría",
    ]
)

# ═════════════════════════════════════════════════════════════════════════════
# TAB 1: DECISIÓN Y SENSIBILIDAD
# ═════════════════════════════════════════════════════════════════════════════
with tab1:
    if conviene_alt:
        st.markdown(
            f'<div class="rec-box" style="background:#fdf4ec; border-left:5px solid {P["alternativa"]};">'
            f'<strong>Decisión con demanda {cambio_demanda_pct:+d}%:</strong> Activar la <strong>Cartera Alternativa (−30%)</strong>. '
            f'Al caer la demanda más de 17,8%, reemplazar 3 películas de costo alto por 3 licencias económicas ahorra <strong>{g04.fusd(sc["ahorro_gasto_alt"], 0)}</strong> de caja '
            f'y entrega <strong>{g04.fusd(ventaja_activa, 0)} más de saldo simulado</strong> que mantener la Principal. '
            f'<em>Atención:</em> revisar la alerta de 0 votos en <code>OFER_01251</code> (Little Daughters).</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="rec-box" style="background:#edf4fa; border-left:5px solid {P["principal"]};">'
            f'<strong>Decisión con demanda {cambio_demanda_pct:+d}%:</strong> Contratar la <strong>Cartera Principal</strong> '
            f'(gasto <strong>{g04.fusd(kpi_p["Gasto"], 0)}</strong>; saldo simulado <strong>{g04.fusd(kpi_p["Saldo en demanda actual"], 0)}</strong>). '
            f'Supera a la Alternativa por <strong>{g04.fusd(ventaja_activa, 0)}</strong> en este escenario; solo conviene cambiar a la Alternativa si la demanda cae más de <strong>17,8%</strong> '
            f'(o si Compras prioriza ahorrar <strong>{g04.fusd(sc["ahorro_gasto_alt"], 0)}</strong> de caja sacrificando 1,8% del saldo base).</div>',
            unsafe_allow_html=True,
        )

    col_left, col_right = st.columns([1.35, 1.0])

    with col_left:
        curva = sc["curva_sensibilidad"]
        p_cur = curva[curva["Cartera"] == "Principal"]
        a_cur = curva[curva["Cartera"] == "Alternativa (−30%)"]

        fig_sens = go.Figure()
        fig_sens.add_vrect(x0=-35, x1=sc["cambio_quiebre_pct"], fillcolor=P["alternativa"], opacity=0.07, line_width=0)
        fig_sens.add_vrect(x0=sc["cambio_quiebre_pct"], x1=35, fillcolor=P["principal"], opacity=0.05, line_width=0)

        fig_sens.add_trace(
            go.Scatter(
                x=p_cur["Cambio_pct"],
                y=p_cur["Saldo_usd"] / 1e6,
                mode="lines+markers",
                name="Principal (US$ 1,92 M)",
                line=dict(color=P["principal"], width=3),
                marker=dict(size=6, symbol="circle"),
                hovertemplate="Demanda %{x:+.1f}%<br>Principal: US$ %{y:.2f} M<extra></extra>",
            )
        )
        fig_sens.add_trace(
            go.Scatter(
                x=a_cur["Cambio_pct"],
                y=a_cur["Saldo_usd"] / 1e6,
                mode="lines+markers",
                name="Alternativa −30% (US$ 1,14 M)",
                line=dict(color=P["alternativa"], width=3, dash="dash"),
                marker=dict(size=6, symbol="square"),
                hovertemplate="Demanda %{x:+.1f}%<br>Alternativa: US$ %{y:.2f} M<extra></extra>",
            )
        )
        fig_sens.add_vline(
            x=sc["cambio_quiebre_pct"],
            line_dash="dot",
            line_color=P["tinta"],
            annotation_text="Quiebre −17,8%",
            annotation_position="top right",
        )
        fig_sens.add_vline(
            x=cambio_demanda_pct,
            line_color=color_activa,
            line_width=2,
            annotation_text=f"Actual ({cambio_demanda_pct:+d}%)",
            annotation_position="bottom right",
        )
        fig_sens.update_layout(
            title="La recomendación cambia si la demanda cae más de 17,8%",
            xaxis_title="Variación de demanda (%)",
            yaxis_title="Saldo simulado (millones USD)",
            xaxis=dict(range=[-33, 33], tickvals=[-30, -17.8, 0, 30], ticktext=["−30%", "−17,8%", "Base", "+30%"]),
        )
        st.plotly_chart(layout_plotly(fig_sens, 390), width="stretch")

    with col_right:
        camb = sc["cambios"].copy()
        camb["label"] = camb["titulo"] + " (" + camb["oferta_id"] + ")"
        camb = camb.sort_values(["Cambio", "costo_usd"], ascending=[False, True])
        fig_rep = go.Figure()
        fig_rep.add_trace(
            go.Bar(
                y=camb["label"],
                x=camb["costo_usd"] / 1000,
                orientation="h",
                name="Costo licencia (miles USD)",
                marker_color=[P["principal"] if "Sale" in c else P["alternativa"] for c in camb["Cambio"]],
                hovertemplate="%{y}<br>Costo: US$ %{x:,.0f}k<extra></extra>",
            )
        )
        fig_rep.add_trace(
            go.Bar(
                y=camb["label"],
                x=camb["saldo_baja_usd"] / 1000,
                orientation="h",
                name="Saldo en −30% (miles USD)",
                marker_color=P["positivo"],
                opacity=0.82,
                hovertemplate="%{y}<br>Saldo −30%: US$ %{x:,.0f}k<extra></extra>",
            )
        )
        fig_rep.update_layout(
            barmode="group",
            title="Los 3 reemplazos que ahorran US$ 773 mil",
            xaxis_title="Miles de USD (SIM)",
            yaxis_title="",
        )
        st.plotly_chart(layout_plotly(fig_rep, 390), width="stretch")

    st.subheader("Comparación en los tres escenarios oficiales de demanda")
    comp_tbl = sc["comparacion"].copy()
    comp_tbl["Costo"] = comp_tbl["Costo"].map(lambda x: g04.fusd(x, 0))
    comp_tbl["Ingreso ajustado"] = comp_tbl["Ingreso ajustado"].map(lambda x: g04.fusd(x, 1))
    comp_tbl["Saldo simulado"] = comp_tbl["Saldo simulado"].map(lambda x: g04.fusd(x, 1))
    comp_tbl["ROI simulado"] = comp_tbl["ROI simulado"].map(lambda x: g04.fpct(x, 1))
    comp_tbl["Reproducciones simuladas"] = comp_tbl["Reproducciones simuladas"].map(lambda x: g04.fnum(x, 0))
    st.dataframe(
        comp_tbl[["Escenario", "Cartera", "Costo", "Ingreso ajustado", "Saldo simulado", "ROI simulado", "Reproducciones simuladas"]],
        width="stretch",
        hide_index=True,
    )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 2: SIMULADOR DE POLÍTICA COMERCIAL (MILP EN VIVO)
# ═════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("¿Qué pasa si Compras agrega reglas de negocio?")
    st.caption(
        "El optimizador binario (MILP) recalcula en vivo la mejor cartera de 20 licencias respetando los parámetros de la barra lateral."
    )

    spec_custom = g04.PolicySpec(
        nombre="Tu cartera simulada",
        factor_demanda=factor_demanda,
        presupuesto_usd=presup_m * 1_000_000,
        max_riesgo_alto=max_alto_map[max_alto_opt],
        min_exclusivas=min_excl,
        excluir_sin_votos=excluir_0_votos,
    )

    sim_sel = None
    try:
        sim_sel = g04.solve_portfolio(analisis, spec_custom)
        kpi_sim = g04.summarize_portfolio(sim_sel, "Tu cartera simulada", factor_demanda, presup_m * 1_000_000)

        diff_saldo_p = kpi_sim["Saldo en demanda actual"] - kpi_p["Saldo en demanda actual"]
        diff_gasto_p = kpi_sim["Gasto"] - kpi_p["Gasto"]
        comunes_p = len(set(sim_sel["oferta_id"]) & sc["ids_principal"])

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Gasto simulado", g04.fusd(kpi_sim["Gasto"], 0), f"{g04.fusd(diff_gasto_p, 0)} vs Principal", delta_color="inverse")
        m2.metric(f"Saldo ({cambio_demanda_pct:+d}%)", g04.fusd(kpi_sim["Saldo en demanda actual"], 0), f"{g04.fusd(diff_saldo_p, 0)} vs Principal")
        m3.metric("ROI en demanda actual", g04.fpct(kpi_sim["ROI en demanda actual"]), f"Exclusivas: {kpi_sim['Exclusivas']} · Alto: {kpi_sim['Riesgo alto']}")
        m4.metric("Coincidencia con Principal", f"{comunes_p} / 20", f"Cambian {20 - comunes_p} licencias")

        pol_df = pd.concat(
            [
                sc["resumen_politicas"],
                pd.DataFrame([kpi_sim]),
            ],
            ignore_index=True,
        )
    except ValueError as err:
        st.error(f"Combinación de restricciones sin solución factible: {err}")
        pol_df = sc["resumen_politicas"].copy()

    fig_pol = go.Figure()
    fig_pol.add_trace(
        go.Bar(
            y=pol_df["Cartera"],
            x=pol_df["Saldo base"] / 1e6,
            orientation="h",
            name="Saldo demanda base (US$ M)",
            marker_color=P["principal"],
        )
    )
    fig_pol.add_trace(
        go.Bar(
            y=pol_df["Cartera"],
            x=pol_df["Saldo −30%"] / 1e6,
            orientation="h",
            name="Saldo demanda −30% (US$ M)",
            marker_color=P["alternativa"],
        )
    )
    fig_pol.add_trace(
        go.Bar(
            y=pol_df["Cartera"],
            x=pol_df["Gasto"] / 1e6,
            orientation="h",
            name="Costo total (US$ M)",
            marker_color=P["neutro"],
            opacity=0.75,
        )
    )
    fig_pol.update_layout(
        barmode="group",
        title="Trade-off de políticas comerciales: duplicar exclusividad cuesta 2,7% de saldo; eliminar riesgo alto cuesta US$ 1,86 M",
        xaxis_title="Millones de USD (SIM)",
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(layout_plotly(fig_pol, 420), width="stretch")

    tbl_pol = pol_df[["Cartera", "Gasto", "Saldo base", "Saldo −30%", "ROI base", "Exclusivas", "Riesgo alto", "Sin votos fuente"]].copy()
    tbl_pol["Gasto"] = tbl_pol["Gasto"].map(lambda x: g04.fusd(x, 0))
    tbl_pol["Saldo base"] = tbl_pol["Saldo base"].map(lambda x: g04.fusd(x, 0))
    tbl_pol["Saldo −30%"] = tbl_pol["Saldo −30%"].map(lambda x: g04.fusd(x, 1))
    tbl_pol["ROI base"] = tbl_pol["ROI base"].map(lambda x: g04.fpct(x, 1))
    st.dataframe(tbl_pol, width="stretch", hide_index=True)

    if sim_sel is not None:
        st.download_button(
            "Descargar cartera simulada actual (CSV)",
            data=sim_sel.to_csv(index=False).encode("utf-8-sig"),
            file_name="cartera_simulada_g04.csv",
            mime="text/csv",
        )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 3: DETALLE DE CARTERAS (20 OFERTAS)
# ═════════════════════════════════════════════════════════════════════════════
with tab3:
    opciones_cartera = {
        "Principal (demanda base / +30%)": sc["carteras_core"]["Principal"],
        "Alternativa (demanda −30%)": sc["carteras_core"]["Alternativa (−30%)"],
        "Mín. 6 exclusivas (base)": sc["carteras_extra"]["Mín. 6 exclusivas (base)"],
        "Sin riesgo alto (base)": sc["carteras_extra"]["Sin riesgo alto (base)"],
    }
    if sim_sel is not None:
        opciones_cartera["Tu cartera simulada (barra lateral)"] = sim_sel

    nombre_sel = st.selectbox("Selecciona una cartera para inspeccionar sus 20 licencias", list(opciones_cartera.keys()))
    df_c = opciones_cartera[nombre_sel].copy()
    df_c["saldo_actual"] = df_c["ingreso_simulado_usd"] * factor_demanda - df_c["costo_usd"]
    df_c["roi_actual"] = df_c["saldo_actual"] / df_c["costo_usd"]

    c_l, c_r = st.columns(2)
    with c_l:
        t_cnt = df_c["territorio"].value_counts().reset_index()
        t_cnt.columns = ["Territorio", "Licencias"]
        fig_t = go.Figure(
            go.Bar(
                y=t_cnt["Territorio"],
                x=t_cnt["Licencias"],
                orientation="h",
                marker_color=P["principal"],
                text=t_cnt["Licencias"],
                textposition="outside",
            )
        )
        fig_t.update_layout(title="Distribución por territorio contractual", xaxis_title="Licencias", yaxis=dict(autorange="reversed"))
        st.plotly_chart(layout_plotly(fig_t, 310), width="stretch")

    with c_r:
        r_order = ["Bajo", "Medio", "Alto"]
        r_cnt = df_c["riesgo_renovacion"].value_counts().reindex(r_order, fill_value=0)
        fig_r = go.Figure(
            go.Bar(
                x=r_order,
                y=r_cnt.values,
                marker_color=[P["positivo"], P["neutro"], P["riesgo"]],
                text=r_cnt.values,
                textposition="outside",
            )
        )
        fig_r.update_layout(title="Perfil de riesgo de renovación (20 ofertas)", yaxis_title="Licencias")
        st.plotly_chart(layout_plotly(fig_r, 310), width="stretch")

    cols_show = [
        "oferta_id", "titulo", "tipo_es", "anio_estreno", "territorio",
        "plazo_meses", "exclusiva_txt", "riesgo_renovacion", "votos_numero_fuente",
        "costo_usd", "ingreso_simulado_usd", "saldo_actual", "roi_actual",
    ]
    view_c = df_c[cols_show].copy()
    view_c.columns = [
        "Oferta", "Título", "Tipo", "Año", "Territorio", "Meses", "Exclusiva",
        "Riesgo", "Votos fuente", "Costo", "Ingreso base", f"Saldo ({cambio_demanda_pct:+d}%)", f"ROI ({cambio_demanda_pct:+d}%)",
    ]
    view_c["Costo"] = view_c["Costo"].map(lambda x: g04.fusd(x, 0))
    view_c["Ingreso base"] = view_c["Ingreso base"].map(lambda x: g04.fusd(x, 0))
    view_c[f"Saldo ({cambio_demanda_pct:+d}%)"] = view_c[f"Saldo ({cambio_demanda_pct:+d}%)"].map(lambda x: g04.fusd(x, 0))
    view_c[f"ROI ({cambio_demanda_pct:+d}%)"] = view_c[f"ROI ({cambio_demanda_pct:+d}%)"].map(lambda x: g04.fpct(x, 1))
    st.dataframe(view_c, width="stretch", hide_index=True)

    st.download_button(
        f"Descargar listado CSV ({nombre_sel})",
        data=df_c.to_csv(index=False).encode("utf-8-sig"),
        file_name="cartera_detalle_g04.csv",
        mime="text/csv",
    )

# ═════════════════════════════════════════════════════════════════════════════
# TAB 4: EXPLORAR 1.450 OFERTAS Y AUDITORÍA DE CALIDAD
# ═════════════════════════════════════════════════════════════════════════════
with tab4:
    df_f = analisis.copy()
    df_f["saldo_actual"] = df_f["ingreso_simulado_usd"] * factor_demanda - df_f["costo_usd"]
    df_f["ingreso_actual"] = df_f["ingreso_simulado_usd"] * factor_demanda

    mask = (
        df_f["territorio"].isin(sel_terr)
        & df_f["tipo_es"].isin(sel_tipo)
        & df_f["riesgo_renovacion"].isin(sel_riesgo)
    )
    if solo_excl:
        mask &= df_f["exclusiva"].eq(1)
    if solo_rent:
        mask &= df_f["saldo_actual"].gt(0)

    sub = df_f.loc[mask].copy()
    sub["grupo"] = np.where(
        sub["oferta_id"].isin(sc["ids_comunes"]),
        "En ambas carteras (17)",
        np.where(
            sub["oferta_id"].isin(sc["ids_principal"] - sc["ids_alternativa"]),
            "Solo Principal (3)",
            np.where(
                sub["oferta_id"].isin(sc["ids_alternativa"] - sc["ids_principal"]),
                "Solo Alternativa −30% (3)",
                np.where(sub["saldo_actual"] > 0, "Otras rentables", "Saldo ≤ 0"),
            ),
        ),
    )

    st.caption(
        f"Mostrando **{g04.fnum(len(sub))}** de {g04.fnum(len(analisis))} ofertas filtradas "
        f"(**{g04.fnum(int(sub['saldo_actual'].gt(0).sum()))}** con saldo positivo en demanda {cambio_demanda_pct:+d}%)."
    )

    fig_map = go.Figure()
    specs_plot = [
        ("Saldo ≤ 0", P["neutro"], "circle", 5, 0.30),
        ("Otras rentables", P["positivo"], "circle", 6, 0.50),
        ("En ambas carteras (17)", P["principal"], "circle", 10, 0.95),
        ("Solo Principal (3)", P["principal"], "triangle-up", 12, 1.0),
        ("Solo Alternativa −30% (3)", P["alternativa"], "square", 11, 1.0),
    ]
    for grp, col, sym, sz, op in specs_plot:
        g_df = sub[sub["grupo"] == grp]
        if len(g_df) == 0:
            continue
        fig_map.add_trace(
            go.Scatter(
                x=g_df["costo_usd"],
                y=g_df["ingreso_actual"],
                mode="markers",
                name=f"{grp} ({len(g_df)})",
                marker=dict(color=col, symbol=sym, size=sz, opacity=op, line=dict(width=0.6, color="#ffffff")),
                customdata=np.stack(
                    [
                        g_df["oferta_id"],
                        g_df["titulo"],
                        g_df["territorio"],
                        g_df["riesgo_renovacion"],
                        g_df["exclusiva_txt"],
                        g_df["saldo_actual"],
                        g_df["votos_numero_fuente"],
                    ],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{customdata[1]}</b> (%{customdata[0]})<br>"
                    "Territorio: %{customdata[2]} · Riesgo: %{customdata[3]} · Exclusiva: %{customdata[4]}<br>"
                    "Costo: US$ %{x:,.0f} · Ingreso: US$ %{y:,.0f}<br>"
                    "Saldo actual: US$ %{customdata[5]:,.0f} · Votos fuente: %{customdata[6]:,.0f}<extra></extra>"
                ),
            )
        )

    lo = max(1_000, float(analisis["costo_usd"].min()) * 0.8)
    hi = float(max(analisis["costo_usd"].max(), analisis["ingreso_simulado_usd"].max() * 1.3)) * 1.1
    fig_map.add_trace(
        go.Scatter(
            x=[lo, hi],
            y=[lo, hi],
            mode="lines",
            name="Equilibrio (ingreso = costo)",
            line=dict(color=P["tinta"], dash="dash", width=1.2),
            hoverinfo="skip",
        )
    )
    fig_map.update_layout(
        title=f"Mapa costo vs. ingreso proyectado (demanda {cambio_demanda_pct:+d}%, escala logarítmica)",
        xaxis_title="Costo total de licencia (USD, log)",
        yaxis_title="Ingreso proyectado ajustado (USD, log)",
        xaxis_type="log",
        yaxis_type="log",
    )
    st.plotly_chart(layout_plotly(fig_map, 450), width="stretch")

    st.subheader("Auditoría de calidad, control de fan-out y contexto de planes")
    st.dataframe(auditoria, width="stretch", hide_index=True)

    c_p1, c_p2 = st.columns([1.2, 1.0])
    with c_p1:
        st.markdown("**Contexto de mercado: `planes_suscripcion_escenario.csv` (no sumable a ofertas)**")
        pl_v = planes_ctx.copy()
        pl_v["suscriptores_sim"] = pl_v["suscriptores_sim"].map(g04.fnum)
        pl_v["ingreso_mensual_sim_usd"] = pl_v["ingreso_mensual_sim_usd"].map(lambda x: g04.fusd(x, 0))
        pl_v["repro_mensuales_sim"] = pl_v["repro_mensuales_sim"].map(g04.fnum)
        pl_v["arpu_ponderado_usd"] = pl_v["arpu_ponderado_usd"].map(lambda x: g04.fusd(x, 2))
        pl_v.columns = ["Mercado", "Planes", "Suscriptores (SIM)", "Ingreso mensual (SIM)", "Repro./mes (SIM)", "ARPU (SIM)"]
        st.dataframe(pl_v, width="stretch", hide_index=True)

    with c_p2:
        st.markdown("**Verificación directa desde CSV crudo (defensa individual)**")
        st.info(
            f"Leyendo únicamente `ofertas_licenciamiento_simuladas.csv` sin unir el catálogo:\n\n"
            f"- **20 ofertas de la Cartera Principal** suman **{g04.fusd(ver_p['gasto_usd'], 0)}**.\n"
            f"- Quedan **{g04.fusd(ver_p['disponible_usd'], 0)}** bajo el tope de US$ 8 millones.\n"
            f"- Coincidencia exacta con el módulo `src/g04_licenciamiento.py`."
        )

st.caption("Equipo: " + " · ".join(g04.INTEGRANTES))
