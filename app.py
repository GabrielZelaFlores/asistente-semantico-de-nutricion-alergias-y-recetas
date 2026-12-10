"""Explorador local del grafo de nutrición."""

import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from flask import Flask, render_template, request
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import DCTERMS, SKOS

from prueba_rdflib import CARPETA, CONFLICTOS, INTEGRACION, NUTRI, PREFIJOS, SUSTITUCIONES

app = Flask(__name__)
EXT = Namespace("http://proyecto.org/nutri/integracion#")
API = "https://www.wikidata.org/w/rest.php/wikibase/v1/entities/items/"
WD = "https://www.wikidata.org/wiki/"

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


def integrar_wikidata(grafo, receta):
    errores = []
    for ingrediente in grafo.objects(receta, NUTRI.tieneIngrediente):
        for referencia in grafo.objects(ingrediente, SKOS.relatedMatch):
            qid = str(grafo.value(referencia, EXT.identificador))
            fuente = API + qid
            solicitud = Request(fuente, headers={
                "Accept": "application/json",
                "User-Agent": "NutriSemantica/1.0 (https://github.com/GabrielZelaFlores/asistente-semantico-de-nutricion-alergias-y-recetas)",
            })
            try:
                with urlopen(solicitud, timeout=5) as respuesta:
                    datos = json.load(respuesta)
                if datos["id"] != qid:
                    raise ValueError("Identificador inesperado")
                etiquetas = datos["labels"]
                idioma = "es" if etiquetas.get("es") else "en"
                etiqueta = etiquetas[idioma]
                grafo.add((referencia, RDFS.label, Literal(etiqueta, lang=idioma)))
                grafo.add((referencia, DCTERMS.source, URIRef(WD + qid)))
                descripcion = datos.get("descriptions", {}).get(idioma)
                if descripcion:
                    grafo.add((referencia, DCTERMS.description, Literal(descripcion, lang=idioma)))
            except (URLError, OSError, ValueError, KeyError, TypeError):
                errores.append(str(grafo.value(ingrediente, NUTRI.nombre)))
    return errores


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
