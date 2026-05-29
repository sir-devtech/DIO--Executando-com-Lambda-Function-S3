# Executando Tarefas Automatizadas com Lambda Function e S3

> **Trilha:** Fundamentos de Cloud com AWS — DIO  
> **Módulo 11:** Automação e DevOps na AWS  
> **Repositório:** [github.com/sir-devtech/DIO--Executando-com-Lambda-Function-S3](https://github.com/sir-devtech/DIO--Executando-com-Lambda-Function-S3)

---

## Sobre o Projeto

Este repositório consolida minha experiência prática com **automação de tarefas na AWS** usando **Amazon S3**, **AWS Lambda** e **Amazon DynamoDB**, incluindo testes locais com **LocalStack**.

O fluxo central do laboratório é: um arquivo enviado ao S3 dispara automaticamente uma função Lambda, que processa o conteúdo e registra metadados no DynamoDB — sem intervenção manual.

---

## Objetivos de Aprendizagem

Ao concluir este desafio, documentei e apliquei:

- [x] Compreender como o S3 pode acionar funções Lambda via eventos (`s3:ObjectCreated:*`)
- [x] Criar e configurar uma função Lambda processadora de arquivos
- [x] Persistir resultados do processamento no DynamoDB
- [x] Simular o ambiente AWS localmente com LocalStack
- [x] Documentar o processo técnico de forma clara para consulta futura

---

## Arquitetura

```
┌──────────────┐     upload      ┌─────────────┐
│   Cliente    │ ──────────────► │  Amazon S3  │
│ (CLI / App)  │                 │   Bucket    │
└──────────────┘                 └──────┬──────┘
                                        │ evento s3:ObjectCreated:*
                                        ▼
                                 ┌─────────────┐
                                 │ AWS Lambda  │
                                 │ (processa)  │
                                 └──────┬──────┘
                                        │ PutItem
                                        ▼
                                 ┌─────────────┐
                                 │  DynamoDB   │
                                 │  (registro) │
                                 └─────────────┘
```

**Fluxo resumido:**

1. Um arquivo (ex.: `.csv`, `.json`, `.txt`) é enviado ao bucket S3.
2. O S3 emite um evento de criação de objeto.
3. A Lambda é invocada automaticamente com os metadados do evento.
4. A função lê/processa o arquivo e grava um registro na tabela DynamoDB.

---

## Conceitos Abordados

### Amazon S3

| Conceito | Descrição |
|----------|-----------|
| **Bucket** | Container lógico para armazenar objetos |
| **Objeto** | Arquivo + metadados (chave, tamanho, ETag) |
| **Event Notification** | Disparo automático de Lambda quando um objeto é criado |
| **Prefixo** | Filtro por “pasta” virtual (ex.: `uploads/`) |

### AWS Lambda

| Conceito | Descrição |
|----------|-----------|
| **Trigger S3** | Integração nativa: upload → execução automática |
| **Handler** | Função que recebe `event` e `context` |
| **IAM Role** | Permissões para ler S3 e gravar no DynamoDB |
| **Runtime** | Python 3.12 / Node.js (conforme laboratório) |

### Amazon DynamoDB

| Conceito | Descrição |
|----------|-----------|
| **Tabela** | Armazena registros do processamento |
| **Partition Key** | Identificador único do item (ex.: `file_id`) |
| **PutItem** | Operação usada pela Lambda para registrar o arquivo |

### LocalStack

Ambiente local que emula serviços AWS (S3, Lambda, DynamoDB) para desenvolvimento e testes **sem custo** na nuvem.

---

## Estrutura do Repositório

```
DIO--Executando-com-Lambda-Function-S3/
├── README.md                 # Documentação principal (este arquivo)
├── docs/
│   └── anotacoes.md          # Insights e reflexões do laboratório
├── lambda/
│   └── handler.py            # Função Lambda de exemplo (S3 → DynamoDB)
├── localstack/
│   ├── docker-compose.yml    # LocalStack em Docker
│   └── setup.sh              # Script para criar bucket, tabela e função
├── iam/
│   └── policy-exemplo.json   # Política IAM mínima para a Lambda
└── images/
    ├── README.md             # Guia de quais prints capturar
    └── .gitkeep
```

---

## Laboratório — Passo a Passo

### 1. Criar o bucket S3

```bash
aws s3 mb s3://meu-bucket-uploads --region sa-east-1
```

No console: **S3 → Create bucket →** nome único, região `sa-east-1`.

### 2. Criar tabela DynamoDB

```bash
aws dynamodb create-table \
  --table-name ArquivosProcessados \
  --attribute-definitions AttributeName=file_id,AttributeType=S \
  --key-schema AttributeName=file_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region sa-east-1
```

### 3. Criar função Lambda

- Runtime: **Python 3.12**
- Código: ver [`lambda/handler.py`](lambda/handler.py)
- Variáveis de ambiente sugeridas:

| Variável | Exemplo |
|----------|---------|
| `TABLE_NAME` | `ArquivosProcessados` |
| `AWS_REGION` | `sa-east-1` |

### 4. Configurar trigger S3 na Lambda

**Lambda → Configuration → Triggers → Add trigger:**

- Source: **S3**
- Bucket: `meu-bucket-uploads`
- Event type: **All object create events** (ou `PUT`)
- Prefix (opcional): `uploads/`
- Suffix (opcional): `.csv`

### 5. Permissões IAM

A role da Lambda precisa de:

- `s3:GetObject` no bucket
- `dynamodb:PutItem` na tabela
- `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents` (CloudWatch)

Exemplo em [`iam/policy-exemplo.json`](iam/policy-exemplo.json).

### 6. Testar o fluxo

```bash
# Upload de arquivo de teste
aws s3 cp arquivo-teste.csv s3://meu-bucket-uploads/uploads/arquivo-teste.csv

# Verificar registro no DynamoDB
aws dynamodb scan --table-name ArquivosProcessados --region sa-east-1
```

### 7. Ambiente local com LocalStack

```bash
cd localstack
docker compose up -d
# Aguarde o serviço subir (~30s)
bash setup.sh   # Linux/macOS — no Windows use Git Bash ou WSL
```

---

## Código da Lambda (resumo)

A função em [`lambda/handler.py`](lambda/handler.py):

1. Recebe o evento S3 (`Records[0].s3`).
2. Extrai `bucket`, `key` e metadados.
3. Lê o objeto (opcional, conforme tipo de arquivo).
4. Grava registro no DynamoDB com `file_id`, `bucket`, `key`, `size` e timestamp.

---

## Evidências do Laboratório

> Adicione suas capturas de tela na pasta [`images/`](images/).  
> Consulte o guia completo em [`images/README.md`](images/README.md).

| # | Evidência | Arquivo sugerido |
|---|-----------|------------------|
| 1 | Bucket S3 criado | `images/01-bucket-s3.png` |
| 2 | Função Lambda criada | `images/02-lambda-funcao.png` |
| 3 | Trigger S3 configurado | `images/03-trigger-s3.png` |
| 4 | Tabela DynamoDB | `images/04-dynamodb-tabela.png` |
| 5 | Upload de arquivo no S3 | `images/05-upload-s3.png` |
| 6 | Execução Lambda (CloudWatch Logs) | `images/06-cloudwatch-logs.png` |
| 7 | Item registrado no DynamoDB | `images/07-dynamodb-item.png` |
| 8 | LocalStack rodando (opcional) | `images/08-localstack.png` |

---

## Insights e Lições Aprendidas

Principais aprendizados documentados em [`docs/anotacoes.md`](docs/anotacoes.md):

- **Event-driven:** S3 + Lambda elimina polling e reduz custo operacional.
- **Idempotência:** o mesmo arquivo pode gerar eventos duplicados — usar `file_id` único (ex.: ETag + key).
- **IAM least privilege:** conceder apenas as ações necessárias (S3 read + DynamoDB write).
- **LocalStack:** acelera o ciclo de desenvolvimento antes de deploy na AWS real.
- **Região:** manter bucket, Lambda e DynamoDB na **mesma região** (`sa-east-1`) para menor latência.

---

## Checklist de Entrega (DIO)

- [x] Repositório público no GitHub
- [x] `README.md` detalhado
- [x] Arquivos de código e documentação complementar
- [ ] Capturas de tela em `/images` (preencher após o laboratório na AWS)
- [ ] Enviar link + descrição no botão **Entregar Projeto** na DIO

**Descrição sugerida para entrega:**

> Repositório documentando automação S3 → Lambda → DynamoDB, com código de exemplo, configuração LocalStack e anotações do módulo de tarefas automatizadas na AWS (DIO).

---

## Recursos Utilizados

- [Amazon S3 — Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
- [AWS Lambda — Using Amazon S3 triggers](https://docs.aws.amazon.com/lambda/latest/dg/with-s3.html)
- [Amazon DynamoDB — Developer Guide](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/)
- [LocalStack — Documentação](https://docs.localstack.cloud/)
- [Automatizar S3 Object Lambda com CloudFormation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/olap-writing-cloudformation.html)

---

## Autor

**Moisés Santos de Oliveira** — [@sir-devtech](https://github.com/sir-devtech)

Projeto desenvolvido como entrega do desafio **Executando Tarefas Automatizadas com Lambda Function e S3** — [Digital Innovation One](https://www.dio.me/).
