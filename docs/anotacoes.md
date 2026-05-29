# Anotações e Insights — Lambda + S3 + DynamoDB

> Material de apoio complementar ao README principal.

---

## 1. Por que automatizar com S3 e Lambda?

Antes da automação, um fluxo típico seria:

1. Usuário faz upload manual.
2. Um serviço verifica periodicamente se há arquivos novos (polling).
3. Outro processo processa e grava no banco.

Com **eventos do S3**, o upload **é o gatilho**. A Lambda executa apenas quando necessário — modelo **serverless** e **pay-per-use**.

---

## 2. Estrutura do evento S3 recebido pela Lambda

Quando um objeto é criado, a Lambda recebe um JSON semelhante a:

```json
{
  "Records": [
    {
      "eventSource": "aws:s3",
      "eventName": "ObjectCreated:Put",
      "s3": {
        "bucket": { "name": "meu-bucket-uploads" },
        "object": { "key": "uploads/arquivo.csv", "size": 1024 }
      }
    }
  ]
}
```

**Campos importantes:**

| Campo | Uso |
|-------|-----|
| `s3.bucket.name` | Bucket de origem |
| `s3.object.key` | Caminho do arquivo (pode ter espaços codificados como `+`) |
| `s3.object.size` | Tamanho em bytes |
| `eventName` | Tipo do evento (`ObjectCreated:Put`, etc.) |

> **Dica:** usar `urllib.parse.unquote_plus` na `key` para decodificar caracteres especiais.

---

## 3. DynamoDB — modelagem simples

Para o laboratório, uma tabela com chave de partição `file_id` é suficiente:

| Atributo | Tipo | Exemplo |
|----------|------|---------|
| `file_id` | String (PK) | `uploads/arquivo.csv#abc123` |
| `bucket` | String | `meu-bucket-uploads` |
| `object_key` | String | `uploads/arquivo.csv` |
| `size` | Number | `1024` |
| `processed_at` | String (ISO 8601) | `2026-05-29T14:30:00Z` |
| `status` | String | `PROCESSED` |

**Billing mode:** `PAY_PER_REQUEST` (on-demand) é ideal para laboratórios e baixo volume.

---

## 4. IAM — princípio do menor privilégio

A role da Lambda **não** deve ter `AdministratorAccess`. Permissões mínimas:

- Ler objetos **apenas** do bucket configurado no trigger.
- `PutItem` **apenas** na tabela de destino.
- Logs no CloudWatch para depuração.

Isso reduz superfície de ataque caso o código tenha alguma vulnerabilidade.

---

## 5. LocalStack — quando usar

| Cenário | AWS real | LocalStack |
|---------|----------|------------|
| Aprender / testar scripts | Custo baixo, mas conta real | Gratuito, isolado |
| CI/CD local | Possível com conta de teste | Comum em pipelines |
| Demonstração offline | Requer internet + credenciais | Docker local |

**Limitações:** nem todos os comportamentos são idênticos à AWS (versões de API, latência, alguns serviços premium).

---

## 6. Erros comuns e como resolver

| Problema | Causa provável | Solução |
|----------|----------------|---------|
| Lambda não dispara | Trigger não configurado | Verificar trigger S3 na Lambda |
| `Access Denied` no S3 | Role sem `s3:GetObject` | Ajustar policy IAM |
| `Access Denied` no DynamoDB | Role sem `dynamodb:PutItem` | Ajustar policy IAM |
| Objeto não encontrado | `key` com encoding errado | `unquote_plus` na chave |
| Evento duplicado | S3 pode reenviar eventos | Idempotência por `file_id` / ETag |
| Timeout da Lambda | Arquivo muito grande | Aumentar timeout ou usar S3 Select / batch |

---

## 7. Próximos passos (evolução do projeto)

- Adicionar **dead-letter queue (DLQ)** para falhas de processamento.
- Usar **SQS** entre S3 e Lambda para desacoplar picos de upload.
- Implementar **Terraform** para provisionar bucket, tabela, Lambda e trigger (módulo 11 — DevOps).
- Validar arquivos com **AWS Lambda Powertools** (logging estruturado, tracing).

---

## Referências rápidas

- [S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/notification-how-to-event-types-and-destinations.html)
- [Lambda execution role](https://docs.aws.amazon.com/lambda/latest/dg/lambda-intro-execution-role.html)
- [LocalStack AWS CLI](https://docs.localstack.cloud/user-guide/integrations/aws-cli/)
