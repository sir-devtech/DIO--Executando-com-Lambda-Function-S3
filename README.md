# Executando Tarefas Automatizadas com Lambda Function e S3

> **Trilha:** Fundamentos de Cloud com AWS — DIO  
> **Módulo 11:** Automação e DevOps na AWS  
> **Repositório:** [github.com/sir-devtech/DIO--Executando-com-Lambda-Function-S3](https://github.com/sir-devtech/DIO--Executando-com-Lambda-Function-S3)

---

## Sobre o Projeto

Este repositório consolida minha experiência prática com **automação de tarefas na AWS** usando **Amazon S3**, **AWS Lambda** e **Amazon DynamoDB**, incluindo testes locais com **LocalStack**.

O fluxo central do laboratório é: um arquivo enviado ao S3 dispara automaticamente uma função Lambda, que processa o conteúdo e registra metadados no DynamoDB — sem intervenção manual.

### Recursos provisionados (AWS)

| Recurso | Nome | Região |
|---------|------|--------|
| S3 Bucket | `dio-lambda-uploads-moises` | `us-east-1` |
| Lambda | `processador-s3-upload` | `us-east-1` |
| DynamoDB | `ArquivosProcessados` (PK: `file_id`) | `us-east-1` |
| IAM Role | `processador-s3-upload-role-ys6vozoo` | global |
| Política inline | `S3DynamoDBAccess` | — |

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
aws s3 mb s3://dio-lambda-uploads-moises --region us-east-1
```

No console: **S3 → Criar bucket →** nome único, região `us-east-1`, bloqueio de acesso público ativado.

### 2. Criar tabela DynamoDB

```bash
aws dynamodb create-table \
  --table-name ArquivosProcessados \
  --attribute-definitions AttributeName=file_id,AttributeType=S \
  --key-schema AttributeName=file_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region us-east-1
```

### 3. Criar função Lambda

- Runtime: **Python 3.12**
- Código: ver [`lambda/handler.py`](lambda/handler.py)
- Variáveis de ambiente:

| Variável | Valor |
|----------|--------|
| `TABLE_NAME` | `ArquivosProcessados` |

### 4. Configurar trigger S3 na Lambda

**Lambda → Configuração → Gatilhos → Adicionar gatilho:**

- Origem: **S3**
- Bucket: `dio-lambda-uploads-moises`
- Evento: **todos os eventos de criação de objetos**
- Prefixo: `uploads/`

### 5. Permissões IAM

Na **role de execução** da Lambda (`processador-s3-upload-role-ys6vozoo`), criar política inline `S3DynamoDBAccess` com:

- `s3:GetObject` no bucket
- `dynamodb:PutItem` na tabela

Exemplo em [`iam/policy-exemplo.json`](iam/policy-exemplo.json).

> **Nota:** `s3:HeadObject` não é uma ação IAM válida — o `HeadObject` da API é coberto por `s3:GetObject`.

### 6. Testar o fluxo

```bash
aws s3 cp movimentacoes_estoque.xlsx s3://dio-lambda-uploads-moises/uploads/movimentacoes_estoque.xlsx

aws dynamodb scan --table-name ArquivosProcessados --region us-east-1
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

Capturas de tela do fluxo completo executado na AWS (`us-east-1`).

### Amazon S3

Lista de buckets com `dio-lambda-uploads-moises` criado:

![Bucket S3 na lista de buckets](images/Captura%20de%20tela%202026-05-30%20093049.png)

Upload do arquivo `movimentacoes_estoque.xlsx` na pasta `uploads/`:

![Upload de arquivo no S3](images/Captura%20de%20tela%202026-05-30%20094933.png)

Upload concluído com sucesso:

![Upload bem-sucedido no S3](images/Captura%20de%20tela%202026-05-30%20095312.png)

### AWS Lambda

Função `processador-s3-upload` criada (Python 3.12):

![Lista de funções Lambda](images/Captura%20de%20tela%202026-05-30%20093458.png)

Editor de código da função:

![Código da função Lambda](images/Captura%20de%20tela%202026-05-30%20093528.png)

Variável de ambiente `TABLE_NAME`:

![Variáveis de ambiente da Lambda](images/Captura%20de%20tela%202026-05-30%20093736.png)

Gatilho S3 adicionado com sucesso:

![Gatilho S3 configurado na Lambda](images/Captura%20de%20tela%202026-05-30%20094544.png)

Detalhes do gatilho (`s3:ObjectCreated:*`, prefixo `uploads/`):

![Detalhes do gatilho S3](images/Captura%20de%20tela%202026-05-30%20095410.png)

### IAM

Role de execução da Lambda:

![Role IAM da função Lambda](images/Captura%20de%20tela%202026-05-30%20094116.png)

Política inline `S3DynamoDBAccess` criada:

![Política S3 e DynamoDB anexada à role](images/Captura%20de%20tela%202026-05-30%20094349.png)

### Amazon DynamoDB

Tabela `ArquivosProcessados` ativa:

![Tabela DynamoDB criada](images/Captura%20de%20tela%202026-05-30%20095434.png)

Scan com 2 itens registrados após os uploads (fluxo S3 → Lambda → DynamoDB validado):

![Itens registrados no DynamoDB](images/Captura%20de%20tela%202026-05-30%20095618.png)

---

## Insights e Lições Aprendidas

Principais aprendizados documentados em [`docs/anotacoes.md`](docs/anotacoes.md):

- **Event-driven:** S3 + Lambda elimina polling e reduz custo operacional.
- **Idempotência:** o mesmo arquivo pode gerar eventos duplicados — usar `file_id` único (ex.: ETag + key).
- **IAM least privilege:** conceder apenas as ações necessárias (S3 read + DynamoDB write).
- **LocalStack:** acelera o ciclo de desenvolvimento antes de deploy na AWS real.
- **Região:** manter bucket, Lambda e DynamoDB na **mesma região** (`us-east-1` neste lab) para menor latência.
- **IAM:** políticas na **role de execução**, não em “Adicionar permissões” da Lambda (política de recurso).

---

## Checklist de Entrega (DIO)

- [x] Repositório público no GitHub
- [x] `README.md` detalhado
- [x] Arquivos de código e documentação complementar
- [x] Capturas de tela em `/images`
- [ ] Enviar link + descrição no botão **Entregar Projeto** na DIO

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
