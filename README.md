# gastAR

Observatorio independiente de obra pública provincial de Argentina.

## Versión inicial con datos reales

Abrir `index.html` junto a `map-data.js`, `departamentos-data.js` y `obras-mendoza.js` en un navegador. No requiere dependencias. Mapas interactivos de provincias y ubicaciones de obras, filtros, fichas, indicadores y exportación CSV.

- **364 registros reales** del [Visor de Obra Pública de Mendoza](https://visordeobras.mendoza.gov.ar/), consulta 25/12/2026 ([API oficial](https://visordeobras.mendoza.gov.ar/api/obras)). Clasificación publicada: 227 ejecutadas, 116 en ejecución y 21 licitaciones. Incluye entes provinciales y municipios.
- El visor repite dos obras con el mismo ID, una vez por ubicación (Metrotranvía III y IV, y Ruta 22 sección I). La página cuenta cada ID una sola vez: 362 obras, 114 en ejecución.
- `map-data.js`: límites provinciales de [GeoRef / IGN](https://www.argentina.gob.ar/georef/descarga-de-la-base-completa), recortados al sector americano e islas cercanas y simplificados para visualización.
- `departamentos-data.js`: 526 departamentos, partidos y comunas, con límites del IGN vía [departamentos_argentina](https://github.com/mgaitan/departamentos_argentina). Es una edición anterior: no figuran Lezama ni Tolhuin. Se genera con `scripts/generar_departamentos.py`. En Mendoza cada departamento coincide con un municipio; en otras provincias no.
- `obras-mendoza.js`: copia normalizada puntual; importes nominales en millones de ARS. Se excluyen importes 0/1 y contratos de registros en etapa de licitación; fechas centinela se convierten en valores ausentes. Se excluyen coordenadas ausentes, fuera del área de Mendoza y ubicaciones repetidas al menos diez veces de los puntos del mapa. No se excluyen esas obras del listado.
- Contrato actualizado **no significa gasto efectivo**. La fuente no contiene los pagos ni fechas reales de finalización. Los campos faltantes se muestran como no informados; los importes de distintos años no se ajustan por inflación.
- Las otras jurisdicciones no tienen cobertura cargada. El gris del mapa no indica cero gasto.

## Próximos pasos

- Integrar certificados, órdenes de pago, redeterminaciones y actas de recepción de obras.
- Distinguir plazo contractual original, prórrogas y plazo real.
- Implementar una base de datos, proceso de actualización automática, validación y conectores para las demás provincias.
