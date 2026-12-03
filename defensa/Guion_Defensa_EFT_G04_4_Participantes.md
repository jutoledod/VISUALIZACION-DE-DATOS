# Guion de defensa · Caso G04

Somos un equipo de consultores que presenta una recomendación al **comité de Compras y Dirección Comercial**. Queremos explicar qué 20 licencias contrataríamos, cuánto costarían y en qué caso cambiaríamos la selección.

## Reparto de la presentación

| Ronda | Diapositivas | Orden |
| --- | --- | --- |
| 1 | 1 a 4 | Álvaro Uribe → Nicolás Hölck → Juan Toledo → Benjamin Martinez |
| 2 | 5 a 8 | Álvaro Uribe → Nicolás Hölck → Juan Toledo → Benjamin Martinez |

La indicación **En pantalla** sirve para saber qué mostrar. El texto entre comillas es lo que cada integrante puede decir. [Presentación ejecutiva](<../entrega/Audiovisual 2.0 - Presentación Ejecutiva Examen.pptx>)

## Ronda 1 · El problema y los datos

### Diapositiva 1 · Álvaro Uribe · Qué decisión debe tomar la empresa

**En pantalla.** Mostrar la portada y presentar al equipo.

> Buenos días. Somos Álvaro Uribe, Nicolás Hölck, Juan Toledo y Benjamin Martinez. Hoy les presentamos nuestra recomendación para el catálogo audiovisual.
>
> La empresa tiene 1.450 ofertas para comprar el derecho a mostrar películas o series. Nuestra tarea fue elegir 20 sin superar los 8 millones de dólares. También preparamos una segunda selección por si baja la demanda. Nicolás les mostrará de dónde sacamos la información.

### Diapositiva 2 · Nicolás Hölck · De dónde vienen los datos

**En pantalla.** Señalar el tamaño del catálogo y el campo `contenido_id`.

> La base común tiene 32.471 registros, entre películas, series y proyectos ficticios de cortometraje. En otro archivo vienen las 1.450 ofertas, con sus costos y condiciones.
>
> Usamos el código de cada título para encontrarlo en el catálogo. Encontramos un título para cada oferta y mantuvimos una fila por oferta. Eso importa porque, si una película aparece en dos géneros y sumamos sus filas, podríamos contar su costo dos veces. Juan les mostrará qué tan seguros podemos estar de los datos.

### Diapositiva 3 · Juan Toledo · Qué datos son originales y cuáles son estimados

**En pantalla.** Mostrar la tabla y señalar un ejemplo de cada tipo de dato.

> En la tabla distinguimos cómo se obtuvo cada dato. El título y los votos vienen del catálogo. Los géneros y los idiomas se ordenaron para poder consultarlos. La duración de algunos episodios y los costos de una primera temporada son estimaciones.
>
> Para recomendar las licencias usamos los costos, ingresos y reproducciones simulados de las ofertas del caso. Por ejemplo, 199 títulos de las ofertas tienen cero votos registrados. Eso indica que el archivo carece de votaciones para esos títulos. Benjamin explicará qué podemos concluir con esta información.

### Diapositiva 4 · Benjamin Martinez · Qué podemos concluir con esos datos

**En pantalla.** Recorrer los cuatro recuadros de la lámina.

> El catálogo nos sirve para identificar títulos. Para saber si están disponibles hoy en una plataforma o si podemos mostrarlos en un país, tendríamos que confirmar los derechos por separado. Lo mismo pasa con el doblaje, que hay que verificar aunque conozcamos el idioma original.
>
> Cuando falta un presupuesto, lo dejamos como dato desconocido. Y como trabajamos con una muestra, las cantidades describen los títulos que recibimos. Con esos límites claros, Álvaro les mostrará cómo elegimos las 20 licencias.

## Ronda 2 · La recomendación y cómo defenderla

### Diapositiva 5 · Álvaro Uribe · Cómo elegimos las 20 licencias

**En pantalla.** Señalar el tope de US$8 millones y el costo de cada selección.

> Para comparar las ofertas, restamos el costo de cada licencia a lo que se estima que generaría. A lo que queda le llamamos saldo simulado. Con ese cálculo, un programa buscó la combinación de 20 licencias que dejaba el mayor saldo dentro del presupuesto.
>
> Con la demanda base, recomendamos la selección principal, que cuesta 1.917.503 dólares. La alternativa para una demanda 30% menor cuesta 1.144.280 dólares. Las dos tienen 20 licencias y comparten 17. Nicolás les mostrará por qué la principal usa solo una parte del presupuesto.

### Diapositiva 6 · Nicolás Hölck · Cuánto gastamos y qué muestra el dashboard

**En pantalla.** Señalar un punto sobre la diagonal y luego el gasto de la cartera principal. Abrir el [dashboard](../dashboard/G04_Dashboard.html) en demanda base si van a mostrarlo en vivo.

> Cada punto del gráfico representa una oferta. Abajo leemos su costo y al lado, su ingreso estimado. Los puntos sobre la línea son ofertas que dejan un saldo positivo. Hay 396 de las 1.450 en esa situación.
>
> Las 20 que recomendamos usan el 24% del presupuesto y dejan un saldo simulado de 9.161.732 dólares. Quedan 6.082.497 dólares disponibles. El objetivo era elegir las 20 que más saldo dejan. En el tablero pueden ver qué títulos entran y cuánto cuesta cada uno. Juan les mostrará qué pasa si cambia la demanda.

### Diapositiva 7 · Juan Toledo · Cuándo cambiaríamos de selección

**En pantalla.** Comparar −30%, base y +30%. Si el dashboard está abierto, mostrar −30% y señalar las tres ofertas que se reemplazan.

> Probamos que la demanda baje o suba un 30%. En el cálculo, el ingreso estimado cambia en esa proporción y el costo de las licencias queda fijo.
>
> Con la demanda base, o si sube un 30%, recomendamos la selección principal. Si cae un 30%, la alternativa deja cerca de 115 mil dólares más de saldo que mantener la principal en ese escenario. Para lograrlo cambiamos solo tres licencias. Las dos selecciones dan el mismo saldo si la demanda cae cerca de un 17,8%. Benjamin cerrará con lo que le recomendamos hacer al comité.

### Diapositiva 8 · Benjamin Martinez · Qué recomendamos hacer

**En pantalla.** Volver a la presentación y cerrar mirando al comité.

> Nuestra recomendación al comité es avanzar con la selección principal de 20 licencias, que cuesta cerca de 1,92 millones de dólares. Si las proyecciones apuntan a una caída de demanda del 30%, proponemos la alternativa con los tres cambios que acabamos de mostrar.
>
> Antes de firmar, confirmaríamos qué período cubre el ingreso estimado, dónde se puede mostrar cada título y qué condiciones tienen las cinco licencias de riesgo alto para renovar. Con esas verificaciones, Compras puede decidir con más información. Muchas gracias. Quedamos atentos a sus preguntas.

## Apoyo para las preguntas individuales

Los cuatro integrantes deben poder explicar la recomendación completa y repetir un cálculo del dashboard con los archivos originales. [Pauta](../Pauta.md#presentación-y-defensa-individual) · [Brief G04](../G04_LICENCIAMIENTO_CATALOGO/BRIEF_G04.pdf) · [Cuaderno actualizado](../notebooks/G04_licenciamiento_catalogo.ipynb)

### Cifras para tener a mano

| Dato | Selección principal | Alternativa para −30% |
| --- | ---: | ---: |
| Licencias | 20 (11 películas y 9 series) | 20 (10 películas y 10 series) |
| Costo de las licencias | US$1.917.503 | US$1.144.280 |
| Presupuesto disponible | US$6.082.497 | US$6.855.720 |
| Ingreso simulado con demanda base | US$11.079.235 | US$10.138.570 |
| Saldo simulado con demanda base | US$9.161.732 | US$8.994.290 |
| Saldo simulado con demanda −30% | US$5.837.961,50 | US$5.952.719 |
| Saldo simulado con demanda +30% | US$12.485.502,50 | US$12.035.861 |
| Licencias exclusivas | 3 | 3 |
| Licencias con riesgo alto de renovación | 5 | 5 |

**Qué cambia con −30%.** Salen *Holmes & Watson*, *The Hunter’s Prayer* y *The Big Year*. Entran *Tsurune*, *Riphagen the Untouchable* y *Little Daughters*. Se mantienen 17 licencias y el costo baja **US$773.223**. En ese escenario, la alternativa deja **US$114.757,50 más de saldo**. [Comparación de las dos selecciones](../data/processed/comparacion_escenarios.csv) · [Las seis ofertas que cambian](../data/processed/cambios_principal_vs_alternativa.csv)

### Preguntas posibles y respuestas sencillas

**¿Por qué se podían contar dos veces algunas ofertas?** Un título puede tener varios géneros o países. Si hacemos una fila por cada género, las 1.450 ofertas pasan a 3.079 filas. Una misma licencia aparecería varias veces en la suma. La tabla de costos conserva una fila por oferta.

**¿Por qué gastan solo US$1,92 millones si tenían US$8 millones?** Los 8 millones eran el máximo. Las 20 elegidas son las que dejan más saldo en el escenario base y juntas cuestan cerca de 1,92 millones.

**¿Qué significa la caída del 17,8%?** En ese punto, las dos selecciones que comparamos dejan el mismo saldo. Si el comité quiere evaluar otra caída de demanda o agregar condiciones, se puede volver a buscar una combinación en el simulador.

**¿Cambiaría la selección si Compras exige más exclusividad o menos riesgo?** Sí. Si pedimos al menos seis licencias exclusivas, el saldo base baja unos US$246 mil frente a la principal. Si excluimos todas las de riesgo alto, baja unos US$1,86 millones. Eso permite al comité decidir cuánto saldo acepta perder por esas condiciones. [Escenarios comerciales](../data/processed/resumen_politicas.csv)

**¿Qué harían si Compras pide reemplazar el título sin votos en la alternativa?** Se puede repetir la selección excluyendo ofertas sin votos registrados. En la caída del 30%, el saldo baja unos US$1.654 y las ofertas con riesgo alto suben de cinco a seis.

**¿Cómo pueden demostrar el gasto en vivo?** En el CSV original, filtramos los 20 códigos de oferta de la principal y sumamos su costo. Da exactamente US$1.917.503. El mismo cálculo da US$1.144.280 para la alternativa. Está en la sección 8 del cuaderno y en la pestaña 4 del dashboard. [Archivo original de ofertas](../G04_LICENCIAMIENTO_CATALOGO/ofertas_licenciamiento_simuladas.csv)
