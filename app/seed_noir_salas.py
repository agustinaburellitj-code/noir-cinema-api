"""Ampliación opcional de las tres sucursales de la demo NOIR.

Uso: python -m app.seed_noir_salas
No modifica capacidad de salas existentes ni crea funciones/compras.
"""
from app import create_app
from app.errors import es_respuesta_error
from app.services.salas_service import actualizar_sala, crear_sala, listar_salas

DEMO = {
    "NOIR Cinema Centro": (8, 12),
    "NOIR Cinema Norte": (7, 10),
    "NOIR Cinema Puerto": (9, 12),
}


def ampliar_salas():
    catalogo = listar_salas(incluir_inactivas=True)
    for local in catalogo["locales"]:
        distribucion = DEMO.get(local["nombre"])
        if not distribucion or not local["activa"]:
            continue
        salas = {
            sala["nombre"]: sala
            for sala in catalogo["salas"] if sala["local_id"] == local["id"]
        }
        antigua = salas.get("Sala Estadísticas")
        if antigua and "Sala 2" not in salas:
            resultado = actualizar_sala(antigua["id"], {"nombre": "Sala 2"})
            if es_respuesta_error(resultado):
                raise RuntimeError(f"No se pudo renombrar la sala de {local['nombre']}: {resultado[0]['mensaje']}")
            print(f"{local['nombre']}: Sala Estadísticas → Sala 2")
        if "Sala 3" in salas:
            print(f"{local['nombre']}: Sala 3 ya existe; no se modifica.")
            continue
        filas, butacas = distribucion
        resultado = crear_sala({
            "local_id": local["id"], "nombre": "Sala 3",
            "filas": filas, "butacas_por_fila": butacas,
        })
        if es_respuesta_error(resultado):
            raise RuntimeError(f"No se pudo crear Sala 3 en {local['nombre']}: {resultado[0]['mensaje']}")
        print(f"{local['nombre']}: Sala 3 creada, {filas * butacas} butacas.")


if __name__ == "__main__":
    with create_app().app_context():
        ampliar_salas()
