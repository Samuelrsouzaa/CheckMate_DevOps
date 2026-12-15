# CheckMate API — Integração DevOps

[![CI/CD - CheckMate DevOps](https://github.com/Samuelrsouzaa/CheckMate_DevOps/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/Samuelrsouzaa/CheckMate_DevOps/actions/workflows/ci-cd.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688.svg)
![PostgreSQL 15](https://img.shields.io/badge/PostgreSQL-15-336791.svg)
![Docker](https://img.shields.io/badge/Docker-GHCR-2496ED.svg)

API REST para **organização de estudos e produtividade pessoal** por meio de **checklists, tarefas, prioridades e tags**, reaproveitada do projeto CheckMate (sem frontend) com foco total no ciclo completo de **DevOps e DevSecOps**: versionamento colaborativo, integração contínua (CI), testes automatizados, varredura de segurança, conteinerização, publicação de artefatos no GHCR, entrega/implantação reproduzível com rollback e observabilidade.

---

## 1. Integrantes do Trio

- **Samuel Rodrigues de Sousa**
- **Patrício Luca**
- **Gabriel Prado**

---

## 2. Descrição da Aplicação e Endpoints da API

O CheckMate permite cadastrar usuários, autenticar via **JWT**, gerenciar checklists e tarefas com isolamento completo entre contas (um usuário não acessa registros de outro) e acompanhar métricas no dashboard.

### Principais regras de negócio
- **Autenticação e senha:** hash seguro com `bcrypt` e validação de senha mínima (8 caracteres).
- **Isolamento por conta:** consultas e alterações em checklists/tarefas de outro usuário retornam `404`.
- **Limite por conta:** máximo de 50 checklists ativos (`403` ao exceder).
- **Proteção contra exclusão acidental:** checklist não pode ser excluído enquanto possuir tarefas pendentes (`400`).
- **Soft delete:** exclusão de tarefa preenche `deletedAt` e oculta o item das listagens.
- **Conclusão e prioridade:** marcar tarefa como `DONE` preenche `completedAt`; prioridades válidas são `HIGH`, `MED` e `LOW`.

### Endpoints disponíveis

| Método | Rota | Autenticação | Descrição |
|---|---|---|---|
| `GET` | `/` | Pública | Informações básicas da API |
| `GET` | `/health` | Pública | Verificação de saúde da API e conectividade com o banco (`200` ou `503`) |
| `POST` | `/api/auth/register` | Pública | Cadastro de usuário |
| `POST` | `/api/auth/login` | Pública | Autenticação OAuth2/JWT |
| `GET` | `/api/checklists/` | Bearer JWT | Lista checklists do usuário autenticado |
| `POST` | `/api/checklists/` | Bearer JWT | Cria novo checklist |
| `PUT` | `/api/checklists/{id}` | Bearer JWT | Atualiza ou arquiva checklist |
| `DELETE` | `/api/checklists/{id}` | Bearer JWT | Remove checklist sem pendências |
| `GET` | `/api/tasks/checklist/{id}` | Bearer JWT | Lista tarefas ativas de um checklist |
| `POST` | `/api/tasks/` | Bearer JWT | Cria tarefa |
| `PUT` | `/api/tasks/{id}` | Bearer JWT | Atualiza tarefa (status, prioridade, título) |
| `DELETE` | `/api/tasks/{id}` | Bearer JWT | Move tarefa para lixeira (*soft delete*) |
| `GET` | `/api/tags/` | Bearer JWT | Lista tags do usuário |
| `POST` | `/api/tags/` | Bearer JWT | Cria tag |
| `GET` | `/api/dashboard/` | Bearer JWT | Retorna métricas de tarefas (total, concluídas, pendentes e atrasadas) |

---

## 3. Tecnologias e Ferramentas Utilizadas

| Categoria | Ferramentas |
|---|---|
| **Backend e API** | Python 3.12, FastAPI, Uvicorn, Pydantic v2, Pydantic Settings |
| **Banco de Dados e Migrações** | PostgreSQL 15 (produção/Docker), SQLite em memória (testes), SQLAlchemy, Alembic |
| **Autenticação** | PyJWT (HS256), `bcrypt`, OAuth2 Password Bearer |
| **Testes Automatizados** | `pytest`, `httpx` (`TestClient`), relatório JUnit XML |
| **CI/CD e Registry** | GitHub Actions, GitHub Container Registry (`ghcr.io`), `docker/metadata-action` |
| **Conteinerização e Deploy** | Docker (build multi-stage *non-root*), Docker Compose |
| **Segurança (DevSecOps)** | `pip-audit` (CVEs em dependências Python), Trivy (scan da imagem Docker), `.env` externo |
| **Observabilidade** | Endpoint `/health`, logs estruturados em JSON (`stdout`), header `X-Request-ID` |

---

## 4. Instruções para Executar e Testar a API

### 4.1. Execução via Docker Compose (ambiente reproduzível)

**Pré-requisitos:** Docker Desktop (ou Docker Engine + Compose v2) e Git.

```bash
git clone https://github.com/Samuelrsouzaa/CheckMate_DevOps.git
cd CheckMate_DevOps
cp .env.example .env   # PowerShell: Copy-Item .env.example .env
```

Ajuste `POSTGRES_PASSWORD` e `SECRET_KEY` no arquivo `.env` e suba os serviços:

```bash
docker compose up -d --build
```

> Ao subir o container `api`, o script `docker-entrypoint.sh` executa automaticamente `alembic upgrade head` antes de iniciar o `uvicorn`.

### 4.2. Execução local sem Docker (desenvolvimento)

```bash
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 4.3. Testando os endpoints manualmente

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`
- **Healthcheck:** `curl -i http://localhost:8000/health`

Exemplo rápido de cadastro, login e criação de checklist via `curl`:

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Aluno DevOps","email":"aluno@ceub.br","password":"SenhaForte123"}'

TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -d "username=aluno@ceub.br&password=SenhaForte123" | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -X POST http://localhost:8000/api/checklists/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Integração DevOps"}'
```

---

## 5. Estratégia de Versionamento e Organização das Branches

O projeto adota **GitHub Flow**, mantendo `main` sempre estável e implantável:

- **`main`:** branch principal protegida logicamente pelo pipeline de CI; recebe alterações apenas via **Pull Request**.
- **Branches de funcionalidade/documentação:**
  - `feat/observability-health-logs` — implementação de `/health`, logs JSON estruturados e `X-Request-ID`.
  - `feat/priority-validation-ci-demo` — testes de validação de prioridade e demonstração de falha controlada + correção no CI.
  - `docs/complete-devops-docs` — consolidação deste `README.md`.
- **Padrão de commits e colaboração do trio:** mensagens descritivas no estilo *Conventional Commits* (`feat:`, `fix:`, `test:`, `docs:`, `chore:`), com revisão e aprovação direta dos Pull Requests no GitHub por **Samuel Rodrigues de Sousa**, **Patrício Luca** e **Gabriel Prado**.

---

## 6. Pipeline de CI/CD (GitHub Actions)

O workflow [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) é disparado automaticamente em eventos `push` (branch `main` e tags `v*`) e `pull_request` (para `main`).

### Etapas implementadas

1. **Job `ci` — Testes, Validação e Segurança:**
   - **Checkout (`actions/checkout@v4`):** obtenção do código-fonte.
   - **Setup Python 3.12 (`actions/setup-python@v5`):** preparação do ambiente com cache de `pip`.
   - **Dependências:** criação de `.venv` e instalação de `requirements.txt` + `pip-audit`.
   - **Validação/Compilação (`python -m compileall -q app tests`):** verifica sintaxe de todos os módulos antes dos testes.
   - **Testes automatizados (`pytest -v --junitxml=test-results.xml`):** executa a suíte completa; qualquer falha aborta o pipeline e bloqueia o job seguinte.
   - **Artefato de relatório (`actions/upload-artifact@v4`):** salva `test-results.xml` para auditoria mesmo em caso de falha.
   - **Auditoria de dependências (`pip-audit -r requirements.txt`):** verifica CVEs conhecidas nos pacotes Python.

2. **Job `build-and-publish` (`needs: ci`) — Artefato Docker, Segurança e Registry:**
   - **Buildx & Metadata (`docker/setup-buildx-action@v3`, `docker/metadata-action@v5`):** gera tags rastreáveis (`sha-<commit>`, versão SemVer em tags `v*` e `latest` na `main`).
   - **Build Docker (`docker/build-push-action@v6`):** constrói a imagem `checkmate-api:ci` a partir do `Dockerfile`.
   - **Smoke Test:** sobe o container gerado e valida `GET /` e `GET /health` via `curl` antes de publicar.
   - **Scan de imagem (`aquasecurity/trivy-action@v0.36.0`):** analisa vulnerabilidades `CRITICAL` e `HIGH` na imagem construída.
   - **Publicação no GHCR:** em pushes na `main` ou tags `v*`, autentica com `GITHUB_TOKEN` (`docker/login-action@v3`) e publica a imagem versionada no GitHub Container Registry.

---

## 7. Testes Automatizados

A suíte utiliza **pytest** com banco **SQLite em memória** (`tests/conftest.py`) e transações isoladas por caso de teste:

- **`tests/test_api.py` (4 casos):** fluxo básico de cadastro com senha fraca, login válido, validação de título curto e exclusão lógica (*soft delete*).
- **`tests/test_business_rules.py` (9 casos):** CRUD de checklists, bloqueio de exclusão com tarefas pendentes, limite de 50 checklists, `completedAt`, tags e métricas do dashboard.
- **`tests/test_security.py` (12 casos):** hash Bcrypt, não exposição de senha no JSON, rejeição de e-mail duplicado/inválido, tokens inválidos/ausentes e isolamento completo entre usuários.
- **`tests/test_observability.py` (5 casos):** resposta de `/`, `/health` saudável (`200`), `/health` degradado quando o banco falha (`503`), propagação de `X-Request-ID` e emissão de logs JSON.
- **`tests/test_priority_validation.py` (2 casos):** aceitação de `HIGH`/`MED`/`LOW` e rejeição (`422`) de prioridade inválida (caso usado para demonstrar a falha controlada e a correção no PR #2).

Para executar localmente:

```bash
pytest -v
```

---

## 8. Geração de Artefato e Conteinerização

O artefato principal é uma **imagem Docker multi-stage** construída pelo [`Dockerfile`](Dockerfile):

- **Stage `builder` (`python:3.12-slim`):** instala dependências Python isoladas em `/install`.
- **Stage `runtime` (`python:3.12-slim`):** copia apenas os pacotes compilados e o código necessário (sem ferramentas de build ou arquivos de teste filtrados pelo `.dockerignore`), cria e ativa o usuário *non-root* `appuser`, configura `HEALTHCHECK` em `/health` e inicia a API via `docker-entrypoint.sh`.

**Localização do artefato publicado:**
- Registry: **GitHub Container Registry (GHCR)**
- Imagem: `ghcr.io/samuelrsouzaa/checkmate_devops`
- Tags geradas automaticamente:
  - `ghcr.io/samuelrsouzaa/checkmate_devops:v1.0.0` (release por tag Git)
  - `ghcr.io/samuelrsouzaa/checkmate_devops:sha-<commit>` (rastreabilidade por commit)
  - `ghcr.io/samuelrsouzaa/checkmate_devops:latest` (última versão da `main`)

---

## 9. Estratégia de Entrega, Implantação, Atualização e Rollback

### Distinção das etapas no ciclo DevOps

| Etapa | Responsável | O que acontece |
|---|---|---|
| **Construção (Build)** | GitHub Actions (`build-and-publish`) | Compila dependências e gera a imagem Docker multi-stage |
| **Teste** | GitHub Actions (`ci`) + Smoke Test | Valida sintaxe, executa todos os testes `pytest`, `pip-audit` e testa `/health` no container |
| **Entrega (Delivery)** | GitHub Actions + GHCR | Publica a imagem testada e assinada com tags (`v1.0.0`, `sha-...`, `latest`) no registro |
| **Implantação (Deploy)** | Ambiente local via Docker Compose | Baixa a tag configurada em `.env` e inicia `api` + `db` (PostgreSQL) com migrations automáticas |

### Implantação a partir do artefato publicado

```bash
cp .env.example .env
# Ajuste APP_TAG=v1.0.0 (ou latest) e as credenciais no .env
docker compose pull
docker compose up -d --no-build
```

### Atualização de versão e Rollback

A versão implantada é controlada externamente pela variável `APP_TAG` no `.env`:

- **Atualizar para nova versão (ex.: `v1.1.0`):**
  1. Alterar `APP_TAG=v1.1.0` no `.env`.
  2. Executar `docker compose pull api && docker compose up -d --no-build api`.
- **Rollback para versão anterior estável (ex.: `v1.0.0` ou `sha-<hash>`):**
  1. Alterar `APP_TAG=v1.0.0` (ou a tag `sha-...` anterior) no `.env`.
  2. Executar `docker compose pull api && docker compose up -d --no-build api`.
  3. Validar retorno `"status": "ok"` em `GET /health`.

---

## 10. Segurança (DevSecOps), Observabilidade e Evidências

### Práticas de DevSecOps aplicadas
- **Zero segredos versionados:** credenciais reais ficam fora do Git (`.env` listado no `.gitignore` e modelo seguro em `.env.example`), e a autenticação no GHCR durante o pipeline usa exclusivamente `${{ secrets.GITHUB_TOKEN }}`.
- **Container *non-root* e superfície reduzida:** build multi-stage sem compiladores no runtime e execução sob o usuário `appuser` (sem privilégios de `root`).
- **Verificações automatizadas no CI:** `pip-audit` analisa vulnerabilidades conhecidas nas bibliotecas Python e o **Trivy** escaneia camadas da imagem Docker.

### Observabilidade e detecção de falhas pós-deploy
- **`GET /health`:** executa `SELECT 1` no PostgreSQL e retorna HTTP `200` (`status: "ok"`, `database: "connected"`, `version`, `uptime_seconds`) ou HTTP `503` (`status: "degraded"`, `database: "unreachable"`) caso o banco caia.
- **Logs estruturados em JSON + `X-Request-ID`:** cada requisição HTTP gera log JSON em `stdout` com `timestamp`, `level`, `method`, `path`, `status_code`, `duration_ms` e `request_id`.
- **Como identificar falha após implantação:** ao parar o serviço do banco (`docker compose stop db`), o endpoint `/health` passa a responder `503`, o `HEALTHCHECK` do Docker marca o container como `unhealthy` e os logs da API registram o evento `ERROR` em JSON (`docker compose logs -f api`).

### Evidências do Pipeline (GitHub Actions)

| Execução | Contexto | Status | Causa / Correção / Link |
|---|---|---|---|
| **Sucesso inicial (`main`)** | Push da base configurada no GitHub | Sucesso | Build, 25 testes, `pip-audit`, Trivy e push GHCR (`<INSERIR_LINK_RUN_MAIN>`) |
| **Falha controlada (PR #2)** | Branch `feat/priority-validation-ci-demo` | Falha | `test_create_task_rejects_invalid_priority` falhou (`201 != 422`) pois `app/schemas/task.py` aceitava qualquer string em `priority` (`<INSERIR_LINK_RUN_FALHA>`) |
| **Correção e sucesso (PR #2)** | Commit `fix:` em `app/schemas/task.py` | Sucesso | Restrição para `Literal["HIGH", "MED", "LOW"]` fez todos os testes passarem e liberou o build (`<INSERIR_LINK_RUN_SUCESSO>`) |
| **Pacote publicado (`v1.0.0`)** | Tag `v1.0.0` no GHCR | Publicado | `ghcr.io/samuelrsouzaa/checkmate_devops:v1.0.0` (`<INSERIR_LINK_PACOTE_GHCR>`) |

---

## Material de Apresentação e Roteiro

- **Slides interativos com roteiro do trio:** [`docs/apresentacao-slides.html`](docs/apresentacao-slides.html) (abra no navegador para apresentar com atalhos de teclado e salvar em PDF).
- **Guia completo de execução, entrega no Moodle e apresentação:** [`docs/GUIA_ENTREGA_E_APRESENTACAO.md`](docs/GUIA_ENTREGA_E_APRESENTACAO.md).
