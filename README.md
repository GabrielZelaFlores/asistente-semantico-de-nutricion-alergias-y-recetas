# Asistente Semántico de Nutrición, Alergias y Recetas

Este proyecto del curso Web Semántica y Ontologías usa dos recetas arequipeñas, el chupe de camarones y el rocoto relleno. En el chupe, por ejemplo, podemos ver qué ingredientes aportan lactosa, consultar el cambio de leche por bebida de almendras y revisar qué alérgeno figura en esa alternativa.

## Equipo

La ontología, los datos RDF y las consultas del avance se trabajaron en equipo.

- [@GabrielZelaFlores](https://github.com/GabrielZelaFlores)
- [@JuanHuamaniVasquez](https://github.com/JuanHuamaniVasquez)
- [@MelvinYabar](https://github.com/MelvinYabar)
- [@Ange228](https://github.com/Ange228)
- [@Nella999](https://github.com/Nella999)

### Aportes individuales acordados

| Integrante | Tarea |
| --- | --- |
| Juan | Documentar una consulta SPARQL. Incluir la receta elegida, el código de la consulta y el resultado obtenido. |
| Melvin | Comprobar qué ocurre si Wikidata no responde. Describir el mensaje que muestra la aplicación y qué resultados locales siguen disponibles. |
| Angélica | Añadir un ejemplo RDF que explique un conflicto alimentario. Mostrar cómo se conectan la receta, el ingrediente, el componente y el perfil. |
| Brunella | Ejecutar la aplicación desde una copia limpia y corregir en esta guía cualquier paso que falte para ponerla en marcha. |

Cada integrante puede subir su cambio desde su cuenta y abrir un pull request hacia `main`. Al integrar el pull request, se conserva el commit con su autoría.

## Ejecutar la aplicación

Abre una terminal en la carpeta del proyecto y ejecuta:

```powershell
py -m pip install -r requirements.txt
py app.py
```

Abre <http://127.0.0.1:5050>. Elige una receta y pulsa **Consultar receta**. Puedes abrir **Ver consulta SPARQL** debajo de cada tabla para revisar de dónde sale el resultado. En Linux o macOS, usa `python3` en lugar de `py`.

## Probar la integración con Wikidata

Selecciona el chupe y pulsa **Integrar Wikidata**. En la última tabla aparece la referencia de «Leche de vaca» al [concepto de leche de Wikidata](https://www.wikidata.org/wiki/Q8495). Decidimos usar `skos:relatedMatch` porque ese concepto abarca también leche de otros mamíferos. La consulta usa Internet y no necesita clave. Si Wikidata no responde, puedes seguir consultando la receta local.

## Informe y archivos del proyecto

| Archivo | Para qué sirve |
| --- | --- |
| [Informe del avance (PDF)](Avance_Asistente_Semantico_de_Nutricion_Entrega.pdf) | Explica el modelo inicial y muestra las capturas de Protégé y de la prueba en Python. |
| [app.py](app.py) | Arranca Flask y ejecuta las cinco consultas que se muestran en la aplicación. |
| [wikidata.py](wikidata.py) y [fuentes.ttl](fuentes.ttl) | Consultan la API REST y definen qué ingrediente del grafo se vincula con Wikidata. |
| [ontologia_nutricion.owl](ontologia_nutricion.owl) | Abre el modelo en Protégé y permite explorar sus clases, propiedades e individuos. |
| [datos_nutricion.ttl](datos_nutricion.ttl) | Contiene el mismo grafo en formato Turtle. |
| [catalogo_prueba.ttl](catalogo_prueba.ttl) | Incluye una versión del registro del chupe en un segundo esquema de ejemplo. |
| [alineacion.ttl](alineacion.ttl) | Declara dos equivalencias entre esquemas y el enlace entre las URI de la misma receta. |
| [prueba_rdflib.py](prueba_rdflib.py) | Carga los grafos y ejecuta las cuatro consultas SPARQL. |
| [requirements.txt](requirements.txt) | Fija las versiones de Flask y RDFLib. |

## Explorar el modelo en Protégé

Abre `ontologia_nutricion.owl` con **File → Open**. En **Active ontology** se ven las 9 clases y los 20 individuos. Para ver el ejemplo del informe, entra en **Individuals by class → owl:Thing → Receta → ChupeCamarones**. Ahí aparecen los ingredientes registrados y las cuatro porciones.

En el grafo, `tieneIngrediente` enlaza el chupe con el camarón, la leche de vaca y el queso fresco. La consulta de conflictos compara los componentes y las categorías de esos ingredientes con las prohibiciones de cada perfil. La consulta de sustituciones muestra por separado la alternativa y su alérgeno registrado. Así se puede comprobar que una sustitución afecta a un ingrediente y que los demás siguen en la receta.

## Repetir la prueba en Python

Con las dependencias instaladas, ejecuta:

```powershell
py prueba_rdflib.py
```

La prueba comprueba que OWL y Turtle contienen los mismos 173 triples. Después muestra seis conflictos registrados para el chupe, consulta el ingrediente sustituto, recupera el registro `REC-AQP-001` del catálogo y comprueba un cambio temporal en el número de porciones. Si todo se ejecuta correctamente, la última línea dice **Verificación completada**.

Usamos una muestra parcial para probar las consultas. Sus resultados se limitan a los ingredientes, alérgenos y restricciones registrados en el grafo.
