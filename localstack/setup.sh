#!/usr/bin/env bash
# Configura recursos básicos no LocalStack para o laboratório S3 + Lambda + DynamoDB

set -e

export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=sa-east-1
ENDPOINT="http://localhost:4566"

echo "==> Criando bucket S3..."
aws --endpoint-url="$ENDPOINT" s3 mb s3://lab-uploads 2>/dev/null || true

echo "==> Criando tabela DynamoDB..."
aws --endpoint-url="$ENDPOINT" dynamodb create-table \
  --table-name ArquivosProcessados \
  --attribute-definitions AttributeName=file_id,AttributeType=S \
  --key-schema AttributeName=file_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST 2>/dev/null || true

echo "==> Upload de arquivo de teste..."
echo "nome,idade,cidade" > /tmp/arquivo-teste.csv
echo "Ana,30,São Paulo" >> /tmp/arquivo-teste.csv
aws --endpoint-url="$ENDPOINT" s3 cp /tmp/arquivo-teste.csv s3://lab-uploads/uploads/arquivo-teste.csv

echo ""
echo "Recursos LocalStack prontos."
echo "  Bucket: lab-uploads"
echo "  Tabela: ArquivosProcessados"
echo "  Endpoint: $ENDPOINT"
