"""Purchase lookups must keep historic cinema metadata without changing locks."""
from datetime import datetime
from unittest.mock import Mock, patch

from app.repositories.compras_repository import listar_compras, buscar_compra_por_id
from app.services.compras_service import _completar_compra


def test_purchase_queries_add_context_only_on_nonlocking_lookups():
    conexion = Mock()
    cursor = conexion.cursor.return_value
    listar_compras(conexion, 3, 'confirmada')
    sql, args = cursor.execute.call_args.args
    assert 'funcion_pelicula' in sql and 'INNER JOIN peliculas' in sql
    assert 'c.usuario_id = %s' in sql and args == (3, 'confirmada')
    assert 'NOW()' not in sql and 'p.activa' not in sql
    buscar_compra_por_id(conexion, 4)
    sql, args = cursor.execute.call_args.args
    assert 'funcion_pelicula' in sql and args == (4,)
    buscar_compra_por_id(conexion, 4, bloquear=True)
    sql, args = cursor.execute.call_args.args
    assert 'FOR UPDATE' in sql and 'INNER JOIN peliculas' not in sql


def test_purchase_serializer_retains_historical_showtime_and_existing_total():
    compra = dict(id=5, usuario_id=2, funcion_id=17, total=9000, total_entradas=9000,
                  total_servicios=0, estado='confirmada', fecha_hora=datetime(2026,1,1),
                  funcion_fecha_hora=datetime(2026,1,2,21), funcion_pelicula='Película histórica',
                  funcion_poster_url='poster.webp', funcion_clasificacion='ATP',
                  funcion_sala='Sala 1', funcion_sucursal='NOIR Centro',
                  funcion_formato='2D', funcion_idioma='Castellano')
    with patch('app.services.compras_service.listar_entradas_compra', return_value=[]), patch('app.services.compras_service.listar_servicios_compra', return_value=[]):
        resultado = _completar_compra(Mock(), compra)
    assert resultado['funcion']['pelicula'] == 'Película histórica'
    assert resultado['funcion']['fecha_hora'] == '2026-01-02T21:00:00-03:00'
    assert resultado['total'] == 9000 and resultado['estado'] == 'confirmada'
    assert 'funcion_fecha_hora' not in resultado
