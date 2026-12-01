

ruta<-""
#carga de datos"
df <- read.csv(paste0(ruta,"base_prueba.csv"), sep=";")

#carga de librerías# 
library(ggplot2)

#opción para que no salga como notación científica
options(scipen = 999)

#generación de histograma
ggplot(df, aes(x = precio_f)) +
  geom_histogram(
    bins = 30,
    fill = "#2C7FB8",
    color = "white"
  ) +
  labs(
    title = "Distribución del precio de las propiedades",
    x = "Precio (CLP)",
    y = "Cantidad de propiedades"
  ) +
  theme_minimal()















