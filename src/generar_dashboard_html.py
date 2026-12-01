"""Genera dashboard/G04_Dashboard.html: dashboard interactivo autocontenido en un solo archivo.

Se abre con doble clic en cualquier navegador, sin instalar Python ni necesitar internet:
incrusta los datos procesados de src/g04_licenciamiento.py y la librería Plotly.js completa.
Aplica criterios de accesibilidad WCAG 2.1 (tabs accesibles con teclado e indicador no solo
cromático, tablas responsivas con container queries y encabezados sticky, paleta daltónica).

Uso:  python src/generar_dashboard_html.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import plotly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g04_licenciamiento as g04  # noqa: E402

ROOT = g04.find_project_root()
OUT = ROOT / "dashboard" / "G04_Dashboard.html"
PLOTLY_JS = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"


def build_payload() -> dict:
    sources = g04.load_raw_sources(ROOT)
    analisis = g04.build_analysis_table(sources, ROOT)
    sc = g04.compute_all_scenarios(analisis, ROOT)
    aud = g04.audit_data_quality(sources, analisis, ROOT)
    planes = g04.audit_planes_context(sources, ROOT)
    ver_p = g04.verificar_gasto_desde_csv(sc["ids_principal"], ROOT)
    ver_a = g04.verificar_gasto_desde_csv(sc["ids_alternativa"], ROOT)

    # Compactar ofertas para el navegador
    ofertas_rows = []
    ids_com = sc["ids_comunes"]
    ids_sp = sc["ids_principal"] - sc["ids_alternativa"]
    ids_sa = sc["ids_alternativa"] - sc["ids_principal"]

    for r in analisis.itertuples(index=False):
        if r.oferta_id in ids_com:
            grp = "comun"
        elif r.oferta_id in ids_sp:
            grp = "solo_p"
        elif r.oferta_id in ids_sa:
            grp = "solo_a"
        else:
            grp = "resto"
        ofertas_rows.append(
            {
                "id": r.oferta_id,
                "t": str(r.titulo),
                "tp": str(r.tipo_es),
                "an": int(r.anio_estreno) if str(r.anio_estreno).isdigit() else 0,
                "tr": str(r.territorio),
                "pl": int(r.plazo_meses),
                "ex": int(r.exclusiva),
                "rg": str(r.riesgo_renovacion),
                "c": round(float(r.costo_usd), 2),
                "i": round(float(r.ingreso_simulado_usd), 2),
                "rp": int(r.reproducciones_simuladas),
                "v": int(r.votos_numero_fuente) if not (r.votos_numero_fuente != r.votos_numero_fuente) else 0,
                "gp": str(r.genero_principal),
                "g": grp,
            }
        )

    pol_map = {}
    for key in [
        "Principal",
        "Alternativa (−30%)",
        "Mín. 6 exclusivas (base)",
        "Sin riesgo alto (base)",
        "Alternativa sin 0 votos (−30%)",
    ]:
        pol_map[key] = sc["todas"][key]["oferta_id"].tolist()

    return {
        "meta": {
            "presupuesto": g04.PRESUPUESTO_USD,
            "nLicencias": g04.CANTIDAD_LICENCIAS,
            "factorQuiebre": round(float(sc["factor_quiebre"]), 4),
            "cambioQuiebrePct": round(float(sc["cambio_quiebre_pct"]), 1),
            "ahorroAlt": round(float(sc["ahorro_gasto_alt"]), 2),
            "ventajaBajaAlt": round(float(sc["ventaja_saldo_baja_alt"]), 2),
            "verificacionCsv": ver_p,
            "verificacionCsvAlt": ver_a,
            "integrantes": g04.INTEGRANTES,
        },
        "paleta": g04.PALETTE,
        "ofertas": ofertas_rows,
        "politicas": pol_map,
        "auditoria": aud.to_dict(orient="records"),
        "planes": planes.to_dict(orient="records"),
    }


TEMPLATE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>G04 · Adquisición y Licenciamiento · Dashboard Ejecutivo</title>
<style>
:root{
  --surface:#f8f9fa; --card:#ffffff; --border:#dfe4ea; --text:#182839; --muted:#526071; --faint:#697788;
  --accent:#175581; --alt:#af4900; --pos:#007563; --danger:#b8292f; --chip:#eef2f6;
  --accent-soft:#edf4fa; --alt-soft:#fdf4ec; --warn-soft:#fff8e6;
}
*{box-sizing:border-box}
body{margin:0;background:var(--surface);color:var(--text);font:14px/1.48 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1320px;margin:0 auto;padding:20px 18px 44px}
.eyebrow{font-size:11.5px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:2px}
header h1{font-size:24px;line-height:1.2;margin:0 0 4px}
header .sub{margin:0 0 10px;color:var(--muted)}
.trace{background:var(--accent-soft);border-left:4px solid var(--accent);padding:9px 12px;border-radius:6px;font-size:12.5px;margin-bottom:14px}

.controls{display:flex;flex-wrap:wrap;gap:14px;align-items:center;background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px 14px;margin-bottom:14px;position:sticky;top:0;z-index:20;box-shadow:0 2px 10px rgba(24,40,57,.05)}
.slider-box{display:flex;align-items:center;gap:10px;flex:1 1 320px;min-width:260px}
.slider-box label{font-weight:650;font-size:13px;white-space:nowrap}
.slider-box input[type=range]{flex:1;accent-color:var(--accent);cursor:pointer}
.pill-val{font-variant-numeric:tabular-nums;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--chip);min-width:66px;text-align:center}
.presets{display:flex;gap:6px;flex-wrap:wrap}
.btn{border:1px solid var(--border);background:var(--chip);color:var(--text);padding:6px 10px;border-radius:8px;font:inherit;font-size:12.5px;cursor:pointer}
.btn:hover{border-color:var(--accent)}
.btn.active{background:var(--accent);color:#fff;border-color:var(--accent)}

.kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin-bottom:14px}
.kpi{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:12px 14px}
.kpi .k{font-size:11.5px;font-weight:650;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
.kpi .v{font-size:22px;font-weight:750;font-variant-numeric:tabular-nums;margin:3px 0;line-height:1.2}
.kpi .s{font-size:12px;color:var(--faint)}
@media (max-width:1020px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:560px){.kpis{grid-template-columns:1fr}}

/* Pestañas accesibles en una sola fila con desplazamiento horizontal */
.tablist{display:flex;gap:4px;overflow-x:auto;scroll-snap-type:inline proximity;border-bottom:1px solid var(--border);margin-bottom:14px;scrollbar-width:none}
.tablist::-webkit-scrollbar{display:none}
[role="tab"]{position:relative;flex:none;scroll-snap-align:start;background:none;border:0;padding:10px 14px;color:var(--muted);font:inherit;font-size:13.5px;cursor:pointer;white-space:nowrap}
[role="tab"]:focus-visible{outline:2px solid var(--accent);outline-offset:-2px;border-radius:4px}
[role="tab"][aria-selected="true"]{color:var(--accent)}
[role="tab"][aria-selected="true"]::after{content:"";position:absolute;inset:auto 0 0;border-block-end:3px solid var(--accent)}

/* No padding/borders/bg on [role="tabpanel"] itself; put styles on inner wrapper */
.panel-inner{display:grid;gap:14px}
.rec-banner{border:1px solid var(--border);border-radius:10px;padding:12px 14px;font-size:13.5px}
.grid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
@media (max-width:920px){.grid2{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:14px;min-width:0}
.card h2{font-size:15.5px;margin:0 0 2px}
.card .sub{font-size:12.5px;color:var(--muted);margin:0 0 8px}
.chart{height:370px;width:100%}
.chart-tall{height:430px;width:100%}

.filter-bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:10px}
.filter-bar select,.filter-bar input[type=search]{border:1px solid var(--border);background:var(--surface);color:var(--text);padding:6px 9px;border-radius:8px;font:inherit;font-size:13px}
.filter-bar label{display:inline-flex;gap:6px;align-items:center;font-size:13px;cursor:pointer}

/* Tabla responsiva accesible con encabezados fijos */
.table-wrapper{overflow:auto;max-inline-size:100%;max-block-size:min(480px,72vh);container-type:inline-size;border:1px solid var(--border);border-radius:8px;background:var(--card)}
.table-wrapper:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
table{width:100%;border-collapse:separate;border-spacing:0;font-size:13px;font-variant-numeric:tabular-nums}
caption{text-align:left;font-weight:650;padding:9px 12px;color:var(--muted);font-size:12.5px;background:var(--surface);border-bottom:1px solid var(--border)}
thead{position:sticky;inset-block-start:0;z-index:2;background:var(--surface)}
th,td{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left;white-space:nowrap}
th.num,td.num{text-align:right}
tbody th{position:sticky;inset-inline-start:0;z-index:1;background:var(--card);font-weight:650;border-right:1px solid var(--border)}
tbody tr:hover td,tbody tr:hover th{background:#f3f7fb}
.badge{display:inline-block;padding:2px 7px;border-radius:999px;font-size:11.5px;font-weight:650}
.b-alto{background:#fdecea;color:var(--danger)}
.b-medio{background:#fff4e0;color:#8a4f00}
.b-bajo{background:#e6f4f1;color:var(--pos)}
.b-si{background:var(--accent-soft);color:var(--accent)}
.b-warn{background:var(--warn-soft);color:#7a4b00}

@container (width < 600px){
  table,thead,tbody,tr,th,td{display:block;white-space:normal}
  thead{display:none}
  tr{margin-block-end:12px;border:1px solid var(--border);border-radius:8px;overflow:hidden}
  tbody th{position:sticky;inset-block-start:0;z-index:2;background:var(--chip);border-right:0}
  td{display:flex;justify-content:space-between;gap:12px;text-align:right}
  td::before{content:attr(data-label) ": ";font-weight:600;color:var(--muted);text-align:left}
}
footer{margin-top:20px;font-size:12px;color:var(--faint);border-top:1px solid var(--border);padding-top:12px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="eyebrow">EFT ADY1104 · CASO 4 (G04) · COMPRAS Y DIRECCIÓN COMERCIAL</div>
    <h1>Adquisición y Licenciamiento: Selección de 20 Ofertas bajo US$ 8 M</h1>
    <p class="sub">1.450 ofertas simuladas integradas con Catálogo Audiovisual 2.0 (32.471 registros) · Optimización binaria exacta (MILP) y sensibilidad ±30%.</p>
    <div class="trace">
      <strong>Trazabilidad metodológica:</strong> Costos, ingresos atribuibles y reproducciones son <strong>escenarios simulados (SIM)</strong>; los metadatos del catálogo provienen de un archivo fuente no verificado y no acreditan disponibilidad en plataformas reales.
    </div>
  </header>

  <section class="controls" aria-label="Controles de sensibilidad de demanda">
    <div class="slider-box">
      <label for="demandSlider">Demanda vs. base:</label>
      <input id="demandSlider" type="range" min="-30" max="30" step="5" value="0">
      <span id="demandOut" class="pill-val">0%</span>
    </div>
    <div class="presets" role="group" aria-label="Escenarios rápidos">
      <button type="button" class="btn" data-demand="-30">−30% (Contracción)</button>
      <button type="button" class="btn active" data-demand="0">0% (Base)</button>
      <button type="button" class="btn" data-demand="30">+30% (Expansión)</button>
    </div>
  </section>

  <section class="kpis" id="kpiGrid" aria-label="Indicadores clave de decisión"></section>

  <div class="tablist" role="tablist" aria-label="Vistas del dashboard G04">
    <button type="button" role="tab" id="tab-1" aria-selected="true">1 · Decisión y sensibilidad (±30%)</button>
    <button type="button" role="tab" id="tab-2" aria-selected="false">2 · Políticas comerciales (5 escenarios)</button>
    <button type="button" role="tab" id="tab-3" aria-selected="false">3 · Detalle de carteras (20 ofertas)</button>
    <button type="button" role="tab" id="tab-4" aria-selected="false">4 · Explorar 1.450 ofertas y auditoría</button>
  </div>

  <!-- TAB 1 -->
  <div role="tabpanel" id="panel-1" aria-labelledby="tab-1" tabindex="0">
    <div class="panel-inner">
      <div id="recBanner" class="rec-banner"></div>
      <div class="grid2">
        <div class="card">
          <h2>La recomendación cambia si la demanda cae más de 17,8%</h2>
          <p class="sub">Saldo simulado total (millones USD) según variación proporcional de demanda. Costos fijos.</p>
          <div id="chartSens" class="chart"></div>
        </div>
        <div class="card">
          <h2>Solo 3 reemplazos explican el ahorro de US$ 773.223</h2>
          <p class="sub">Salen 3 películas de costo alto (&gt;US$ 213k) y entran 3 licencias de costo bajo (&lt;US$ 49k).</p>
          <div id="chartRepl" class="chart"></div>
        </div>
      </div>
      <div class="card">
        <h2>Comparación en los tres escenarios oficiales de demanda</h2>
        <p class="sub">Cifras exactas del optimizador MILP (20 licencias, tope US$ 8 M).</p>
        <div tabindex="0" role="region" aria-labelledby="cap-esc" class="table-wrapper">
          <table id="tblEscenarios"><caption id="cap-esc">Escenarios −30%, Base y +30% para Principal vs. Alternativa</caption></table>
        </div>
      </div>
    </div>
  </div>

  <!-- TAB 2 -->
  <div role="tabpanel" id="panel-2" aria-labelledby="tab-2" hidden>
    <div class="panel-inner">
      <div class="card">
        <h2>Duplicar exclusividad cuesta solo 2,7% del saldo; eliminar riesgo alto cuesta US$ 1,86 M</h2>
        <p class="sub">Cinco políticas óptimas exactas (MILP) que cumplen 20 ofertas y gasto ≤ US$ 8 M.</p>
        <div id="chartPol" class="chart-tall"></div>
      </div>
      <div class="card">
        <h2>Resumen comparativo de las 5 políticas comerciales</h2>
        <div tabindex="0" role="region" aria-labelledby="cap-pol" class="table-wrapper">
          <table id="tblPoliticas"><caption id="cap-pol">Trade-offs de gasto, saldo, ROI, exclusividad, riesgo y votos fuente</caption></table>
        </div>
      </div>
    </div>
  </div>

  <!-- TAB 3 -->
  <div role="tabpanel" id="panel-3" aria-labelledby="tab-3" hidden>
    <div class="panel-inner">
      <div class="card">
        <div class="filter-bar">
          <label for="polSelect"><strong>Inspeccionar cartera:</strong></label>
          <select id="polSelect"></select>
        </div>
        <div class="grid2">
          <div><div id="chartTerr" class="chart" style="height:290px"></div></div>
          <div><div id="chartRisk" class="chart" style="height:290px"></div></div>
        </div>
      </div>
      <div class="card">
        <h2>Listado completo de las 20 licencias seleccionadas</h2>
        <p class="sub">Los saldos y ROI se recalculan automáticamente según la demanda elegida arriba.</p>
        <div tabindex="0" role="region" aria-labelledby="cap-det" class="table-wrapper">
          <table id="tblDetalle"><caption id="cap-det">Detalle de las 20 ofertas de la cartera seleccionada</caption></table>
        </div>
      </div>
    </div>
  </div>

  <!-- TAB 4 -->
  <div role="tabpanel" id="panel-4" aria-labelledby="tab-4" hidden>
    <div class="panel-inner">
      <div class="card">
        <h2>Mapa interactivo de las 1.450 ofertas simuladas</h2>
        <p class="sub">Filtra por territorio, tipo, riesgo, exclusividad o búsqueda por título. Escalas logarítmicas solo visuales.</p>
        <div class="filter-bar">
          <select id="fTerr" aria-label="Filtrar por territorio"></select>
          <select id="fTipo" aria-label="Filtrar por tipo"></select>
          <select id="fRisk" aria-label="Filtrar por riesgo"></select>
          <input id="fSearch" type="search" placeholder="Buscar título u oferta_id..." aria-label="Buscar título u oferta">
          <label><input id="fExcl" type="checkbox"> Solo exclusivas</label>
          <label><input id="fPos" type="checkbox"> Solo saldo positivo</label>
          <span id="fCount" style="margin-left:auto;color:var(--muted);font-size:12.5px"></span>
        </div>
        <div id="chartMap" class="chart-tall"></div>
      </div>
      <div class="card">
        <h2>Auditoría de calidad, control de fan-out y verificación directa desde CSV</h2>
        <p class="sub" id="csvVerifyLine"></p>
        <div tabindex="0" role="region" aria-labelledby="cap-aud" class="table-wrapper">
          <table id="tblAuditoria"><caption id="cap-aud">Decisiones de integración, prevención de fan-out y alertas de calidad</caption></table>
        </div>
      </div>
    </div>
  </div>

  <footer>
    <strong>EFT Visualización de Datos (ADY1104) · Caso 4 (G04)</strong> · Equipo: <span id="footTeam"></span> · Fuente única de verdad: <code>src/g04_licenciamiento.py</code>. Versión autocontenida offline con Plotly.js.
  </footer>
</div>

<script>__PLOTLY_JS__</script>
<script>
const DATA = __DATA_JSON__;
const P = DATA.paleta;
const OF_BY_ID = Object.fromEntries(DATA.ofertas.map(o => [o.id, o]));
let currentDemandPct = 0;

function fnum(v, d=0){
  return Number(v).toLocaleString('es-CL', {minimumFractionDigits:d, maximumFractionDigits:d});
}
function fusd(v, d=0){
  const s = v < 0 ? '−' : '';
  return `${s}US$ ${fnum(Math.abs(v), d)}`;
}
function fusdM(v, d=2){
  const s = v < 0 ? '−' : '';
  return `${s}US$ ${fnum(Math.abs(v)/1e6, d)} M`;
}
function fpct(v, d=1){ return `${fnum(v*100, d)}%`; }

function summarize(ids, factor){
  const rows = ids.map(id => OF_BY_ID[id]);
  const gasto = rows.reduce((a,r)=>a+r.c, 0);
  const ingBase = rows.reduce((a,r)=>a+r.i, 0);
  const repBase = rows.reduce((a,r)=>a+r.rp, 0);
  const ingAj = ingBase * factor;
  const saldoAj = ingAj - gasto;
  const saldoBase = ingBase - gasto;
  const saldoBaja = ingBase * 0.7 - gasto;
  const saldoAlta = ingBase * 1.3 - gasto;
  return {
    gasto, ingBase, ingAj, saldoAj, saldoBase, saldoBaja, saldoAlta,
    roiAj: saldoAj / gasto,
    roiBase: saldoBase / gasto,
    costoRep: gasto / repBase,
    usoPresup: gasto / DATA.meta.presupuesto,
    disp: DATA.meta.presupuesto - gasto,
    excl: rows.filter(r=>r.ex===1).length,
    alto: rows.filter(r=>r.rg==='Alto').length,
    pel: rows.filter(r=>r.tp==='Película').length,
    ser: rows.filter(r=>r.tp==='Serie').length,
    sinVotos: rows.filter(r=>r.v===0).length,
    rows,
  };
}

function buildTable(el, headers, rows, numCols=[]){
  const cap = el.querySelector('caption');
  const capHtml = cap ? cap.outerHTML : '';
  const thead = `<thead><tr>${headers.map((h,i)=>`<th scope="col"${numCols.includes(i)?' class="num"':''}>${h}</th>`).join('')}</tr></thead>`;
  const tbody = `<tbody>${rows.map(r=>`<tr>${r.map((cell,i)=>{
    if(i===0) return `<th scope="row">${cell}</th>`;
    return `<td data-label="${headers[i]}"${numCols.includes(i)?' class="num"':''}>${cell}</td>`;
  }).join('')}</tr>`).join('')}</tbody>`;
  el.innerHTML = capHtml + thead + tbody;
}

const PLOT_CFG = {responsive:true, displaylogo:false, modeBarButtonsToRemove:['lasso2d','select2d']};
function baseLayout(extra={}){
  return Object.assign({
    margin:{l:58,r:20,t:24,b:44},
    paper_bgcolor:'#ffffff', plot_bgcolor:'#ffffff',
    font:{family:'system-ui,-apple-system,"Segoe UI",Roboto,sans-serif', size:12, color:P.tinta},
    legend:{orientation:'h', yanchor:'bottom', y:1.02, xanchor:'left', x:0},
    xaxis:{gridcolor:'#edf1f5', zeroline:false},
    yaxis:{gridcolor:'#edf1f5', zeroline:false},
  }, extra);
}

function renderKPIs(){
  const f = 1 + currentDemandPct/100;
  const kp = summarize(DATA.politicas['Principal'], f);
  const ka = summarize(DATA.politicas['Alternativa (−30%)'], f);
  const altWins = f < DATA.meta.factorQuiebre;
  const act = altWins ? ka : kp;
  const actName = altWins ? 'Alternativa (−30%)' : 'Principal';
  const othName = altWins ? 'Principal' : 'Alternativa (−30%)';
  const diff = Math.abs(kp.saldoAj - ka.saldoAj);
  const actColor = altWins ? P.alternativa : P.principal;
  const sign = currentDemandPct > 0 ? `+${currentDemandPct}%` : `${currentDemandPct}%`;

  document.getElementById('kpiGrid').innerHTML = `
    <div class="kpi" style="border-top:4px solid ${actColor}">
      <div class="k">Recomendación (${sign})</div>
      <div class="v" style="color:${actColor}">${actName}</div>
      <div class="s">+${fusd(diff,0)} vs. ${othName}</div>
    </div>
    <div class="kpi">
      <div class="k">Gasto comprometido</div>
      <div class="v">${fusd(act.gasto,0)}</div>
      <div class="s">${fpct(act.usoPresup)} del tope · sobran ${fusdM(act.disp,2)}</div>
    </div>
    <div class="kpi">
      <div class="k">Saldo simulado (${sign})</div>
      <div class="v">${fusd(act.saldoAj,0)}</div>
      <div class="s">ROI: ${fpct(act.roiAj)} · ${fusd(act.costoRep,2)}/repro base</div>
    </div>
    <div class="kpi">
      <div class="k">Ahorro caja Alternativa</div>
      <div class="v">${fusd(DATA.meta.ahorroAlt,0)}</div>
      <div class="s">17 ofertas comunes · cambian solo 3</div>
    </div>
    <div class="kpi">
      <div class="k">Perfil comercial activo</div>
      <div class="v">${act.excl} excl. · ${act.alto} alto</div>
      <div class="s">${act.pel} películas · ${act.ser} series · ${act.sinVotos} sin votos</div>
    </div>`;

  const banner = document.getElementById('recBanner');
  if(altWins){
    banner.style.background = 'var(--alt-soft)';
    banner.style.borderLeft = `5px solid ${P.alternativa}`;
    banner.innerHTML = `<strong>Decisión con demanda ${sign}:</strong> Activar la <strong>Cartera Alternativa (−30%)</strong>. Bajo −17,8% de demanda, sustituir 3 películas caras por 3 licencias de costo bajo ahorra <strong>${fusd(DATA.meta.ahorroAlt,0)}</strong> y aporta <strong>${fusd(diff,0)} más de saldo</strong>. <em>Alerta:</em> revisar la ausencia de votos fuente en <code>OFER_01251</code> (Little Daughters).`;
  } else {
    banner.style.background = 'var(--accent-soft)';
    banner.style.borderLeft = `5px solid ${P.principal}`;
    banner.innerHTML = `<strong>Decisión con demanda ${sign}:</strong> Contratar la <strong>Cartera Principal</strong> (gasto <strong>${fusd(kp.gasto,0)}</strong>; saldo <strong>${fusd(kp.saldoAj,0)}</strong>). Supera a la Alternativa por <strong>${fusd(diff,0)}</strong>; solo conviene cambiar si la demanda cae más de <strong>17,8%</strong> o si Compras prioriza ahorrar <strong>${fusd(DATA.meta.ahorroAlt,0)}</strong> de caja.`;
  }
}

function renderTab1(){
  const xs = [];
  for(let p=-30; p<=30; p+=5) xs.push(p);
  if(!xs.includes(DATA.meta.cambioQuiebrePct)) xs.push(DATA.meta.cambioQuiebrePct);
  xs.sort((a,b)=>a-b);

  const pIds = DATA.politicas['Principal'];
  const aIds = DATA.politicas['Alternativa (−30%)'];
  const yP = xs.map(p => summarize(pIds, 1+p/100).saldoAj/1e6);
  const yA = xs.map(p => summarize(aIds, 1+p/100).saldoAj/1e6);

  Plotly.react('chartSens', [
    {x:xs, y:yP, mode:'lines+markers', name:'Principal (US$ 1,92 M)', line:{color:P.principal, width:3}, marker:{size:6, symbol:'circle'}, hovertemplate:'Demanda %{x:+.1f}%<br>Principal: US$ %{y:.2f} M<extra></extra>'},
    {x:xs, y:yA, mode:'lines+markers', name:'Alternativa −30% (US$ 1,14 M)', line:{color:P.alternativa, width:3, dash:'dash'}, marker:{size:6, symbol:'square'}, hovertemplate:'Demanda %{x:+.1f}%<br>Alternativa: US$ %{y:.2f} M<extra></extra>'},
  ], baseLayout({
    xaxis:{title:'Variación de demanda (%)', tickvals:[-30, -17.8, 0, 30], ticktext:['−30%','−17,8%','Base','+30%'], range:[-33,33], gridcolor:'#edf1f5'},
    yaxis:{title:'Saldo simulado (US$ M)', gridcolor:'#edf1f5'},
    shapes:[
      {type:'rect', xref:'x', yref:'paper', x0:-33, x1:DATA.meta.cambioQuiebrePct, y0:0, y1:1, fillcolor:P.alternativa, opacity:0.07, line:{width:0}},
      {type:'line', xref:'x', yref:'paper', x0:DATA.meta.cambioQuiebrePct, x1:DATA.meta.cambioQuiebrePct, y0:0, y1:1, line:{color:P.tinta, dash:'dot', width:1.3}},
      {type:'line', xref:'x', yref:'paper', x0:currentDemandPct, x1:currentDemandPct, y0:0, y1:1, line:{color:currentDemandPct < DATA.meta.cambioQuiebrePct ? P.alternativa : P.principal, width:2}},
    ],
    annotations:[
      {x:DATA.meta.cambioQuiebrePct, y:0.06, yref:'paper', xanchor:'left', xshift:6, text:'Quiebre −17,8%', showarrow:false, font:{size:11, color:P.tinta}, bgcolor:'rgba(255,255,255,0.85)', borderpad:3},
    ],
  }), PLOT_CFG);

  // Reemplazos 3x3
  const camb = DATA.ofertas.filter(o => o.g==='solo_p' || o.g==='solo_a')
    .sort((a,b) => (a.g===b.g ? a.c - b.c : (a.g==='solo_p' ? 1 : -1)));
  const labels = camb.map(o => `${o.t} (${o.id})`);
  Plotly.react('chartRepl', [
    {y:labels, x:camb.map(o=>o.c/1000), type:'bar', orientation:'h', name:'Costo (miles USD)', marker:{color:camb.map(o=>o.g==='solo_p'?P.principal:P.alternativa)}, hovertemplate:'%{y}<br>Costo: US$ %{x:,.0f}k<extra></extra>'},
    {y:labels, x:camb.map(o=>(o.i*0.7-o.c)/1000), type:'bar', orientation:'h', name:'Saldo en −30% (miles USD)', marker:{color:P.positivo, opacity:0.85}, hovertemplate:'%{y}<br>Saldo −30%: US$ %{x:,.0f}k<extra></extra>'},
  ], baseLayout({
    barmode:'group', margin:{l:12,r:16,t:34,b:42},
    xaxis:{title:'Miles de USD (SIM)', gridcolor:'#edf1f5'},
    yaxis:{automargin:true, gridcolor:'transparent'},
  }), PLOT_CFG);

  // Tabla de escenarios oficiales
  const escRows = [];
  for(const [lbl, f] of [['Demanda −30%', 0.7], ['Demanda base', 1.0], ['Demanda +30%', 1.3]]){
    for(const nom of ['Principal', 'Alternativa (−30%)']){
      const s = summarize(DATA.politicas[nom], f);
      escRows.push([`${lbl} · ${nom}`, fusd(s.gasto,0), fusd(s.ingAj,1), fusd(s.saldoAj,1), fpct(s.roiAj,1)]);
    }
  }
  buildTable(document.getElementById('tblEscenarios'),
    ['Escenario y cartera', 'Costo fijo', 'Ingreso ajustado', 'Saldo simulado', 'ROI simulado'],
    escRows, [1,2,3,4]);
}

function renderTab2(){
  const names = Object.keys(DATA.politicas);
  const stats = names.map(n => ({name:n, ...summarize(DATA.politicas[n], 1 + currentDemandPct/100)}));
  Plotly.react('chartPol', [
    {y:names, x:stats.map(s=>s.saldoBase/1e6), type:'bar', orientation:'h', name:'Saldo base (US$ M)', marker:{color:P.principal}},
    {y:names, x:stats.map(s=>s.saldoBaja/1e6), type:'bar', orientation:'h', name:'Saldo −30% (US$ M)', marker:{color:P.alternativa}},
    {y:names, x:stats.map(s=>s.gasto/1e6), type:'bar', orientation:'h', name:'Costo total (US$ M)', marker:{color:P.neutro, opacity:0.78}},
  ], baseLayout({
    barmode:'group', margin:{l:210,r:20,t:28,b:44},
    xaxis:{title:'Millones de USD (SIM)', gridcolor:'#edf1f5'},
    yaxis:{autorange:'reversed', gridcolor:'transparent'},
  }), PLOT_CFG);

  const rows = stats.map(s => [
    s.name, fusd(s.gasto,0), fusd(s.saldoBase,0), fusd(s.saldoBaja,1),
    fpct(s.roiBase,1), s.excl, s.alto, s.sinVotos,
  ]);
  buildTable(document.getElementById('tblPoliticas'),
    ['Política óptima (20 licencias)', 'Gasto', 'Saldo base', 'Saldo −30%', 'ROI base', 'Exclusivas', 'Riesgo alto', '0 votos'],
    rows, [1,2,3,4,5,6,7]);
}

function renderTab3(){
  const polName = document.getElementById('polSelect').value;
  const f = 1 + currentDemandPct/100;
  const sign = currentDemandPct > 0 ? `+${currentDemandPct}%` : `${currentDemandPct}%`;
  const rows = DATA.politicas[polName].map(id => OF_BY_ID[id])
    .sort((a,b) => (b.i*f - b.c) - (a.i*f - a.c));

  const tCounts = {};
  rows.forEach(r => tCounts[r.tr] = (tCounts[r.tr]||0)+1);
  const tEntries = Object.entries(tCounts).sort((a,b)=>b[1]-a[1]);
  Plotly.react('chartTerr', [{
    y:tEntries.map(e=>e[0]), x:tEntries.map(e=>e[1]), type:'bar', orientation:'h',
    marker:{color:P.principal}, text:tEntries.map(e=>e[1]), textposition:'outside',
  }], baseLayout({
    title:{text:'Distribución por territorio contractual', font:{size:13}},
    margin:{l:120,r:30,t:36,b:36},
    xaxis:{title:'Licencias', range:[0,12]}, yaxis:{autorange:'reversed'},
  }), PLOT_CFG);

  const rOrder = ['Bajo','Medio','Alto'];
  const rVals = rOrder.map(k => rows.filter(r=>r.rg===k).length);
  Plotly.react('chartRisk', [{
    x:rOrder, y:rVals, type:'bar',
    marker:{color:[P.positivo, P.neutro, P.riesgo]}, text:rVals, textposition:'outside',
  }], baseLayout({
    title:{text:'Riesgo de renovación (20 ofertas)', font:{size:13}},
    margin:{l:45,r:16,t:36,b:36},
    yaxis:{title:'Licencias', range:[0,13]},
  }), PLOT_CFG);

  const tblRows = rows.map(r => {
    const sal = r.i*f - r.c;
    const roi = sal / r.c;
    const riskCls = r.rg==='Alto' ? 'b-alto' : (r.rg==='Medio' ? 'b-medio' : 'b-bajo');
    const votosHtml = r.v===0 ? '<span class="badge b-warn">0 votos</span>' : fnum(r.v,0);
    return [
      `${r.id} · ${r.t}`, r.tp, r.tr, `${r.pl} m`,
      r.ex ? '<span class="badge b-si">Sí</span>' : 'No',
      `<span class="badge ${riskCls}">${r.rg}</span>`,
      votosHtml, fusd(r.c,0), fusd(r.i,0), fusd(sal,0), fpct(roi,1),
    ];
  });
  buildTable(document.getElementById('tblDetalle'),
    ['Oferta y título', 'Tipo', 'Territorio', 'Plazo', 'Exclusiva', 'Riesgo', 'Votos', 'Costo', 'Ingreso base', `Saldo (${sign})`, `ROI (${sign})`],
    tblRows, [7,8,9,10]);
}

function renderTab4(){
  const f = 1 + currentDemandPct/100;
  const fTerr = document.getElementById('fTerr').value;
  const fTipo = document.getElementById('fTipo').value;
  const fRisk = document.getElementById('fRisk').value;
  const q = document.getElementById('fSearch').value.trim().toLowerCase();
  const onlyEx = document.getElementById('fExcl').checked;
  const onlyPos = document.getElementById('fPos').checked;

  const sub = DATA.ofertas.filter(o => {
    if(fTerr !== 'ALL' && o.tr !== fTerr) return false;
    if(fTipo !== 'ALL' && o.tp !== fTipo) return false;
    if(fRisk !== 'ALL' && o.rg !== fRisk) return false;
    if(onlyEx && o.ex !== 1) return false;
    if(onlyPos && (o.i*f - o.c) <= 0) return false;
    if(q && !o.t.toLowerCase().includes(q) && !o.id.toLowerCase().includes(q)) return false;
    return true;
  });
  const nPos = sub.filter(o => (o.i*f - o.c) > 0).length;
  document.getElementById('fCount').textContent = `${fnum(sub.length)} de 1.450 ofertas (${fnum(nPos)} rentables)`;

  const groups = [
    {key:'neg', name:'Saldo ≤ 0', color:P.neutro, sym:'circle', size:5, op:0.28, items:sub.filter(o=>o.g==='resto' && (o.i*f-o.c)<=0)},
    {key:'pos', name:'Otras rentables', color:P.positivo, sym:'circle', size:6, op:0.48, items:sub.filter(o=>o.g==='resto' && (o.i*f-o.c)>0)},
    {key:'comun', name:'En ambas carteras (17)', color:P.principal, sym:'circle', size:10, op:0.95, items:sub.filter(o=>o.g==='comun')},
    {key:'solo_p', name:'Solo Principal (3)', color:P.principal, sym:'triangle-up', size:12, op:1, items:sub.filter(o=>o.g==='solo_p')},
    {key:'solo_a', name:'Solo Alternativa −30% (3)', color:P.alternativa, sym:'square', size:11, op:1, items:sub.filter(o=>o.g==='solo_a')},
  ];
  const traces = groups.filter(g=>g.items.length>0).map(g => ({
    x: g.items.map(o=>o.c),
    y: g.items.map(o=>o.i*f),
    mode:'markers',
    name:`${g.name} (${g.items.length})`,
    marker:{color:g.color, symbol:g.sym, size:g.size, opacity:g.op, line:{width:0.6, color:'#ffffff'}},
    text: g.items.map(o=>`<b>${o.t}</b> (${o.id})<br>${o.tp} · ${o.tr} · Riesgo ${o.rg}<br>Costo: ${fusd(o.c,0)} · Ingreso: ${fusd(o.i*f,0)}<br>Saldo: ${fusd(o.i*f-o.c,0)} · Votos: ${fnum(o.v,0)}`),
    hovertemplate:'%{text}<extra></extra>',
  }));
  traces.push({
    x:[3500, 3000000], y:[3500, 3000000], mode:'lines', name:'Equilibrio (ingreso = costo)',
    line:{color:P.tinta, dash:'dash', width:1.2}, hoverinfo:'skip',
  });
  Plotly.react('chartMap', traces, baseLayout({
    xaxis:{title:'Costo total de licencia (USD, log)', type:'log', gridcolor:'#edf1f5'},
    yaxis:{title:'Ingreso proyectado ajustado (USD, log)', type:'log', gridcolor:'#edf1f5'},
    margin:{l:66,r:20,t:28,b:46},
  }), PLOT_CFG);
}

function initStatic(){
  document.getElementById('footTeam').textContent = DATA.meta.integrantes.join(' · ');
  const v = DATA.meta.verificacionCsv;
  const va = DATA.meta.verificacionCsvAlt;
  document.getElementById('csvVerifyLine').innerHTML =
    `<strong>Prueba de defensa (CSV crudo sin unir catálogo):</strong> Principal (${v.cantidad} ofertas) = <strong>${fusd(v.gasto_usd,0)}</strong> · Alternativa (${va.cantidad} ofertas) = <strong>${fusd(va.gasto_usd,0)}</strong> (ambas muy por debajo del tope de US$ 8 M).`;

  const polSel = document.getElementById('polSelect');
  Object.keys(DATA.politicas).forEach(k => {
    const opt = document.createElement('option');
    opt.value = k; opt.textContent = k;
    polSel.appendChild(opt);
  });
  polSel.addEventListener('change', renderTab3);

  const terrs = [...new Set(DATA.ofertas.map(o=>o.tr))].sort();
  document.getElementById('fTerr').innerHTML = '<option value="ALL">Todos los territorios</option>' + terrs.map(t=>`<option value="${t}">${t}</option>`).join('');
  document.getElementById('fTipo').innerHTML = '<option value="ALL">Películas y Series</option><option value="Película">Película</option><option value="Serie">Serie</option>';
  document.getElementById('fRisk').innerHTML = '<option value="ALL">Todos los riesgos</option><option value="Bajo">Riesgo Bajo</option><option value="Medio">Riesgo Medio</option><option value="Alto">Riesgo Alto</option>';

  ['fTerr','fTipo','fRisk','fSearch','fExcl','fPos'].forEach(id => {
    document.getElementById(id).addEventListener('input', renderTab4);
    document.getElementById(id).addEventListener('change', renderTab4);
  });

  buildTable(document.getElementById('tblAuditoria'),
    ['Dimensión auditada', 'Hallazgo cuantificado', 'Efecto o riesgo', 'Decisión tomada'],
    DATA.auditoria.map(a => [a.Dimension, a.Hallazgo, a.Efecto_o_riesgo, a.Decision_tomada]));

  // Accessible tabs with keyboard support (ArrowLeft/Right, Home/End)
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const panels = tabs.map((_, i) => document.getElementById(`panel-${i+1}`));
  function selectTab(idx, moveFocus=false){
    tabs.forEach((t, i) => {
      const active = i === idx;
      t.setAttribute('aria-selected', String(active));
      t.tabIndex = active ? 0 : -1;
      panels[i].hidden = !active;
      if(active){
        panels[i].setAttribute('tabindex', '0');
        t.scrollIntoView({block:'nearest', inline:'nearest'});
      } else {
        panels[i].removeAttribute('tabindex');
      }
    });
    if(moveFocus) tabs[idx].focus();
    renderActiveTab(idx);
  }
  tabs.forEach((t, i) => {
    t.tabIndex = i === 0 ? 0 : -1;
    t.addEventListener('click', () => selectTab(i));
    t.addEventListener('keydown', e => {
      if(e.key === 'ArrowRight'){ e.preventDefault(); selectTab((i+1)%tabs.length, true); }
      else if(e.key === 'ArrowLeft'){ e.preventDefault(); selectTab((i-1+tabs.length)%tabs.length, true); }
      else if(e.key === 'Home'){ e.preventDefault(); selectTab(0, true); }
      else if(e.key === 'End'){ e.preventDefault(); selectTab(tabs.length-1, true); }
    });
  });

  function setDemand(val){
    currentDemandPct = Number(val);
    const slider = document.getElementById('demandSlider');
    slider.value = currentDemandPct;
    document.getElementById('demandOut').textContent = (currentDemandPct>0?'+':'') + currentDemandPct + '%';
    document.querySelectorAll('.presets .btn').forEach(b => b.classList.toggle('active', Number(b.dataset.demand)===currentDemandPct));
    renderKPIs();
    const activeIdx = tabs.findIndex(t => t.getAttribute('aria-selected')==='true');
    renderActiveTab(activeIdx);
  }
  document.getElementById('demandSlider').addEventListener('input', e => setDemand(e.target.value));
  document.querySelectorAll('.presets .btn').forEach(b => b.addEventListener('click', () => setDemand(b.dataset.demand)));
}

function renderActiveTab(idx){
  if(idx===0) renderTab1();
  else if(idx===1) renderTab2();
  else if(idx===2) renderTab3();
  else if(idx===3) renderTab4();
}

initStatic();
renderKPIs();
renderTab1();
</script>
</body>
</html>
"""


def main() -> None:
    payload = build_payload()
    plotly_js = PLOTLY_JS.read_text(encoding="utf-8")
    html = TEMPLATE.replace("__PLOTLY_JS__", plotly_js).replace(
        "__DATA_JSON__", json.dumps(payload, ensure_ascii=False)
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    mb = OUT.stat().st_size / (1024 * 1024)
    print(f"Generado {OUT.relative_to(ROOT)} ({mb:.2f} MB)")


if __name__ == "__main__":
    main()
