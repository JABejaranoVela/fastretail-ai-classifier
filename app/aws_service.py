import os
import uuid
from dataclasses import dataclass
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
from dotenv import load_dotenv


load_dotenv()

REQUIRED_ENVIRONMENT_VARIABLES = (
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "AWS_DEFAULT_REGION",
    "S3_BUCKET_NAME",
)


class AwsConfigurationError(RuntimeError):
    pass


class AwsConnectionError(RuntimeError):
    pass


class AwsProcessingError(RuntimeError):
    pass


@dataclass(frozen=True)
class AwsSettings:
    access_key_id: str
    secret_access_key: str
    session_token: str | None
    region_name: str
    bucket_name: str


@dataclass(frozen=True)
class UploadedImage:
    bucket_name: str
    object_key: str
    object_url: str


def get_missing_environment_variables() -> list[str]:
    return [
        variable_name
        for variable_name in REQUIRED_ENVIRONMENT_VARIABLES
        if not os.getenv(variable_name)
    ]


def get_aws_settings() -> AwsSettings:
    missing_variables = get_missing_environment_variables()
    if missing_variables:
        variable_list = ", ".join(missing_variables)
        raise AwsConfigurationError(f"Missing AWS environment variables: {variable_list}")

    return AwsSettings(
        access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
        secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"],
        session_token=os.getenv("AWS_SESSION_TOKEN"),
        region_name=os.environ["AWS_DEFAULT_REGION"],
        bucket_name=os.environ["S3_BUCKET_NAME"],
    )


def create_s3_client() -> Any:
    settings = get_aws_settings()
    return boto3.client(
        "s3",
        aws_access_key_id=settings.access_key_id,
        aws_secret_access_key=settings.secret_access_key,
        aws_session_token=settings.session_token,
        region_name=settings.region_name,
    )


def create_rekognition_client() -> Any:
    settings = get_aws_settings()
    return boto3.client(
        "rekognition",
        aws_access_key_id=settings.access_key_id,
        aws_secret_access_key=settings.secret_access_key,
        aws_session_token=settings.session_token,
        region_name=settings.region_name,
    )


def check_s3_bucket_connection() -> dict[str, str]:
    settings = get_aws_settings()
    s3_client = create_s3_client()

    try:
        s3_client.head_bucket(Bucket=settings.bucket_name)
    except NoCredentialsError as exc:
        raise AwsConfigurationError("AWS credentials were not found.") from exc
    except ClientError as exc:
        raise AwsConnectionError(f"S3 bucket check failed: {exc}") from exc
    except BotoCoreError as exc:
        raise AwsConnectionError(f"AWS connection failed: {exc}") from exc

    return {
        "service": "s3",
        "bucket": settings.bucket_name,
        "status": "ok",
    }


def check_rekognition_configuration() -> dict[str, str]:
    settings = get_aws_settings()
    create_rekognition_client()
    return {
        "service": "rekognition",
        "region": settings.region_name,
        "status": "client_created",
    }


def check_aws_status() -> dict[str, Any]:
    missing_variables = get_missing_environment_variables()
    if missing_variables:
        return {
            "configured": False,
            "missing_variables": missing_variables,
            "s3": "not_checked",
            "rekognition": "not_checked",
        }

    status: dict[str, Any] = {
        "configured": True,
        "missing_variables": [],
    }

    try:
        status["s3"] = check_s3_bucket_connection()
    except (AwsConfigurationError, AwsConnectionError) as exc:
        status["configured"] = False
        status["s3"] = {"status": "error", "message": str(exc)}

    try:
        status["rekognition"] = check_rekognition_configuration()
    except AwsConfigurationError as exc:
        status["configured"] = False
        status["rekognition"] = {"status": "error", "message": str(exc)}

    return status


def upload_image_to_s3(
    *,
    file_content: bytes,
    original_filename: str,
    content_type: str,
) -> UploadedImage:
    settings = get_aws_settings()
    s3_client = create_s3_client()
    safe_filename = original_filename.replace("\\", "_").replace("/", "_")
    object_key = f"uploads/{uuid.uuid4()}-{safe_filename}"

    try:
        s3_client.put_object(
            Bucket=settings.bucket_name,
            Key=object_key,
            Body=file_content,
            ContentType=content_type,
        )
    except NoCredentialsError as exc:
        raise AwsConfigurationError("AWS credentials were not found.") from exc
    except (ClientError, BotoCoreError) as exc:
        raise AwsProcessingError(f"Image upload to S3 failed: {exc}") from exc

    object_url = (
        f"https://{settings.bucket_name}.s3."
        f"{settings.region_name}.amazonaws.com/{object_key}"
    )
    return UploadedImage(
        bucket_name=settings.bucket_name,
        object_key=object_key,
        object_url=object_url,
    )


def detect_product_labels(
    *,
    bucket_name: str,
    object_key: str,
    max_labels: int = 20,
) -> list[dict[str, Any]]:
    rekognition_client = create_rekognition_client()

    try:
        response = rekognition_client.detect_labels(
            Image={"S3Object": {"Bucket": bucket_name, "Name": object_key}},
            MaxLabels=max_labels,
        )
    except NoCredentialsError as exc:
        raise AwsConfigurationError("AWS credentials were not found.") from exc
    except (ClientError, BotoCoreError) as exc:
        raise AwsProcessingError(f"Image analysis with Rekognition failed: {exc}") from exc

    return list(response.get("Labels", []))
