"""Incorpora referencias de Wikidata al grafo de la receta consultada."""

import json
import re
from urllib.request import Request, urlopen

from rdflib import Literal, Namespace, RDFS, URIRef
from rdflib.namespace import DCTERMS, SKOS

from prueba_rdflib import NUTRI

EXT = Namespace("http://proyecto.org/nutri/integracion#")
API = "https://www.wikidata.org/w/rest.php/wikibase/v1/entities/items/"
FICHA = "https://www.wikidata.org/wiki/"
AGENTE = (
    "NutriSemantica/1.0 "
    "(https://github.com/GabrielZelaFlores/asistente-semantico-de-nutricion-alergias-y-recetas)"
)


def consultar_referencia(qid):
    if not re.fullmatch(r"Q[1-9][0-9]*", qid):
        raise ValueError("Identificador de Wikidata inválido")

    solicitud = Request(API + qid, headers={"Accept": "application/json", "User-Agent": AGENTE})
    with urlopen(solicitud, timeout=5) as respuesta:
        datos = json.load(respuesta)
    if datos["id"] != qid:
        raise ValueError("La API devolvió un identificador distinto")

    etiquetas = datos["labels"]
    idioma = "es" if etiquetas.get("es") else "en"
    return idioma, etiquetas[idioma], datos.get("descriptions", {}).get(idioma)


def integrar_wikidata(grafo, receta):
    errores = []
    for ingrediente in grafo.objects(receta, NUTRI.tieneIngrediente):
        for referencia in grafo.objects(ingrediente, SKOS.relatedMatch):
            qid = str(grafo.value(referencia, EXT.identificador))
            try:
                idioma, etiqueta, descripcion = consultar_referencia(qid)
            except (OSError, ValueError, KeyError, TypeError):
                errores.append(str(grafo.value(ingrediente, NUTRI.nombre)))
                continue

            grafo.add((referencia, RDFS.label, Literal(etiqueta, lang=idioma)))
            grafo.add((referencia, DCTERMS.source, URIRef(FICHA + qid)))
            if descripcion:
                grafo.add((referencia, DCTERMS.description, Literal(descripcion, lang=idioma)))
    return errores
