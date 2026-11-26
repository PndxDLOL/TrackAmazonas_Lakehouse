from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def baseline(key):
    number={'Q1':1,'Q5':5,'Q8':8}[key]
    return next((ROOT/'queries').glob(f'{number:02d}*.sql')).read_text(encoding='utf-8').strip().rstrip(';')

def sql(name):
    if name in ('Q1','Q5','Q8'):return baseline(name)
    if name=='Q1_early':return (ROOT/'taller4/sql/q1_after.sql').read_text(encoding='utf-8').strip().rstrip(';')
    if name=='Q8_early':return (ROOT/'taller4/sql/q8_after.sql').read_text(encoding='utf-8').strip().rstrip(';')
    return (ROOT/'consolidado/sql'/(name+'.sql')).read_text(encoding='utf-8').strip().rstrip(';')

def v(name,layout='base',setup=None):return dict(sql=name,layout=layout,setup=setup)

EXPERIMENTS=[
 dict(id='C0',query='Q5',kind='control',title='ANALYZE sobre vistas externas',
      before=v('Q5'),after=v('Q5',setup='ANALYZE'),source='Ambos aportes; control de alcance I-2'),
 dict(id='E1',query='Q1',kind='aislado',title='Agregar antes de unir dimensiones',
      before=v('Q1'),after=v('Q1_early'),source='Solución inicial y Cristian; I-5 adaptada'),
 dict(id='E2',query='Q1',kind='aislado',title='Eliminar solo el JOIN temporal redundante',
      before=v('Q1'),after=v('Q1_hive'),source='Fabian; I-5 adaptada'),
 dict(id='E3',query='Q5',kind='aislado',title='Ordenar por vessel_sk con grupos 65536',
      before=v('Q5'),after=v('Q5','S64'),source='Solución inicial y ambos aportes; I-3'),
 dict(id='E4',query='Q5',kind='aislado escalonado',title='Cambiar solo el grupo de 65536 a 16384',
      before=v('Q5','S64'),after=v('Q5','S16'),source='Cristian; refinamiento I-3b'),
 dict(id='E5',query='Q8',kind='aislado',title='Una llamada de cuantiles con lista',
      before=v('Q8'),after=v('Q8_list'),source='Ambos aportes; optimización de agregado exacto'),
 dict(id='E6',query='Q8',kind='aislado',title='Agregar antes de unir, tres cuantiles',
      before=v('Q8'),after=v('Q8_early'),source='Solución inicial y Cristian; I-5 adaptada'),
 dict(id='E7',query='Q1',kind='serving preparado',title='Consultar AGG_RIO_MES existente',
      before=v('Q1'),after=v('Q1_mart'),source='Cristian; preagregación M3, costo previo no aislado'),
 dict(id='A1',query='Q5',kind='acumulado',title='Orden por barco más grupos 16384',
      before=v('Q5'),after=v('Q5','S16'),source='Cristian; acumulado, no se atribuye a un solo cambio'),
 dict(id='A2',query='Q8',kind='acumulado',title='Agregación temprana y cuantiles en lista',
      before=v('Q8'),after=v('Q8_combined'),source='Cristian; acumulado de E5 y E6'),
 dict(id='C1',query='Q1',kind='control colateral',title='Q1 original sobre layout especializado',
      before=v('Q1'),after=v('Q1','S16'),source='Cristian y regresión global de Fabian'),
 dict(id='C2',query='Q8',kind='control colateral',title='Q8 original sobre layout especializado',
      before=v('Q8'),after=v('Q8','S16'),source='Cristian y regresión global de Fabian'),
]
