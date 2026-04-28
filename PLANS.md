# PLANS.md

## Estado actual

Fase 5 completada. La interfaz en español ya incluye navegacion clara, pantalla de subida mejorada, vista de resultado legible, historial responsive y estados de error mas visibles.

## Fase 1: Preparacion del proyecto

Estado: completada.

Archivos previstos:

- `app/`
- `app/main.py`
- `app/database.py`
- `app/aws_service.py`
- `app/classifier.py`
- `templates/`
- `static/`
- `.env.example`
- `requirements.txt`
- `README.md`

Dependencias previstas:

- `fastapi`
- `uvicorn`
- `boto3`
- `python-multipart`
- `jinja2`
- `python-dotenv`

Resultado esperado: estructura base lista para ejecutar una app FastAPI.

## Fase 2: Configuracion AWS

Estado: completada a nivel de codigo. Pendiente de credenciales reales y bucket real en `.env`.

Acciones:

- Usar un bucket S3 existente o crear uno desde AWS.
- Configurar credenciales en `.env`.
- Validar conexion con S3 y Rekognition desde el backend.

Resultado esperado: el backend puede subir imagenes y llamar a Rekognition.

## Fase 3: Backend

Estado: completada a nivel de codigo. Pendiente de prueba real con AWS.

Rutas:

- `GET /`: formulario de subida.
- `POST /upload`: recibe imagen, procesa y muestra resultado.
- `GET /history`: historial de resultados.
- `GET /api/products`: salida JSON.

Flujo:

- Validar tipo de archivo.
- Subir imagen a S3.
- Analizar con Rekognition.
- Clasificar categoria.
- Guardar resultado en SQLite.
- Mostrar resultado al usuario.

## Fase 4: Clasificacion

Estado: completada.

Reglas:

- Usar confianza minima del 70%.
- Asignar una de las categorias definidas en `AGENTS.md`.
- Guardar las etiquetas para justificar la decision.

Resultado esperado: categoria simple y etiquetas disponibles para auditoria.

## Fase 5: Frontend

Estado: completada.

Pantallas:

- Subida de imagen.
- Resultado del analisis.
- Tabla de historial.

Resultado esperado: interfaz sencilla, clara y funcional.

## Fase 6: Pruebas

Casos minimos:

- Camiseta.
- Pantalon.
- Zapatillas.
- Bolso.
- Reloj.
- Gafas.
- Producto ambiguo.
- Imagen no valida.

Comprobaciones:

- Subida a S3.
- Etiquetas de Rekognition.
- Categoria asignada.
- Guardado en SQLite.
- Historial visible.

## Fase 7: Documento final

Base:

- `Plantilla de documentos.docx`

Contenido:

- Analisis del problema.
- Arquitectura.
- Capturas del codigo.
- Capturas de la app funcionando.
- Tabla de evaluacion.
- Problemas encontrados.
- Bibliografia APA.

Restriccion: maximo 7 paginas sin portada.

## Proximo paso

Antes de implementar la Fase 1, confirmar los archivos concretos que se van a crear y el contenido esperado de cada grupo.
