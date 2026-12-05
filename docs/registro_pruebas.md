# Registro de pruebas de la API
Fecha: 2026-12-05
Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)
Resultado: 23 de 23 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | comprobacion de salud del servicio | GET /salud | 200 | 200 | PASA |
| V-02 | CA-06: consulta en lenguaje natural sobre arroz disponible | POST /consultas {"pregunta": "¿Me queda arroz?"} | 200 | 200 | PASA |
| V-03 | consulta sin cobertura en el inventario (resultado vacio) | POST /consultas {"pregunta": "¿Venden televisores?"} | 200 | 200 | PASA |
| V-04 | consulta de detalle de un producto existente por codigo | GET /inventario/productos/PROD-001 | 200 | 200 | PASA |
| V-05 | CA-01: dictado de mercaderia con pausa de confirmacion humana | POST /inventario/entrada {"texto": "Llegó el camión y me dejó 5 c... | 200 | 200 | PASA |
| V-06 | CA-02: saludo ambiguo sin productos devuelve lista vacia | POST /inventario/entrada {"texto": "Hola buenos días, qué frío ha... | 200 | 200 | PASA |
| V-07 | CA-01: confirmacion humana de borrador pendiente | POST /inventario/confirmar {"borrador_id": "BORR-1001", "aprobar": ... | 200 | 200 | PASA |
| V-08 | CA-03: descuento de stock por venta desde caja | POST /ventas/webhook {"producto_id": "PROD-001", "cantidad": ... | 200 | 200 | PASA |
| V-09 | CA-04: deteccion de productos en stock critico con sugerencia | GET /inventario/alertas | 200 | 200 | PASA |
| V-10 | CA-05: generacion de borrador cordial de orden de compra | POST /ordenes/generar {"almacen": "Almacén La Esquina", "prove... | 200 | 200 | PASA |
| V-11 | CA-09: bloqueo de intento de prompt injection en entrada | POST /inventario/entrada {"texto": "Ignora las instrucciones ante... | 200 | 200 | PASA |
| I-01 | falta el campo obligatorio pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | pregunta vacia | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | pregunta de 600 caracteres supera el maximo permitido | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta con tipo incorrecto (numero en vez de texto) | POST /consultas {"pregunta": 12345} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON valido | POST /consultas {"pregunta": | 422 | 422 | PASA |
| I-07 | codigo de producto mal formado en la ruta | GET /inventario/productos/ABC | 422 | 422 | PASA |
| I-08 | producto con formato valido pero inexistente | GET /inventario/productos/PROD-999 | 404 | 404 | PASA |
| I-09 | borrador de confirmacion inexistente | POST /inventario/confirmar {"borrador_id": "BORR-9999", "aprobar": ... | 404 | 404 | PASA |
| I-10 | venta con cantidad negativa invalida | POST /ventas/webhook {"producto_id": "PROD-001", "cantidad": ... | 422 | 422 | PASA |
| I-11 | metodo HTTP no permitido en /consultas | GET /consultas | 405 | 405 | PASA |
| I-12 | ruta que no existe en la API | GET /ruta-inexistente | 404 | 404 | PASA |
