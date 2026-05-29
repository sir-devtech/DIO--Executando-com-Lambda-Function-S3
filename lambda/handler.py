"""
Lambda handler — processamento de upload S3 e registro no DynamoDB.

Variáveis de ambiente:
  TABLE_NAME  — nome da tabela DynamoDB (padrão: ArquivosProcessados)
  AWS_REGION  — região AWS (padrão: sa-east-1)
"""

import json
import os
from datetime import datetime, timezone
from urllib.parse import unquote_plus

import boto3

TABLE_NAME = os.environ.get("TABLE_NAME", "ArquivosProcessados")
AWS_REGION = os.environ.get("AWS_REGION", "sa-east-1")

s3_client = boto3.client("s3", region_name=AWS_REGION)
dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """Processa eventos S3 ObjectCreated e registra metadados no DynamoDB."""
    print("Evento recebido:", json.dumps(event))

    processed = []

    for record in event.get("Records", []):
        if record.get("eventSource") != "aws:s3":
            continue

        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        size = record["s3"]["object"].get("size", 0)
        event_name = record.get("eventName", "unknown")

        # Identificador único para idempotência básica
        head = s3_client.head_object(Bucket=bucket, Key=key)
        etag = head.get("ETag", "").strip('"')
        file_id = f"{key}#{etag}"

        item = {
            "file_id": file_id,
            "bucket": bucket,
            "object_key": key,
            "size": size,
            "etag": etag,
            "event_name": event_name,
            "status": "PROCESSED",
            "processed_at": datetime.now(timezone.utc).isoformat(),
        }

        table.put_item(Item=item)
        processed.append(item)
        print(f"Registrado: {file_id}")

    return {
        "statusCode": 200,
        "body": json.dumps({"processed": len(processed), "items": processed}),
    }
