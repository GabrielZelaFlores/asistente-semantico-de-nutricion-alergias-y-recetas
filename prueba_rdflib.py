"""Carga y prueba local del grafo del Asistente Semántico de Nutrición."""

from pathlib import Path

import rdflib
from rdflib import Graph, Literal, Namespace, OWL, RDF
from rdflib.compare import isomorphic

CARPETA = Path(__file__).resolve().parent
NUTRI = Namespace("http://proyecto.org/nutri#")

PREFIJOS = """
PREFIX nutri: <http://proyecto.org/nutri#>
PREFIX cat: <https://example.org/catalogo-arequipeno#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
"""

CONFLICTOS = PREFIJOS + """
SELECT DISTINCT ?perfil ?ingrediente ?motivo WHERE {
  ?receta nutri:tieneIngrediente ?i .
  ?i nutri:nombre ?ingrediente .
  ?p a nutri:PerfilDietario ; nutri:nombre ?perfil .
  {
    ?i (nutri:contieneComponente|nutri:contieneAlergeno) ?causa .
    ?p nutri:prohibeComponente ?causa .
  } UNION {
    ?i nutri:tieneCategoria ?causa .
    ?p nutri:prohibeCategoria ?causa .
  }
  ?causa nutri:nombre ?motivo .
}
ORDER BY ?perfil ?ingrediente ?motivo
"""

SUSTITUCIONES = PREFIJOS + """
SELECT ?original ?alternativa ?perfil ?proporcion ?alergeno WHERE {
  ?receta nutri:tieneIngrediente ?i .
  ?s a nutri:Sustitucion ;
     nutri:reemplazaIngrediente ?i ; nutri:usaSustituto ?sustituto ;
     nutri:paraPerfil/nutri:nombre ?perfil ;
     nutri:proporcionVolumen ?proporcion .
  ?i nutri:nombre ?original .
  ?sustituto nutri:nombre ?alternativa .
  OPTIONAL { ?sustituto nutri:contieneAlergeno/nutri:nombre ?alergeno }
}
"""

INTEGRACION = PREFIJOS + """
SELECT DISTINCT ?codigo ?porciones ?version WHERE {
  ?receta a ?claseLocal ; nutri:codigoReceta ?codigo ;
          nutri:porciones ?porciones ; owl:sameAs ?externa .
  ?claseLocal owl:equivalentClass ?claseCatalogo .
  nutri:porciones owl:equivalentProperty ?campoCatalogo .
  ?externa a ?claseCatalogo ; cat:idReceta ?codigo ;
           ?campoCatalogo ?porciones ; cat:versionCatalogo ?version .
}
"""

CAMBIO = PREFIJOS + """
ASK {
  nutri:ChupeCamarones nutri:porciones 5 .
}
"""


def comprobar(condicion, mensaje):
    if not condicion:
        raise AssertionError(mensaje)


def main():
    grafo = Graph().parse(CARPETA / "datos_nutricion.ttl", format="turtle")
    ontologia = Graph().parse(CARPETA / "ontologia_nutricion.owl", format="xml")
    triples_base = len(grafo)
    comprobar(isomorphic(grafo, ontologia), "El RDF/XML y el Turtle deben representar el mismo grafo.")

    receta = NUTRI.ChupeCamarones
    nombre = grafo.value(receta, NUTRI.nombre)
    ingredientes = sorted(
        str(grafo.value(ingrediente, NUTRI.nombre))
        for _, _, ingrediente in grafo.triples((receta, NUTRI.tieneIngrediente, None))
    )
    aporte = grafo.value(NUTRI.LecheVaca, NUTRI.tieneAporte)
    cantidad = grafo.value(aporte, NUTRI.cantidadPor100g)
    unidad = grafo.value(aporte, NUTRI.unidad)

    print(f"RDFLib {rdflib.__version__} | Turtle y OWL: {triples_base} triples equivalentes")
    print(f"Clases: {len(set(grafo.subjects(RDF.type, OWL.Class)))}"
          f" | Individuos: {len(set(grafo.subjects(RDF.type, OWL.NamedIndividual)))}")
    print(f"Receta: {nombre}")
    print("Ingredientes registrados: " + ", ".join(ingredientes))
    print(f"Proteína de la leche (dato de prueba): {cantidad} {unidad} por 100 g")

    vinculos = {"receta": receta}
    conflictos = [tuple(map(str, fila)) for fila in grafo.query(CONFLICTOS, initBindings=vinculos)]
    esperados = {
        ("Sin crustáceos", "Camarón", "Crustáceos"),
        ("Sin lactosa", "Leche de vaca", "Lactosa"),
        ("Sin lactosa", "Queso fresco", "Lactosa"),
        ("Vegano", "Camarón", "Origen animal"),
        ("Vegano", "Leche de vaca", "Origen animal"),
        ("Vegano", "Queso fresco", "Origen animal"),
    }
    comprobar(set(conflictos) == esperados, "Los conflictos obtenidos difieren de la muestra.")
    print("\nSPARQL 1 | Conflictos registrados")
    for perfil, ingrediente, motivo in conflictos:
        print(f"  {perfil}: {ingrediente} / {motivo}")

    sustituciones = list(grafo.query(SUSTITUCIONES, initBindings=vinculos))
    comprobar(len(sustituciones) == 1, "Se esperaba una sustitución en la muestra.")
    print("\nSPARQL 2 | Sustitución de prueba")
    for original, alternativa, perfil, proporcion, alergeno in sustituciones:
        print(f"  {original} -> {alternativa} ({perfil}, {proporcion} por volumen)")
        print(f"  Alérgeno registrado en el sustituto: {alergeno}")

    grafo.parse(CARPETA / "catalogo_prueba.ttl", format="turtle")
    grafo.parse(CARPETA / "alineacion.ttl", format="turtle")
    integracion = list(grafo.query(INTEGRACION, initBindings=vinculos))
    comprobar(len(integracion) == 1 and integracion[0].codigo == Literal("REC-AQP-001"),
              "El enlace debe recuperar el registro migrado.")
    print(f"\nSPARQL 3 | Alineación e identidad ({len(grafo)} triples integrados)")
    for codigo, porciones, version in integracion:
        print(f"  {codigo} | {porciones} porciones | {version}")

    comprobar(not bool(grafo.query(CAMBIO)), "El valor de prueba ya existía.")
    total_integrado = len(grafo)
    valor_original = grafo.value(receta, NUTRI.porciones)
    grafo.set((receta, NUTRI.porciones, Literal(5)))
    comprobar(bool(grafo.query(CAMBIO)), "La actualización temporal no se aplicó.")
    grafo.set((receta, NUTRI.porciones, valor_original))
    comprobar(not bool(grafo.query(CAMBIO)) and len(grafo) == total_integrado,
              "El grafo no recuperó su estado inicial.")
    print("\nSPARQL 4 | ASK durante la modificación en memoria")
    print(f"  5 porciones: False -> True -> False. Valor restaurado: {valor_original}.")
    print("Verificación completada.")


if __name__ == "__main__":
    main()
