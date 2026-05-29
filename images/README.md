# Guia de Capturas de Tela

Organize os prints nesta pasta conforme a tabela abaixo.  
Use nomes descritivos para facilitar a revisão na DIO.

---

## Prints obrigatórios (AWS Console)

### 01 — Bucket S3
- **Onde:** S3 → Buckets → seu bucket
- **Mostrar:** nome do bucket, região `sa-east-1`, status
- **Arquivo:** `01-bucket-s3.png`

### 02 — Função Lambda criada
- **Onde:** Lambda → Functions → sua função
- **Mostrar:** nome, runtime (Python), status Active
- **Arquivo:** `02-lambda-funcao.png`

### 03 — Trigger S3 configurado
- **Onde:** Lambda → sua função → Configuration → Triggers
- **Mostrar:** source S3, bucket, event type (ObjectCreated)
- **Arquivo:** `03-trigger-s3.png`

### 04 — Tabela DynamoDB
- **Onde:** DynamoDB → Tables → ArquivosProcessados
- **Mostrar:** partition key `file_id`, billing on-demand
- **Arquivo:** `04-dynamodb-tabela.png`

### 05 — Upload no S3
- **Onde:** S3 → bucket → pasta `uploads/` → arquivo enviado
- **Mostrar:** arquivo listado após upload (CLI ou console)
- **Arquivo:** `05-upload-s3.png`

### 06 — Logs da Lambda (CloudWatch)
- **Onde:** CloudWatch → Log groups → `/aws/lambda/NOME_DA_FUNCAO`
- **Mostrar:** log stream com execução bem-sucedida
- **Arquivo:** `06-cloudwatch-logs.png`

### 07 — Item no DynamoDB
- **Onde:** DynamoDB → Explore table items
- **Mostrar:** registro com `file_id`, `bucket`, `object_key`, `status`
- **Arquivo:** `07-dynamodb-item.png`

---

## Prints opcionais (recomendados)

### 08 — LocalStack
- Docker Desktop ou terminal com `docker compose ps` rodando
- **Arquivo:** `08-localstack.png`

### 09 — IAM Role da Lambda
- Permissões anexadas à execution role
- **Arquivo:** `09-iam-role.png`

### 10 — Repositório GitHub
- Página do repo público com README renderizado
- **Arquivo:** `10-github-repo.png`

---

## Dicas para prints de qualidade

1. Use modo claro do console AWS (melhor legibilidade).
2. Oculte ou borre **Account ID**, e-mails e chaves se compartilhar publicamente.
3. Capture a **data/hora** visível quando possível (prova de execução recente).
4. Um print por etapa — evite imagens muito pequenas ou cortadas.
