"""EFT ADY1104 · Caso 4: Adquisición y Licenciamiento (G04) — Fuente única de verdad.

Centraliza la carga de datos de BASE_COMUN y G04_LICENCIAMIENTO_CATALOGO, las
validaciones de integridad y auditoría de fan-out, la optimización binaria exacta
(scipy.optimize.milp), el análisis de sensibilidad de demanda (±30%), el simulador
de restricciones comerciales y el formateo/paleta accesible (WCAG AA).

Notebook, dashboard Streamlit, dashboard HTML autocontenido y scripts de figuras
importan este módulo para garantizar consistencia numérica al 100%.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

# ── Constantes del caso G04 ──────────────────────────────────────────────────
CANTIDAD_LICENCIAS = 20
PRESUPUESTO_USD = 8_000_000
ESCENARIOS_DEMANDA = {
    "Demanda −30%": 0.7,
    "Demanda base": 1.0,
    "Demanda +30%": 1.3,
}
INTEGRANTES = ["Álvaro Uribe", "Nicolás Hölck", "Juan Toledo", "Benjamin Martinez"]

# Paleta accesible (alto contraste WCAG AA, distinguible para daltonismo)
PALETTE = {
    "principal": "#175581",     # azul petróleo profundo (Cartera Principal)
    "alternativa": "#af4900",   # terracota oscuro (Cartera Alternativa −30%)
    "politica": "#6a3d9a",      # violeta sobrio (Escenarios de política comercial)
    "positivo": "#007563",      # verde azulado (saldo positivo / ventaja)
    "riesgo": "#b8292f",        # rojo ladrillo (riesgo alto / alerta)
    "neutro": "#697788",        # gris pizarra (ofertas no elegidas)
    "gris_suave": "#cbd2d9",    # gris claro (grillas / referencia)
    "tinta": "#182839",         # texto principal y líneas de equilibrio
    "superficie": "#f8f9fa",    # fondo general
    "tarjeta": "#ffffff",       # fondo de tarjetas
    "borde": "#dfe4ea",         # bordes sutiles
}

NOMBRES_OFERTAS = {
    "territorio_CONTRATO_SIM": "territorio",
    "plazo_meses_SIM": "plazo_meses",
    "exclusividad_SIM": "exclusiva",
    "costo_licencia_total_SIM_usd": "costo_usd",
    "ingreso_atribuido_proyectado_SIM_usd": "ingreso_simulado_usd",
    "reproducciones_proyectadas_SIM": "reproducciones_simuladas",
    "riesgo_renovacion_SIM": "riesgo_renovacion",
}

TIPO_ES = {"Movie": "Película", "TV Show": "Serie"}


# ── Localización de rutas ────────────────────────────────────────────────────
def find_project_root(start: Path | None = None) -> Path:
    """Encuentra la raíz del proyecto EFT (soporta data/BASE_COMUN o BASE_COMUN/)."""
    here = (start or Path(__file__).resolve()).resolve()
    candidates = [here, *here.parents]
    for path in candidates:
        if (path / "data" / "BASE_COMUN").is_dir() and (
            path / "data" / "G04_LICENCIAMIENTO_CATALOGO"
        ).is_dir():
            return path
        if (path / "BASE_COMUN").is_dir() and (
            path / "G04_LICENCIAMIENTO_CATALOGO"
        ).is_dir():
            return path
    raise FileNotFoundError(
        "No se encontraron las carpetas BASE_COMUN y G04_LICENCIAMIENTO_CATALOGO."
    )


def get_data_dirs(root: Path | None = None) -> tuple[Path, Path, Path]:
    """Devuelve (carpeta_base_comun, carpeta_caso_g04, carpeta_processed)."""
    r = root or find_project_root()
    if (r / "data" / "BASE_COMUN").is_dir():
        base_dir = r / "data" / "BASE_COMUN"
        case_dir = r / "data" / "G04_LICENCIAMIENTO_CATALOGO"
        proc_dir = r / "data" / "processed"
    else:
        base_dir = r / "BASE_COMUN"
        case_dir = r / "G04_LICENCIAMIENTO_CATALOGO"
        proc_dir = r / "data" / "processed"
    return base_dir, case_dir, proc_dir


# ── Formateo numérico español (Chile) ────────────────────────────────────────
def fnum(valor: float, decimales: int = 0) -> str:
    """Formatea un número con separador de miles '.' y decimal ','."""
    return f"{valor:,.{decimales}f}".translate(str.maketrans(",.", ".,"))


def fusd(valor: float, decimales: int = 0) -> str:
    """Formatea un monto en dólares estadounidenses."""
    signo = "−" if valor < 0 else ""
    return f"{signo}US$ {fnum(abs(valor), decimales)}"


def fusd_m(valor: float, decimales: int = 2) -> str:
    """Formatea un monto en millones de dólares (US$ X,XX M)."""
    signo = "−" if valor < 0 else ""
    return f"{signo}US$ {fnum(abs(valor) / 1_000_000, decimales)} M"


def fpct(valor: float, decimales: int = 1) -> str:
    """Formatea una proporción (0.273 -> '27,3%') o porcentaje ya escalado."""
    return f"{fnum(valor * 100, decimales)}%"


# ── Carga de fuentes y construcción de tabla base ────────────────────────────
def load_raw_sources(root: Path | None = None) -> dict[str, pd.DataFrame]:
    """Carga los archivos CSV de BASE_COMUN y G04_LICENCIAMIENTO_CATALOGO."""
    base_dir, case_dir, _ = get_data_dirs(root)
    return {
        "catalogo": pd.read_csv(
            base_dir / "catalogo_audiovisual_2_0.csv",
            encoding="utf-8-sig",
            low_memory=False,
        ),
        "ofertas": pd.read_csv(
            case_dir / "ofertas_licenciamiento_simuladas.csv",
            encoding="utf-8-sig",
        ),
        "planes": pd.read_csv(
            case_dir / "planes_suscripcion_escenario.csv",
            encoding="utf-8-sig",
        ),
        "contenido_genero": pd.read_csv(
            base_dir / "contenido_genero.csv", encoding="utf-8-sig"
        ),
        "contenido_pais": pd.read_csv(
            base_dir / "contenido_pais.csv", encoding="utf-8-sig"
        ),
        "contenido_idioma": pd.read_csv(
            base_dir / "contenido_idioma.csv", encoding="utf-8-sig"
        ),
        "dim_idiomas": pd.read_csv(
            base_dir / "dim_idiomas.csv", encoding="utf-8-sig"
        ),
        "dim_paises": pd.read_csv(
            base_dir / "dim_paises.csv", encoding="utf-8-sig"
        ),
        "costos_series": pd.read_csv(
            base_dir / "costos_series_estimados_SIM.csv", encoding="utf-8-sig"
        ),
        "diccionario": pd.read_csv(
            base_dir / "DICCIONARIO_CAMPOS.csv", encoding="utf-8-sig"
        ),
    }


def _primer_elemento(texto: object, vacio: str = "Sin registro") -> str:
    if pd.isna(texto) or not str(texto).strip():
        return vacio
    return str(texto).split(",")[0].strip() or vacio


def build_analysis_table(
    sources: dict[str, pd.DataFrame] | None = None,
    root: Path | None = None,
) -> pd.DataFrame:
    """Integra ofertas (1.450 filas) con el catálogo (1:1 por oferta) y valida integridad.

    Mantiene estrictamente una fila por oferta_id (validate='many_to_one') para evitar
    cualquier duplicación de costos o ingresos por fan-out de géneros o países.
    """
    src = sources or load_raw_sources(root)
    ofertas_raw = src["ofertas"]
    catalogo = src["catalogo"]
    dim_idiomas = src["dim_idiomas"]

    ofertas = ofertas_raw.rename(columns=NOMBRES_OFERTAS).copy()
    requeridas = ["oferta_id", "contenido_id", *NOMBRES_OFERTAS.values()]
    numericas = [
        "costo_usd",
        "ingreso_simulado_usd",
        "reproducciones_simuladas",
        "plazo_meses",
        "exclusiva",
    ]
    ofertas[numericas] = ofertas[numericas].apply(pd.to_numeric, errors="raise")

    # Validaciones estrictas de integridad
    assert not ofertas[requeridas].isna().any().any(), "Faltan campos obligatorios en ofertas."
    assert ofertas["oferta_id"].is_unique, "Hay oferta_id duplicados."
    assert catalogo["contenido_id"].notna().all(), "Faltan claves en el catálogo."
    assert catalogo["contenido_id"].is_unique, "Hay contenido_id duplicados en el catálogo."
    assert np.isfinite(ofertas[numericas].to_numpy()).all(), "Existen valores no finitos."
    assert (ofertas["costo_usd"] > 0).all(), "Existen costos <= 0."
    assert (ofertas["plazo_meses"] > 0).all(), "Existen plazos <= 0."
    assert (ofertas[["ingreso_simulado_usd", "reproducciones_simuladas"]] >= 0).all().all()
    assert ofertas["exclusiva"].isin([0, 1]).all(), "Código de exclusividad inválido."
    assert ofertas["riesgo_renovacion"].isin(["Bajo", "Medio", "Alto"]).all()

    cols_cat = [
        "contenido_id",
        "titulo",
        "tipo_origen",
        "anio_estreno",
        "idioma_original_fuente",
        "origen_registro",
        "votos_numero_fuente",
        "voto_promedio_fuente",
        "popularidad_indice_fuente",
        "generos_fuente_texto",
        "paises_fuente_texto",
        "es_animacion_fuente",
    ]
    df = ofertas.merge(
        catalogo[cols_cat],
        on="contenido_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )
    assert df["_merge"].eq("both").all(), "Hay ofertas sin coincidencia en el catálogo."
    assert len(df) == len(ofertas) and df["oferta_id"].is_unique
    assert df["titulo"].notna().all(), "Hay ofertas sin título."
    df = df.drop(columns="_merge")

    # Enriquecer etiqueta de idioma (many_to_one, no altera número de filas)
    df = df.merge(
        dim_idiomas[["idioma_codigo", "etiqueta_es", "homologacion_pendiente"]],
        left_on="idioma_original_fuente",
        right_on="idioma_codigo",
        how="left",
        validate="many_to_one",
    ).drop(columns=["idioma_codigo"])
    df["idioma_etiqueta"] = df["etiqueta_es"].fillna("Sin registro")
    df = df.drop(columns=["etiqueta_es"])

    # Variables derivadas (sin alterar datos originales)
    df["tipo_es"] = df["tipo_origen"].map(TIPO_ES).fillna(df["tipo_origen"])
    df["exclusiva_txt"] = df["exclusiva"].map({0: "No", 1: "Sí"})
    df["saldo_base_usd"] = df["ingreso_simulado_usd"] - df["costo_usd"]
    df["saldo_baja_usd"] = df["ingreso_simulado_usd"] * 0.7 - df["costo_usd"]
    df["saldo_alta_usd"] = df["ingreso_simulado_usd"] * 1.3 - df["costo_usd"]
    df["roi_base"] = df["saldo_base_usd"] / df["costo_usd"]
    df["costo_por_repro_usd"] = df["costo_usd"] / df["reproducciones_simuladas"].replace(0, np.nan)
    df["costo_mensual_usd"] = df["costo_usd"] / df["plazo_meses"]
    df["sin_votos_fuente"] = df["votos_numero_fuente"].fillna(0).eq(0)
    df["genero_principal"] = df["generos_fuente_texto"].map(_primer_elemento)
    df["pais_principal"] = df["paises_fuente_texto"].map(_primer_elemento)

    return df.sort_values("oferta_id").reset_index(drop=True)


# ── Auditoría de calidad, fan-out y contexto de planes ───────────────────────
def audit_data_quality(
    sources: dict[str, pd.DataFrame] | None = None,
    df: pd.DataFrame | None = None,
    root: Path | None = None,
) -> pd.DataFrame:
    """Cuantifica integridad de uniones, efecto de fan-out y alertas de calidad."""
    src = sources or load_raw_sources(root)
    analisis = df if df is not None else build_analysis_table(src, root)

    ofertas = src["ofertas"]
    gen = src["contenido_genero"]
    pais = src["contenido_pais"]
    dim_i = src["dim_idiomas"]
    dim_p = src["dim_paises"]
    planes = src["planes"]

    costo_real_total = float(analisis["costo_usd"].sum())
    join_gen = ofertas.merge(gen, on="contenido_id", how="left")
    join_pais = ofertas.merge(pais, on="contenido_id", how="left")

    costo_inflado_gen = float(join_gen["costo_licencia_total_SIM_usd"].sum())
    costo_inflado_pais = float(join_pais["costo_licencia_total_SIM_usd"].sum())

    sin_genero = int((~ofertas["contenido_id"].isin(gen["contenido_id"])).sum())
    sin_pais = int((~ofertas["contenido_id"].isin(pais["contenido_id"])).sum())
    sin_votos = int(analisis["sin_votos_fuente"].sum())
    idiomas_pend = int(dim_i["homologacion_pendiente"].sum())
    paises_rev = int(dim_p["region_revisar"].sum())
    match_planes = sorted(set(planes["mercado"]) & set(analisis["territorio"]))

    rows = [
        {
            "Dimension": "Unión principal (ofertas × catálogo)",
            "Hallazgo": f"{len(analisis):,} filas (1:1 por oferta_id; 0 sin coincidencia)",
            "Efecto_o_riesgo": "Mantiene exactitud al sumar costos e ingresos simulados.",
            "Decision_tomada": "Usar validate='many_to_one' por contenido_id como tabla analítica base.",
        },
        {
            "Dimension": "Fan-out tabla puente contenido_genero",
            "Hallazgo": f"Multiplica {len(ofertas):,} → {len(join_gen):,} filas (+{(len(join_gen)/len(ofertas)-1)*100:.1f}%); {sin_genero} ofertas sin género",
            "Efecto_o_riesgo": f"Inflaría el costo total de {fusd_m(costo_real_total)} a {fusd_m(costo_inflado_gen)}.",
            "Decision_tomada": "No sumar métricas financieras tras cruzar tabla puente; usar género solo como atributo descriptivo o filtro.",
        },
        {
            "Dimension": "Fan-out tabla puente contenido_pais",
            "Hallazgo": f"Multiplica {len(ofertas):,} → {len(join_pais):,} filas (+{(len(join_pais)/len(ofertas)-1)*100:.1f}%); {sin_pais} ofertas sin país",
            "Efecto_o_riesgo": f"Inflaría el costo total de {fusd_m(costo_real_total)} a {fusd_m(costo_inflado_pais)}.",
            "Decision_tomada": "Mantener fuera de la agregación financiera; no confundir país de producción con derechos territoriales.",
        },
        {
            "Dimension": "Títulos sin votos fuente (votos = 0)",
            "Hallazgo": f"{sin_votos} de {len(analisis):,} ofertas ({sin_votos/len(analisis)*100:.1f}%) tienen 0 votos registrados",
            "Efecto_o_riesgo": "voto_promedio_fuente = 0 refleja ausencia de votos, no mala calificación.",
            "Decision_tomada": "Señalizar explícitamente sin_votos_fuente y permitir filtrar en el simulador comercial.",
        },
        {
            "Dimension": "Dimensiones auxiliares pendientes",
            "Hallazgo": f"{idiomas_pend}/{len(dim_i)} idiomas pendientes de homologación; {paises_rev}/{len(dim_p)} países con región por revisar",
            "Efecto_o_riesgo": "Agrupaciones regionales o por idioma pueden tener etiquetas incompletas.",
            "Decision_tomada": "Documentar limitación; no confundir idioma original con disponibilidad de doblaje.",
        },
        {
            "Dimension": "Cruce territorial con planes_suscripcion",
            "Hallazgo": f"Única coincidencia literal: {', '.join(match_planes)} (planes por país vs. ofertas por territorio contractual)",
            "Efecto_o_riesgo": "No existe método de atribución directo para sumar ingresos de suscripción por licencia.",
            "Decision_tomada": "Usar planes_suscripcion_escenario.csv únicamente como contexto de tamaño de mercado.",
        },
        {
            "Dimension": "Horizonte temporal del ingreso proyectado",
            "Hallazgo": "El CSV no especifica si ingreso_atribuido_proyectado_SIM_usd cubre todo el plazo o un año",
            "Efecto_o_riesgo": "Comparar contra costo_licencia_total_SIM_usd supone equivalencia temporal.",
            "Decision_tomada": "Declarar supuesto de trabajo explícito y recomendar validación contractual antes de negociar.",
        },
    ]
    return pd.DataFrame(rows)


def audit_planes_context(
    sources: dict[str, pd.DataFrame] | None = None,
    root: Path | None = None,
) -> pd.DataFrame:
    """Resume planes_suscripcion_escenario.csv como contexto de mercado (sin cruzar a licencias)."""
    src = sources or load_raw_sources(root)
    pl = src["planes"].copy()
    pl["ingreso_mensual_mercado_usd_sim"] = (
        pl["tarifa_mensual_usd_SIM"] * pl["suscriptores_activos_SIM"]
    )
    pl["repro_mensuales_mercado_sim"] = (
        pl["suscriptores_activos_SIM"] * pl["reproducciones_mes_por_usuario_SIM"]
    )
    resumen = (
        pl.groupby("mercado", as_index=False)
        .agg(
            planes=("plan", "nunique"),
            suscriptores_sim=("suscriptores_activos_SIM", "sum"),
            ingreso_mensual_sim_usd=("ingreso_mensual_mercado_usd_sim", "sum"),
            repro_mensuales_sim=("repro_mensuales_mercado_sim", "sum"),
        )
        .sort_values("ingreso_mensual_sim_usd", ascending=False)
        .reset_index(drop=True)
    )
    resumen["arpu_ponderado_usd"] = (
        resumen["ingreso_mensual_sim_usd"] / resumen["suscriptores_sim"]
    )
    return resumen


# ── Optimización binaria exacta (MILP) ───────────────────────────────────────
@dataclass(frozen=True)
class PolicySpec:
    """Especificación de política de selección para el optimizador MILP."""
    nombre: str
    factor_demanda: float = 1.0
    n_licencias: int = CANTIDAD_LICENCIAS
    presupuesto_usd: float = PRESUPUESTO_USD
    max_riesgo_alto: int | None = None
    min_exclusivas: int = 0
    excluir_sin_votos: bool = False
    territorios: tuple[str, ...] | None = None
    tipos: tuple[str, ...] | None = None
    plazos: tuple[int, ...] | None = None


def solve_portfolio(df: pd.DataFrame, spec: PolicySpec) -> pd.DataFrame:
    """Resuelve la selección binaria óptima exacta maximizando el saldo simulado.

    Devuelve un DataFrame con las ofertas elegidas, o lanza ValueError si la
    combinación de restricciones es infactible.
    """
    n = len(df)
    costos = df["costo_usd"].to_numpy(dtype=float)
    ingresos = df["ingreso_simulado_usd"].to_numpy(dtype=float)
    saldo = ingresos * spec.factor_demanda - costos

    # Máscara de elegibilidad según filtros opcionales
    elegible = np.ones(n, dtype=bool)
    if spec.excluir_sin_votos:
        elegible &= ~df["sin_votos_fuente"].to_numpy(dtype=bool)
    if spec.territorios:
        elegible &= df["territorio"].isin(spec.territorios).to_numpy(dtype=bool)
    if spec.tipos:
        elegible &= df["tipo_es"].isin(spec.tipos).to_numpy(dtype=bool)
    if spec.plazos:
        elegible &= df["plazo_meses"].isin(spec.plazos).to_numpy(dtype=bool)

    if int(elegible.sum()) < spec.n_licencias:
        raise ValueError(
            f"Solo hay {int(elegible.sum())} ofertas elegibles; se requieren {spec.n_licencias}."
        )

    rows = [np.ones(n, dtype=float), costos]
    lbs = [float(spec.n_licencias), -np.inf]
    ubs = [float(spec.n_licencias), float(spec.presupuesto_usd)]

    if spec.max_riesgo_alto is not None:
        rows.append(df["riesgo_renovacion"].eq("Alto").to_numpy(dtype=float))
        lbs.append(0.0)
        ubs.append(float(spec.max_riesgo_alto))

    if spec.min_exclusivas > 0:
        rows.append(df["exclusiva"].to_numpy(dtype=float))
        lbs.append(float(spec.min_exclusivas))
        ubs.append(float(spec.n_licencias))

    res = milp(
        c=-saldo,
        integrality=np.ones(n, dtype=int),
        bounds=Bounds(0.0, elegible.astype(float)),
        constraints=LinearConstraint(np.vstack(rows), lb=lbs, ub=ubs),
        options={"mip_rel_gap": 0.0},
    )
    if not res.success or res.x is None:
        raise ValueError(f"No existe cartera factible para '{spec.nombre}': {res.message}")

    elegida = np.rint(res.x).astype(bool)
    assert np.allclose(res.x, elegida, rtol=0, atol=1e-6)
    assert int(elegida.sum()) == spec.n_licencias
    assert float(costos[elegida].sum()) <= spec.presupuesto_usd + 1e-6
    assert res.mip_gap <= 1e-9, "La solución no quedó certificada como óptima."

    sel = df.loc[elegida].copy()
    sel["saldo_escenario_usd"] = sel["ingreso_simulado_usd"] * spec.factor_demanda - sel["costo_usd"]
    sel["cartera"] = spec.nombre
    return sel.sort_values(["saldo_escenario_usd", "oferta_id"], ascending=[False, True]).reset_index(drop=True)


def summarize_portfolio(
    seleccion: pd.DataFrame,
    nombre: str | None = None,
    factor_demanda: float = 1.0,
    presupuesto_usd: float = PRESUPUESTO_USD,
) -> dict:
    """Calcula KPIs consolidados de una cartera de licencias."""
    gasto = float(seleccion["costo_usd"].sum())
    ing_base = float(seleccion["ingreso_simulado_usd"].sum())
    ing_aj = ing_base * factor_demanda
    saldo_aj = ing_aj - gasto
    saldo_base = ing_base - gasto
    saldo_baja = ing_base * 0.7 - gasto
    saldo_alta = ing_base * 1.3 - gasto
    repro_base = float(seleccion["reproducciones_simuladas"].sum())
    repro_aj = repro_base * factor_demanda
    return {
        "Cartera": nombre or str(seleccion["cartera"].iloc[0]),
        "Licencias": int(len(seleccion)),
        "Gasto": gasto,
        "Presupuesto disponible": presupuesto_usd - gasto,
        "Uso presupuesto (%)": gasto / presupuesto_usd,
        "Ingreso base": ing_base,
        "Ingreso ajustado": ing_aj,
        "Saldo −30%": saldo_baja,
        "Saldo base": saldo_base,
        "Saldo +30%": saldo_alta,
        "Saldo en demanda actual": saldo_aj,
        "ROI base": saldo_base / gasto if gasto else np.nan,
        "ROI en demanda actual": saldo_aj / gasto if gasto else np.nan,
        "Reproducciones base": repro_base,
        "Reproducciones ajustadas": repro_aj,
        "Costo por reproducción base": gasto / repro_base if repro_base else np.nan,
        "Exclusivas": int(seleccion["exclusiva"].sum()),
        "Riesgo alto": int(seleccion["riesgo_renovacion"].eq("Alto").sum()),
        "Riesgo medio": int(seleccion["riesgo_renovacion"].eq("Medio").sum()),
        "Riesgo bajo": int(seleccion["riesgo_renovacion"].eq("Bajo").sum()),
        "Películas": int(seleccion["tipo_origen"].eq("Movie").sum()),
        "Series": int(seleccion["tipo_origen"].eq("TV Show").sum()),
        "Sin votos fuente": int(seleccion["sin_votos_fuente"].sum()),
        "Territorios cubiertos": int(seleccion["territorio"].nunique()),
    }


def compute_all_scenarios(
    df: pd.DataFrame | None = None,
    root: Path | None = None,
) -> dict:
    """Calcula las carteras oficiales (Principal y Alternativa −30%) más escenarios de política."""
    analisis = df if df is not None else build_analysis_table(root=root)

    specs_core = {
        "Principal": PolicySpec("Principal", factor_demanda=1.0),
        "Alternativa (−30%)": PolicySpec("Alternativa (−30%)", factor_demanda=0.7),
    }
    specs_extra = {
        "Óptima (+30%)": PolicySpec("Óptima (+30%)", factor_demanda=1.3),
        "Mín. 6 exclusivas (base)": PolicySpec(
            "Mín. 6 exclusivas (base)", factor_demanda=1.0, min_exclusivas=6
        ),
        "Sin riesgo alto (base)": PolicySpec(
            "Sin riesgo alto (base)", factor_demanda=1.0, max_riesgo_alto=0
        ),
        "Alternativa sin 0 votos (−30%)": PolicySpec(
            "Alternativa sin 0 votos (−30%)", factor_demanda=0.7, excluir_sin_votos=True
        ),
    }

    carteras_core = {k: solve_portfolio(analisis, s) for k, s in specs_core.items()}
    carteras_extra = {k: solve_portfolio(analisis, s) for k, s in specs_extra.items()}
    todas = {**carteras_core, **carteras_extra}

    principal = carteras_core["Principal"]
    alternativa = carteras_core["Alternativa (−30%)"]
    ids_p = set(principal["oferta_id"])
    ids_a = set(alternativa["oferta_id"])
    ids_high = set(carteras_extra["Óptima (+30%)"]["oferta_id"])

    # Punto de quiebre exacto entre Principal y Alternativa (−30%)
    cb = float(principal["costo_usd"].sum())
    rb = float(principal["ingreso_simulado_usd"].sum())
    ca = float(alternativa["costo_usd"].sum())
    ra = float(alternativa["ingreso_simulado_usd"].sum())
    factor_quiebre = (cb - ca) / (rb - ra)

    # Tabla de resumen de carteras principales y políticas
    resumen_core = pd.DataFrame(
        [summarize_portfolio(sel, nom) for nom, sel in carteras_core.items()]
    )
    resumen_politicas = pd.DataFrame(
        [
            summarize_portfolio(todas[k], k)
            for k in [
                "Principal",
                "Alternativa (−30%)",
                "Mín. 6 exclusivas (base)",
                "Sin riesgo alto (base)",
                "Alternativa sin 0 votos (−30%)",
            ]
        ]
    )

    # Matriz de sensibilidad (3 escenarios × 2 carteras core)
    comp_rows = []
    for esc_nombre, factor in ESCENARIOS_DEMANDA.items():
        for nom, sel in carteras_core.items():
            gasto = float(sel["costo_usd"].sum())
            ing_aj = float(sel["ingreso_simulado_usd"].sum()) * factor
            rep_aj = float(sel["reproducciones_simuladas"].sum()) * factor
            comp_rows.append(
                {
                    "Escenario": esc_nombre,
                    "Factor": factor,
                    "Cartera": nom,
                    "Costo": gasto,
                    "Ingreso ajustado": ing_aj,
                    "Saldo simulado": ing_aj - gasto,
                    "ROI simulado": (ing_aj - gasto) / gasto,
                    "Reproducciones simuladas": rep_aj,
                }
            )
    comparacion = pd.DataFrame(comp_rows)

    # Curva continua de sensibilidad (0.65 a 1.35 + punto de quiebre)
    factores_grid = sorted({round(x, 2) for x in np.linspace(0.65, 1.35, 15)} | {round(factor_quiebre, 4)})
    curva_rows = []
    for f in factores_grid:
        for nom, sel in carteras_core.items():
            gasto = float(sel["costo_usd"].sum())
            ing_aj = float(sel["ingreso_simulado_usd"].sum()) * f
            curva_rows.append(
                {
                    "Factor": f,
                    "Cambio_pct": (f - 1.0) * 100.0,
                    "Cartera": nom,
                    "Saldo_usd": ing_aj - gasto,
                    "ROI": (ing_aj - gasto) / gasto,
                }
            )
    curva_sensibilidad = pd.DataFrame(curva_rows)

    # Tabla exacta de las 3 ofertas que salen y 3 que entran
    cambios = analisis.loc[analisis["oferta_id"].isin(ids_p ^ ids_a)].copy()
    cambios["Cambio"] = np.where(
        cambios["oferta_id"].isin(ids_p),
        "Sale de Principal",
        "Entra en Alternativa (−30%)",
    )
    cambios = cambios.sort_values(["Cambio", "costo_usd"], ascending=[False, False]).reset_index(drop=True)

    # Distribución territorial comparada
    detalle_core = pd.concat(
        [sel.assign(cartera=nom) for nom, sel in carteras_core.items()],
        ignore_index=True,
    )
    territorios = (
        detalle_core.pivot_table(
            index="territorio",
            columns="cartera",
            values="oferta_id",
            aggfunc="count",
            fill_value=0,
        )
        .astype(int)
        .reset_index()
    )
    territorios = territorios[["territorio", "Principal", "Alternativa (−30%)"]]

    return {
        "analisis": analisis,
        "carteras_core": carteras_core,
        "carteras_extra": carteras_extra,
        "todas": todas,
        "resumen_core": resumen_core,
        "resumen_politicas": resumen_politicas,
        "comparacion": comparacion,
        "curva_sensibilidad": curva_sensibilidad,
        "cambios": cambios,
        "territorios": territorios,
        "ids_principal": ids_p,
        "ids_alternativa": ids_a,
        "ids_comunes": ids_p & ids_a,
        "principal_igual_a_alta": ids_p == ids_high,
        "factor_quiebre": factor_quiebre,
        "cambio_quiebre_pct": (factor_quiebre - 1.0) * 100.0,
        "ahorro_gasto_alt": cb - ca,
        "ventaja_saldo_baja_alt": (ra * 0.7 - ca) - (rb * 0.7 - cb),
        "costo_oportunidad_base_alt": (rb - cb) - (ra - ca),
    }


def verificar_gasto_desde_csv(
    ids_seleccion: Iterable[str],
    root: Path | None = None,
) -> dict:
    """Reproduce el gasto total directamente desde el CSV original (prueba de defensa)."""
    r = root or find_project_root()
    _, case_dir, _ = get_data_dirs(r)
    ruta = case_dir / "ofertas_licenciamiento_simuladas.csv"
    col_costo = "costo_licencia_total_SIM_usd"
    control = pd.read_csv(ruta, usecols=["oferta_id", col_costo], encoding="utf-8-sig")
    ids_set = set(ids_seleccion)
    elegidas = control.loc[control["oferta_id"].isin(ids_set), col_costo]
    gasto = int(elegidas.sum())
    return {
        "ruta_csv": ruta.relative_to(r).as_posix(),
        "cantidad": int(len(elegidas)),
        "gasto_usd": gasto,
        "disponible_usd": PRESUPUESTO_USD - gasto,
        "cumple_tope": gasto <= PRESUPUESTO_USD,
    }


def export_processed_data(root: Path | None = None) -> dict[str, Path]:
    """Exporta tablas limpias y resultados clave a data/processed/."""
    _, _, proc_dir = get_data_dirs(root)
    proc_dir.mkdir(parents=True, exist_ok=True)

    sources = load_raw_sources(root)
    analisis = build_analysis_table(sources, root)
    sc = compute_all_scenarios(analisis, root)
    aud = audit_data_quality(sources, analisis, root)

    analisis_export = analisis.copy()
    analisis_export["en_principal"] = analisis_export["oferta_id"].isin(sc["ids_principal"])
    analisis_export["en_alternativa"] = analisis_export["oferta_id"].isin(sc["ids_alternativa"])

    outputs = {
        "ofertas_enriquecidas": proc_dir / "ofertas_enriquecidas.csv",
        "cartera_principal": proc_dir / "cartera_principal.csv",
        "cartera_alternativa": proc_dir / "cartera_alternativa.csv",
        "comparacion_escenarios": proc_dir / "comparacion_escenarios.csv",
        "resumen_politicas": proc_dir / "resumen_politicas.csv",
        "cambios": proc_dir / "cambios_principal_vs_alternativa.csv",
        "auditoria_calidad": proc_dir / "auditoria_calidad.csv",
    }
    analisis_export.to_csv(outputs["ofertas_enriquecidas"], index=False, encoding="utf-8-sig")
    sc["carteras_core"]["Principal"].to_csv(outputs["cartera_principal"], index=False, encoding="utf-8-sig")
    sc["carteras_core"]["Alternativa (−30%)"].to_csv(outputs["cartera_alternativa"], index=False, encoding="utf-8-sig")
    sc["comparacion"].to_csv(outputs["comparacion_escenarios"], index=False, encoding="utf-8-sig")
    sc["resumen_politicas"].to_csv(outputs["resumen_politicas"], index=False, encoding="utf-8-sig")
    sc["cambios"].to_csv(outputs["cambios"], index=False, encoding="utf-8-sig")
    aud.to_csv(outputs["auditoria_calidad"], index=False, encoding="utf-8-sig")
    return outputs


def setup_matplotlib() -> None:
    """Aplica estilo editorial consistente y accesible para figuras PNG."""
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "figure.facecolor": "#ffffff",
            "axes.facecolor": "#ffffff",
            "axes.edgecolor": PALETTE["borde"],
            "axes.labelcolor": PALETTE["tinta"],
            "axes.titlecolor": PALETTE["tinta"],
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": PALETTE["neutro"],
            "ytick.color": PALETTE["neutro"],
            "grid.color": PALETTE["gris_suave"],
            "grid.alpha": 0.45,
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.frameon": False,
            "text.parse_math": False,
        }
    )


if __name__ == "__main__":
    r = find_project_root()
    out = export_processed_data(r)
    sc = compute_all_scenarios(root=r)
    ver = verificar_gasto_desde_csv(sc["ids_principal"], root=r)
    print("Exportados:", {k: v.name for k, v in out.items()})
    print(sc["resumen_politicas"][["Cartera", "Gasto", "Saldo base", "Saldo −30%", "ROI base", "Exclusivas", "Riesgo alto", "Sin votos fuente"]].to_string(index=False))
    print(f"Punto de quiebre: factor={sc['factor_quiebre']:.4f} ({sc['cambio_quiebre_pct']:+.1f}%)")
    print("Verificación CSV directa:", ver)
