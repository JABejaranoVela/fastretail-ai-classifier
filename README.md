# FastRetail AI Classifier

FastAPI project for classifying retail product images with Amazon Rekognition. The internal code, file names, functions, and variables are written in English. The visual application text is written in Spanish.

## Current Scope

The project currently includes the base FastAPI structure, AWS configuration helpers, upload routes, SQLite persistence, and a simple Spanish UI.

- `app/`
- `templates/`
- `static/`
- `.env.example`
- `requirements.txt`
- `README.md`
- AWS environment validation
- S3 bucket connection check
- Rekognition client configuration check
- Image upload route
- SQLite product analysis history
- JSON product API

The real AWS test is intentionally left for the final configuration step, after `.env` contains valid credentials and bucket information.

## Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## Routes

- `GET /`: upload form and analysis result.
- `POST /upload`: image upload and analysis workflow.
- `GET /history`: saved analysis history.
- `GET /api/products`: saved analysis history as JSON.
- `GET /api/aws/status`: AWS configuration status.

## Classification

The classifier uses Rekognition labels with a minimum confidence of `70%` by default. The value can be changed with `MIN_CONFIDENCE` in `.env`.

Supported categories:

- Ropa
- Calzado
- Bolso/Mochila
- Accesorio
- Joyeria
- Otros

All valid Rekognition labels are normalized and stored with the analysis result so the assigned category can be reviewed later.

## Local Tests

Classifier tests do not require AWS:

```powershell
.\.venv\Scripts\python.exe -m unittest
```

## Environment

Copy `.env.example` to `.env` when AWS configuration starts:

```powershell
Copy-Item .env.example .env
```

Required values:

```env
AWS_ACCESS_KEY_ID=your_access_key_id
AWS_SECRET_ACCESS_KEY=your_secret_access_key
AWS_SESSION_TOKEN=your_session_token_if_using_aws_academy
AWS_DEFAULT_REGION=eu-west-1
S3_BUCKET_NAME=your_bucket_name
```

`AWS_SESSION_TOKEN` is required when using temporary credentials from AWS Academy or Learner Lab. If you are using a normal IAM access key, leave it empty or remove it.

The AWS credentials should have permission to check and upload to the selected S3 bucket. Rekognition permissions are required for image label detection.

## AWS Status Check

After installing dependencies and creating `.env`, run the app and open:

```text
http://127.0.0.1:8000/api/aws/status
```

Expected result when configuration is valid:

```json
{
  "configured": true,
  "missing_variables": [],
  "s3": {
    "service": "s3",
    "bucket": "your_bucket_name",
    "status": "ok"
  },
  "rekognition": {
    "service": "rekognition",
    "region": "eu-west-1",
    "status": "client_created"
  }
}
```
