from pathlib import Path

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.aws_service import (
    AwsConfigurationError,
    AwsConnectionError,
    AwsProcessingError,
    check_aws_status,
    detect_product_labels,
    upload_image_to_s3,
)
from app.classifier import classify_product, normalize_labels
from app.database import (
    initialize_database,
    list_product_analyses,
    save_product_analysis,
)


BASE_DIR = Path(__file__).resolve().parent.parent
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}

app = FastAPI(title="FastRetail AI Classifier")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.on_event("startup")
def startup() -> None:
    initialize_database()


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "error": None, "result": None},
    )


@app.post("/upload", response_class=HTMLResponse)
async def upload_product_image(
    request: Request,
    image: UploadFile = File(...),
) -> HTMLResponse:
    if image.content_type not in ALLOWED_CONTENT_TYPES:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": "Formato no valido. Sube una imagen JPG, PNG o WEBP.",
                "result": None,
            },
            status_code=400,
        )

    file_content = await image.read()
    if not file_content:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": "El archivo esta vacio.",
                "result": None,
            },
            status_code=400,
        )

    original_filename = image.filename or "product-image"

    try:
        uploaded_image = upload_image_to_s3(
            file_content=file_content,
            original_filename=original_filename,
            content_type=image.content_type or "application/octet-stream",
        )
        raw_labels = detect_product_labels(
            bucket_name=uploaded_image.bucket_name,
            object_key=uploaded_image.object_key,
        )
    except (AwsConfigurationError, AwsConnectionError, AwsProcessingError) as exc:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "error": (
                    "No se pudo procesar la imagen con AWS. "
                    f"Detalle tecnico: {exc}"
                ),
                "result": None,
            },
            status_code=500,
        )

    labels = normalize_labels(raw_labels)
    category = classify_product(raw_labels)
    analysis_id = save_product_analysis(
        original_filename=original_filename,
        content_type=image.content_type or "application/octet-stream",
        s3_bucket=uploaded_image.bucket_name,
        s3_key=uploaded_image.object_key,
        s3_url=uploaded_image.object_url,
        category=category,
        labels=labels,
    )

    result = {
        "id": analysis_id,
        "original_filename": original_filename,
        "s3_url": uploaded_image.object_url,
        "category": category,
        "labels": labels,
    }
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "error": None, "result": result},
    )


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/aws/status")
async def aws_status() -> dict:
    return check_aws_status()


@app.get("/history", response_class=HTMLResponse)
async def history(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        "history.html",
        {"request": request, "products": list_product_analyses()},
    )


@app.get("/api/products")
async def api_products() -> JSONResponse:
    return JSONResponse({"products": list_product_analyses()})
