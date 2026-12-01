# Mapa de desarrollo · EFT de Visualización de Datos

**Estado al 1 de diciembre de 2026.** El proyecto corresponde al **caso 4, Adquisiciones y Licenciamiento (G04)**. Ya están construidos y validados el módulo compartido (`src/`), las tablas procesadas (`data/processed/`), el cuaderno enriquecido (`notebooks/G04_licenciamiento_catalogo.ipynb`), las figuras ejecutivas (`images/`) y el dashboard interactivo en dos versiones (`dashboard/app.py` en Streamlit + `dashboard/G04_Dashboard.html` autocontenido). Los próximos entregables son el informe PDF, la presentación ejecutiva y la preparación de la defensa individual.

## Qué estamos resolviendo

Compras y Dirección Comercial deben decidir **qué 20 ofertas de licencia contratar entre 1.450 ofertas ficticias**, con un gasto máximo total de **US$8 millones**. El caso pide comparar un portafolio alternativo y probar **−30% y +30% de demanda**. La entrega está fijada para el **miércoles 2 de diciembre de 2026** y la presentación con defensa individual para el **jueves 3 de diciembre de 2026**. [Pauta de la evaluación](./Pauta.md) · [Brief G04](./G04_LICENCIAMIENTO_CATALOGO/BRIEF_G04.pdf)

El cuaderno usa un **tono exploratorio con voz de bitácora**. Cada bloque plantea una pregunta, muestra el código y explica en palabras sencillas qué significa el resultado. Mantén ese orden para que el grupo pueda repetir los cálculos y defenderlos con sus propias palabras.

## Qué está hecho

El [cuaderno G04](./G04_licenciamiento_catalogo.ipynb) está ejecutado y conserva sus tablas y gráficos. Ábrelo con Jupyter desde la raíz si necesitas reproducirlos. Usa Python con `pandas`, `numpy`, `scipy` y `matplotlib`.

1. **Cargamos y unimos los datos.** Se validaron 1.450 ofertas únicas con coincidencia en el catálogo por `contenido_id`. La unión mantiene una fila por oferta. Las tablas puente de género y país pueden tener varias filas por título. Úsalas a su nivel de detalle si se incorporan a un filtro o visualización.
2. **Definimos el saldo simulado.** Es el ingreso atribuible proyectado de cada licencia menos su costo total. Como supuesto provisional, el modelo toma ambos importes como comparables. La fuente no especifica el período del ingreso. Confirmar ese período es importante antes de interpretar la cifra como resultado económico de un contrato.
3. **Seleccionamos las licencias.** El cuaderno usa optimización binaria (`scipy.optimize.milp`) para maximizar el saldo total, con exactamente 20 ofertas y gasto de hasta US$8 millones. El presupuesto funciona como tope. Se revisan por separado la exclusividad, los territorios, el plazo y el riesgo de renovación.
4. **Probamos la demanda.** Para simular −30% y +30% multiplicamos los ingresos y las reproducciones por 0,7 y 1,3, respectivamente. Los costos se mantienen fijos. El cuaderno evalúa ambas selecciones en los tres escenarios y vuelve a optimizar para comprobar si cambiar las ofertas mejora el resultado. La alternativa es la selección óptima del escenario −30%.

### Resultados verificados

| Selección | Ofertas | Costo total | Saldo con demanda −30% | Saldo con demanda base | Saldo con demanda +30% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Principal | 20 | US$1.917.503 | US$5.837.961,50 | US$9.161.732 | US$12.485.502,50 |
| Alternativa para menor demanda | 20 | US$1.144.280 | US$5.952.719 | US$8.994.290 | US$12.035.861 |

Con demanda base o +30%, la principal maximiza el saldo. Si la demanda cae 30%, la alternativa deja **US$114.757,50 más de saldo** que mantener la principal y cuesta **US$773.223 menos**. Comparten 17 ofertas. La principal deja US$6.082.497 disponibles del presupuesto. Estos montos son simulados.

Para consultar el detalle, ve a la **sección 5** del cuaderno para costo, exclusividad y territorio, **sección 6** para sensibilidad, **sección 7** para las dos listas completas y las tres ofertas que se reemplazan, y **sección 8** para reproducir el gasto directamente desde el CSV. [Cuaderno G04](./G04_licenciamiento_catalogo.ipynb)

## Dónde consultar cada cosa

| Necesidad | Fuente |
| --- | --- |
| Revisar fechas, etapas, requisitos y entregables de la evaluación | [Pauta.md](./Pauta.md) |
| Ver la decisión exacta del caso, su audiencia y qué se pide en defensa | [BRIEF_G04.pdf](./G04_LICENCIAMIENTO_CATALOGO/BRIEF_G04.pdf) |
| Consultar alcance de la entrega y reglas para interpretar los datos simulados | [GUIA_EFT_ESTUDIANTES.pdf](./BASE_COMUN/GUIA_EFT_ESTUDIANTES.pdf) |
| Recuperar ofertas, costos, ingresos simulados, territorios, plazos, exclusividad y riesgo | [ofertas_licenciamiento_simuladas.csv](./G04_LICENCIAMIENTO_CATALOGO/ofertas_licenciamiento_simuladas.csv) |
| Consultar título y metadatos por `contenido_id`. El catálogo tiene 32.471 filas, incluidas 480 de proyectos ficticios de cortometraje | [catalogo_audiovisual_2_0.csv](./BASE_COMUN/catalogo_audiovisual_2_0.csv) |
| Consultar escenarios mensuales por plan para Chile, México y Brasil | [planes_suscripcion_escenario.csv](./G04_LICENCIAMIENTO_CATALOGO/planes_suscripcion_escenario.csv) |
| Ver definiciones y procedencia. En `BASE_COMUN/` también están las tablas de país, género e idioma y los costos estimados de series | [DICCIONARIO_CAMPOS.csv](./BASE_COMUN/DICCIONARIO_CAMPOS.csv) |
| Consultar conceptos, presentaciones y ejemplos de clase por página o celda | [Resumen de la asignatura](./Resumen/resumen-asignatura.md) |

**Decisión sobre los planes.** Se usan como contexto de mercado. Las ofertas tienen territorios contractuales y los planes tienen países. Chile es la única etiqueta que coincide literalmente. Incorporar ingresos de planes al cálculo por licencia requeriría una equivalencia territorial y un método de atribución.

## Cómo continuar

1. **Dashboard y módulo compartido (completado).** Se consolidó `src/g04_licenciamiento.py` como fuente única de verdad, `notebooks/G04_licenciamiento_catalogo.ipynb` (con auditoría de fan-out, punto de quiebre en −17,8% y escenarios de política comercial), las 6 figuras PNG en `images/`, el tablero `dashboard/app.py` (Streamlit + simulador MILP en vivo) y `dashboard/G04_Dashboard.html` (versión offline).
2. **Redactar el informe integrador en PDF** y **preparar la presentación ejecutiva**. Usar la misma evidencia de `src/g04_licenciamiento.py`, las figuras de `images/` y las capturas del dashboard. La guía orienta un informe de **6 a 10 páginas** y una presentación de **hasta 8 diapositivas**. Explicar el problema, cómo se tomó la decisión, las dos opciones, los trade-offs comerciales y las limitaciones del cálculo.
3. **Cerrar entrega y practicar la defensa individual.** Ejecutar `python src/validar_consistencia.py` para comprobar que las cifras coincidan en todos los productos. Para la defensa, practicar cómo obtener el gasto desde el CSV, explicar la unión por `contenido_id` (y el efecto del fan-out evitado) y mostrar por qué una caída de demanda superior a 17,8% cambia la recomendación. [Guía de la EFT](./BASE_COMUN/GUIA_EFT_ESTUDIANTES.pdf)

El informe PDF y la presentación ejecutiva están **pendientes** en `reports/`. Si necesitas ajustar un supuesto, edita `src/g04_licenciamiento.py` y vuelve a ejecutar el flujo completo para actualizar cifras, figuras y dashboard.
