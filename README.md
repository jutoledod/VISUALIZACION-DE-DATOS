# EFT Visualización de Datos (ADY1104) · Caso 4 (G04): Adquisición y Licenciamiento

Solución analítica y de visualización interactiva para **Compras y Dirección Comercial**, enfocada en seleccionar **20 licencias audiovisuales** entre **1.450 ofertas simuladas** respetando un tope presupuestario de **US$ 8 millones**, contrastando un portafolio alternativo y evaluando sensibilidad a demanda (**±30%**) y restricciones comerciales.

## Integrantes

- Álvaro Uribe
- Nicolás Hölck
- Juan Toledo
- Benjamin Martinez

## Hallazgos y decisión clave

Todas las cifras provienen de [`src/g04_licenciamiento.py`](src/g04_licenciamiento.py) como **fuente única de verdad** (optimización binaria exacta con `scipy.optimize.milp`, `mip_rel_gap = 0.0`):

| Cartera (20 licencias) | Gasto total | Saldo −30% | Saldo base | Saldo +30% | ROI base | Exclusivas | Riesgo alto | 0 votos |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Principal** *(Base y +30%)* | **US$ 1.917.503** | US$ 5.837.961,50 | **US$ 9.161.732** | **US$ 12.485.502,50** | 477,8% | 3 | 5 | 0 |
| **Alternativa (−30%)** | **US$ 1.144.280** | **US$ 5.952.719,00** | US$ 8.994.290 | US$ 12.035.861,00 | 786,0% | 3 | 5 | 1 |
| **Mín. 6 exclusivas (base)** | US$ 1.682.136 | US$ 5.736.601,20 | US$ 8.916.060 | US$ 12.095.518,80 | 530,0% | **6** | 5 | 0 |
| **Sin riesgo alto (base)** | US$ 2.075.399 | US$ 4.486.957,50 | US$ 7.299.396 | US$ 10.111.834,50 | 351,7% | 4 | **0** | 1 |

- **Cruce entre las dos carteras fijas.** Sus saldos se igualan con una caída de demanda de aproximadamente **17,8%** (factor `0,822`). En el escenario oficial de −30%, la **Alternativa** mejora el saldo frente a la **Principal** y ahorra **US$ 773.223** de caja cambiando solo **3 ofertas** (`OFER_00101`, `OFER_00737`, `OFER_01226` salen; entran `OFER_00261`, `OFER_00967`, `OFER_01251`).
- **Trade-offs comerciales:** duplicar exclusividad (de 3 a ≥ 6) sacrifica apenas **2,7% del saldo base** y baja el gasto a US$ 1,68 M; prohibir riesgo `Alto` cuesta **US$ 1,86 M** de saldo.
- **Trazabilidad:** costos, ingresos atribuibles y reproducciones son **escenarios simulados (`SIM`)**; los metadatos del catálogo son de un archivo fuente no verificado y **no acreditan disponibilidad en Netflix ni en otra plataforma real**.

## Estructura del proyecto

- **Entrega:** [informe integrador](./entrega/Informe_Integrador_G04.pdf), [presentación ejecutiva](<./entrega/Audiovisual 2.0 - Presentación Ejecutiva Examen.pptx>) y [dashboard interactivo](./dashboard/G04_Dashboard.html).
- **Defensa:** [guion en Markdown para los cuatro integrantes](./defensa/Guion_Defensa_EFT_G04_4_Participantes.md).
- **Análisis:** [cuaderno actualizado](./notebooks/G04_licenciamiento_catalogo.ipynb) y [mapa de desarrollo](<./mapa de desarrollo.md>).

```text
VISUALIZACION-DE-DATOS/
├── README.md
├── Pauta.md
├── mapa de desarrollo.md
├── requirements.txt
├── .streamlit/config.toml
├── BASE_COMUN/                             # Catálogo 2.0, tablas puente, dimensiones y guía EFT
├── G04_LICENCIAMIENTO_CATALOGO/            # 1.450 ofertas simuladas, planes y brief G04
├── data/processed/                         # Tablas limpias y carteras exportadas (CSV)
├── src/
│   ├── g04_licenciamiento.py               # Fuente única de verdad (limpieza, auditoría, MILP)
│   ├── generar_figuras.py                  # Genera 6 figuras ejecutivas PNG en images/
│   ├── generar_dashboard_html.py           # Genera dashboard/G04_Dashboard.html (offline)
│   ├── capturar_dashboard.py               # Capturas visuales con Playwright
│   └── validar_consistencia.py             # Verifica coherencia entre CSV, notebook y dashboard
├── notebooks/
│   ├── G04_licenciamiento_catalogo.ipynb   # Análisis reproducible completo con salidas guardadas
│   └── historico/                         # Primera versión del cuaderno
├── dashboard/
│   ├── app.py                              # Dashboard interactivo Streamlit + Plotly (con MILP en vivo)
│   └── G04_Dashboard.html                  # Versión autocontenida (abrir con doble clic sin Python)
├── images/                                 # Figuras ejecutivas PNG y capturas del dashboard
├── Resumen/                                # Materiales y resumen de la asignatura
├── entrega/                                # Informe integrador y presentación ejecutiva
└── defensa/                                # Guion para practicar la defensa
```

## Cómo ejecutar

Desde la raíz del repositorio:

```bash
# 1. Exportar tablas limpias y validar cálculos
python src/g04_licenciamiento.py

# 2. Generar figuras ejecutivas PNG
python src/generar_figuras.py

# 3. Ejecutar el dashboard interactivo en Streamlit (incluye simulador MILP en vivo)
streamlit run dashboard/app.py

# 4. Regenerar la versión HTML autocontenida (no requiere Python ni internet para abrir)
python src/generar_dashboard_html.py

# 5. Validar consistencia numérica end-to-end
python src/validar_consistencia.py
```

Para abrir el dashboard sin instalar nada, haz doble clic en [`dashboard/G04_Dashboard.html`](dashboard/G04_Dashboard.html).
