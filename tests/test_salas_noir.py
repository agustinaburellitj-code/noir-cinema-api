from unittest.mock import Mock, patch
from app.services import salas_service
from app import seed_noir_salas


def test_inventory_includes_real_branches_even_without_rooms():
    conn = Mock()
    raw = dict(id=4, local_id=1, local_nombre="NOIR Cinema Centro", nombre="Sala 1",
               filas=6, butacas_por_fila=8, capacidad=48, activa=1)
    locales = [
        dict(id=1, nombre="NOIR Cinema Centro", activa=1),
        dict(id=9, nombre="Sucursal nueva", activa=1),
    ]
    with patch.object(salas_service, "get_db_connection", return_value=conn), \
         patch.object(salas_service, "consultar_salas_repository", return_value=[raw]), \
         patch.object(salas_service, "listar_locales", return_value=locales):
        result = salas_service.listar_salas()
    assert result["salas"][0]["local_nombre"] == "NOIR Cinema Centro"
    assert result["locales"][1] == {"id":9,"nombre":"Sucursal nueva","activa":True}
    conn.close.assert_called_once()


def test_optional_demo_extension_preserves_existing_rooms():
    catalog = dict(locales=[dict(id=1,nombre="NOIR Cinema Centro",activa=True),
                            dict(id=2,nombre="NOIR Cinema Norte",activa=True),
                            dict(id=99,nombre="Otro cine",activa=True)],
                   salas=[dict(id=9001,local_id=1,nombre="Sala Estadísticas"),
                          dict(id=9002,local_id=2,nombre="Sala 3")])
    with patch.object(seed_noir_salas,"listar_salas",return_value=catalog), \
         patch.object(seed_noir_salas,"actualizar_sala",return_value={}) as rename, \
         patch.object(seed_noir_salas,"crear_sala",return_value={}) as create:
        seed_noir_salas.ampliar_salas()
    rename.assert_called_once_with(9001,{"nombre":"Sala 2"})
    create.assert_called_once_with(dict(local_id=1,nombre="Sala 3",filas=8,butacas_por_fila=12))
