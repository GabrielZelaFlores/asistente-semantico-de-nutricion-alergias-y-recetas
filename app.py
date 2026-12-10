"""Explorador local del grafo de nutrición."""

from flask import Flask, render_template, request
from rdflib import Graph, RDF

from prueba_rdflib import CARPETA, CONFLICTOS, INTEGRACION, NUTRI, PREFIJOS, SUSTITUCIONES
from wikidata import integrar_wikidata

app = Flask(__name__)

INGREDIENTES = PREFIJOS + """
SELECT ?ingrediente ?categoria WHERE {
  ?receta nutri:tieneIngrediente ?i .
  ?i nutri:nombre ?ingrediente ; nutri:tieneCategoria/nutri:nombre ?categoria .
}
ORDER BY ?ingrediente
"""

EXTERNOS = PREFIJOS + """
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dct: <http://purl.org/dc/terms/>
SELECT ?ingrediente ?etiqueta ?descripcion ?fuente WHERE {
  ?receta nutri:tieneIngrediente ?i .
  ?i nutri:nombre ?ingrediente ; skos:relatedMatch ?referencia .
  ?referencia rdfs:label ?etiqueta ; dct:source ?fuente .
  OPTIONAL { ?referencia dct:description ?descripcion }
}
ORDER BY ?ingrediente
"""

CONSULTAS = (
    ("Ingredientes registrados", ("Ingrediente", "Categoría"), INGREDIENTES),
    ("Conflictos alimentarios registrados", ("Perfil", "Ingrediente", "Motivo"), CONFLICTOS),
    ("Sustituciones registradas", ("Original", "Alternativa", "Perfil", "Proporción", "Alérgeno"), SUSTITUCIONES),
    ("Correspondencia con el catálogo local", ("Código", "Porciones", "Versión"), INTEGRACION),
    ("Referencias de Wikidata", ("Ingrediente", "Etiqueta", "Descripción", "Fuente"), EXTERNOS),
)


def cargar_grafo():
    grafo = Graph()
    for archivo in ("datos_nutricion.ttl", "catalogo_prueba.ttl", "alineacion.ttl", "fuentes.ttl"):
        grafo.parse(CARPETA / archivo, format="turtle")
    return grafo


@app.get("/")
def inicio():
    grafo = cargar_grafo()
    recetas = {str(uri).split("#")[-1]: (uri, grafo.value(uri, NUTRI.nombre))
               for uri in grafo.subjects(RDF.type, NUTRI.Receta)}
    seleccion = request.args.get("receta", "ChupeCamarones")
    if seleccion not in recetas:
        seleccion = "ChupeCamarones"
    receta, nombre = recetas[seleccion]
    en_linea = request.args.get("fuente") == "wikidata"
    errores = integrar_wikidata(grafo, receta) if en_linea else []
    resultados = [
        (titulo, columnas, consulta, list(grafo.query(consulta, initBindings={"receta": receta})))
        for titulo, columnas, consulta in CONSULTAS
    ]
    return render_template("inicio.html", recetas=recetas, seleccion=seleccion, nombre=nombre,
                           en_linea=en_linea, errores=errores, resultados=resultados,
                           porciones=grafo.value(receta, NUTRI.porciones),
                           codigo=grafo.value(receta, NUTRI.codigoReceta))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
