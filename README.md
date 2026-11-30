# Asistente Semántico de Nutrición, Alergias y Recetas

Avance de Web Semántica y Ontologías, Universidad La Salle. El ejemplo usa una muestra didáctica de recetas arequipeñas y sus ingredientes, componentes, nutrientes, perfiles y sustituciones.

| Archivo | Contenido |
| --- | --- |
| ontologia_nutricion.owl | Modelo e individuos, exportados desde Protégé como RDF/XML |
| datos_nutricion.ttl | El mismo grafo base en Turtle |
| catalogo_prueba.ttl | Vocabulario y registro del segundo conjunto de datos |
| alineacion.ttl | Dos equivalencias de esquema y un enlace entre individuos |
| prueba_rdflib.py | Carga, recorrido RDF, consultas SPARQL y modificación en memoria |

## Ejecutar en VS Code

Abre la carpeta descomprimida y ejecuta en la terminal integrada de Windows:

```powershell
py -m pip install -r requirements.txt
py prueba_rdflib.py
```

En Linux o macOS, usa `python3` en lugar de `py`. Si ya trabajas con un entorno virtual, activa ese entorno y usa su intérprete.

La ejecución comprueba que el OWL y el Turtle representan el mismo grafo, recupera ingredientes y nutrientes, detecta seis conflictos registrados para el chupe, consulta la sustitución de leche y recupera el registro migrado REC-AQP-001. Una consulta ASK comprueba un cambio temporal de porciones y su reversión. Todas las consultas se ejecutan localmente.

## Abrir en Protégé

Abre `ontologia_nutricion.owl` con **File → Open**. Revisa **Active ontology** para ver los conteos y **Individuals by class → Receta → ChupeCamarones** para ver las relaciones y los atributos del ejemplo.

El catálogo simula la migración de la versión de prueba del chupe. El código REC-AQP-001 conserva la referencia a la misma receta bajo dos URI. La salida de conflictos depende de los ingredientes y relaciones registrados. La muestra parcial sirve para probar el modelo y no establece la aptitud de una receta completa.

## Preparar las ligas de entrega

Sube el contenido de esta carpeta a un repositorio de GitHub. Abre por separado el OWL, el Turtle base, el Python y el Turtle de alineación, y copia la URL de cada archivo. Incluye también el catálogo de prueba y el archivo de dependencias para que el docente pueda reproducir la ejecución.
