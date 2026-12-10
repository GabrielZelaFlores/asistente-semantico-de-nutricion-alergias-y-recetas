# Asistente Semántico de Nutrición, Alergias y Recetas

## Ejecutar la aplicación

```powershell
py -m pip install -r requirements.txt
py app.py
```

Abre <http://127.0.0.1:5050>. Selecciona una receta para consultar sus ingredientes, conflictos, sustituciones y correspondencias. Cada panel permite ver la consulta SPARQL ejecutada.

El botón **Integrar Wikidata** consulta la API REST sin clave. `fuentes.ttl` relaciona la leche de vaca del grafo con el concepto de leche de Wikidata. Los resultados externos se añaden al grafo en memoria. Si la API no responde, las consultas locales siguen disponibles.

Avance del curso Web Semántica y Ontologías de la Universidad La Salle.

Usamos el chupe de camarones y el rocoto relleno para mostrar cómo se pueden relacionar recetas arequipeñas con sus ingredientes, nutrientes y alérgenos. Con el chupe como ejemplo principal, consultamos qué ingredientes entran en conflicto con distintos perfiles alimentarios y exploramos una sustitución de la leche por bebida de almendras. El modelo también permite ver que la bebida contiene almendra y que el queso fresco de la receta sigue aportando lactosa.

## Informe y archivos del proyecto

| Archivo | Para qué sirve |
| --- | --- |
| [Informe de entrega (PDF)](Avance_Asistente_Semantico_de_Nutricion_Entrega.pdf) | Explica el modelo y muestra las capturas de Protégé y de la prueba en Python. |
| [ontologia_nutricion.owl](ontologia_nutricion.owl) | Abre el modelo en Protégé y permite explorar sus clases, propiedades e individuos. |
| [datos_nutricion.ttl](datos_nutricion.ttl) | Contiene el mismo grafo en formato Turtle. |
| [catalogo_prueba.ttl](catalogo_prueba.ttl) | Incluye una versión del registro del chupe en un segundo esquema de ejemplo. |
| [alineacion.ttl](alineacion.ttl) | Declara dos equivalencias entre esquemas y el enlace entre las URI de la misma receta. |
| [prueba_rdflib.py](prueba_rdflib.py) | Carga los grafos y ejecuta las cuatro consultas SPARQL. |
| [requirements.txt](requirements.txt) | Indica la versión de RDFLib usada en la prueba. |

## Explorar el modelo en Protégé

Abre `ontologia_nutricion.owl` con **File → Open**. En **Active ontology** se ven las 9 clases y los 20 individuos. Para ver el ejemplo del informe, entra en **Individuals by class → owl:Thing → Receta → ChupeCamarones**. Ahí aparecen los ingredientes registrados y las cuatro porciones.

## Repetir la prueba en Python

Descarga el repositorio completo desde **Code → Download ZIP**, descomprímelo y abre la carpeta en VS Code. Desde la terminal integrada de Windows, ejecuta estos comandos con Python 3 instalado.

```powershell
py -m pip install -r requirements.txt
py prueba_rdflib.py
```

En Linux o macOS puedes usar `python3` en lugar de `py`.

La prueba comprueba que OWL y Turtle contienen los mismos 173 triples. Después muestra seis conflictos registrados para el chupe, consulta el ingrediente sustituto, recupera el registro `REC-AQP-001` del catálogo y comprueba un cambio temporal en el número de porciones. Si todo se ejecuta correctamente, la última línea dice **Verificación completada**.

Usamos una muestra parcial para probar las consultas. Sus resultados se limitan a los ingredientes, alérgenos y restricciones registrados en el grafo.
