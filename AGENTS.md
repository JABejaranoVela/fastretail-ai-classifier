# AGENTS.md

## Proyecto

FastRetail AI Classifier es una aplicacion web local para clasificar productos de retail a partir de imagenes. La solucion prevista usa FastAPI, Amazon S3, Amazon Rekognition y SQLite.

## Objetivo funcional

El usuario sube una imagen de producto. La aplicacion valida el archivo, lo sube a S3, solicita etiquetas a Rekognition, asigna una categoria simple, guarda el resultado en SQLite y muestra el resultado junto con el historial.

## Reglas de trabajo

- Antes de crear o modificar codigo de la aplicacion, explicar que archivos se tocaran y por que.
- No guardar credenciales reales en el repositorio.
- Mantener el alcance simple: sin login, sin panel administrativo complejo y sin despliegue cloud.
- Priorizar una estructura clara y facil de explicar para el documento final del proyecto.
- Evitar refactors no relacionados con la fase activa.
- Probar cada fase antes de avanzar cuando sea posible.

## Stack previsto

- Python
- FastAPI
- Uvicorn
- Jinja2
- Boto3
- SQLite
- python-dotenv

## Convenciones

- La configuracion sensible se lee desde `.env`.
- `.env.example` debe contener solo nombres de variables y valores de ejemplo.
- La base de datos local se ubicara por defecto dentro del proyecto.
- Las etiquetas originales de Rekognition se guardaran completas o normalizadas para justificar la categoria asignada.

## Categorias de clasificacion

- Ropa
- Calzado
- Bolso/Mochila
- Accesorio
- Joyeria
- Otros

## Variables previstas

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_DEFAULT_REGION`
- `S3_BUCKET_NAME`
- `DATABASE_URL`
- `MIN_CONFIDENCE`

## Entregables esperados

- Aplicacion funcional en local.
- README con instalacion, configuracion y ejecucion.
- Historial consultable desde interfaz y API.
- Documento final basado en `Plantilla de documentos.docx`, con maximo 7 paginas sin portada.
