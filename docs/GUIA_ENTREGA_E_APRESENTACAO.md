# Guia de Execução no GitHub, Entrega no Moodle e Apresentação — CheckMate_DevOps

**Integrantes do trio:**
- Samuel Rodrigues de Sousa
- Patrício Luca
- Gabriel Prado

> **Fluxo de colaboração adotado (Opção 2 — Revisão e Aprovação de PRs no GitHub):** As branches já estão publicadas no repositório `https://github.com/Samuelrsouzaa/CheckMate_DevOps`. Após adicionar **Patrício Luca** e **Gabriel Prado** como colaboradores em `Settings -> Collaborators`, o trio abre os Pull Requests e cada colega entra pelo próprio GitHub (PC ou celular) para revisar os arquivos e aprovar/comentar os PRs antes do merge.

---

## 1. Branches do repositório

| Branch | Objetivo | Arquivos alterados |
|---|---|---|
| `main` | Base estável com API limpa (sem frontend), `Dockerfile` multi-stage *non-root*, `docker-compose.yml`, `.env.example`, `.github/workflows/ci-cd.yml`, slides HTML e guia | Base do projeto |
| `feat/observability-health-logs` | **PR #1 (revisão: Gabriel Prado):** Adiciona `GET /health` (com checagem real do banco), logs estruturados em JSON, header `X-Request-ID`, corrige rota raiz duplicada e adiciona 5 testes de observabilidade | `app/core/logging_config.py`, `app/main.py`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci-cd.yml`, `tests/test_observability.py` |
| `feat/priority-validation-ci-demo` | **PR #2 (revisão: Patrício Luca — Falha Real Controlada):** Adiciona testes de validação do campo `priority` em tarefas. O teste `test_create_task_rejects_invalid_priority` falha de propósito porque o schema ainda aceita qualquer string | `tests/test_priority_validation.py` |
| `docs/complete-devops-docs` | **PR #3 (documentação final):** Atualiza o `README.md` completo cobrindo todos os 10 requisitos da disciplina | `README.md` |

> As 3 branches editam arquivos completamente diferentes entre si, garantindo **zero conflitos de merge**.

---

## 2. Passo a passo para os Pull Requests e evidências reais no GitHub

### 2.1. Convidar Patrício Luca e Gabriel Prado como colaboradores
1. Acesse `https://github.com/Samuelrsouzaa/CheckMate_DevOps/settings/access`.
2. Clique em **Add people** e convide os usuários do GitHub de **Patrício Luca** e **Gabriel Prado**.
3. Peça para ambos aceitarem o convite pelo link que chega no GitHub/e-mail.

### 2.2. Abrir e aprovar o PR #1 (`feat/observability-health-logs`)
1. Abra: `https://github.com/Samuelrsouzaa/CheckMate_DevOps/compare/main...feat/observability-health-logs?expand=1`
2. Título sugerido: `feat: add /health endpoint, structured JSON logs and container healthchecks`.
3. Crie o PR, aguarde o check do GitHub Actions ficar **verde** (30 testes passando + smoke test em `/health`).
4. Envie o link do PR #1 para **Gabriel Prado** revisar em **Files changed → Review changes → Approve** (ou comentar aprovando) e depois clique em **Merge pull request** -> **Confirm merge**.

### 2.3. Abrir o PR #2 (`feat/priority-validation-ci-demo`) — Falha Controlada e Correção
1. Abra: `https://github.com/Samuelrsouzaa/CheckMate_DevOps/compare/main...feat/priority-validation-ci-demo?expand=1`
2. Título sugerido: `test: validate allowed task priority values (HIGH, MED, LOW)`.
3. Crie o PR e aguarde o workflow executar:
   - O job **`Testes, Validação e Segurança`** vai **FALHAR** em `pytest` porque `test_create_task_rejects_invalid_priority` envia `priority="INVALIDA"` e a API retorna `201` em vez de `422`.
   - O job **`Build, Segurança da Imagem e Publicação (GHCR)`** será automaticamente bloqueado (`skipped`) por causa de `needs: ci`.
4. **Salve o link e tire um print dessa execução com falha** (evidência obrigatória do requisito 3!).
5. Envie o link do PR #2 para **Patrício Luca** comentar/revisar apontando a falha detectada no CI.
6. Aplique a correção localmente na branch `feat/priority-validation-ci-demo`:
   ```powershell
   git checkout feat/priority-validation-ci-demo
   ```
   Edite `app/schemas/task.py`:
   - Altere a linha 2 para:
     ```python
     from typing import Literal, Optional, List
     ```
   - Altere a linha 10 dentro de `TaskBase` para:
     ```python
     priority: Optional[Literal["HIGH", "MED", "LOW"]] = "MED"
     ```
   Rode os testes localmente e envie o commit de correção:
   ```powershell
   .\.venv\Scripts\pytest.exe -v
   git add app/schemas/task.py
   git commit -m "fix: restrict task priority schema to HIGH, MED, or LOW"
   git push
   ```
7. Volte ao **PR #2** no GitHub:
   - O workflow executará novamente e ficará **VERDE**.
   - **Salve o link e tire um print da execução corrigida com sucesso!**
   - Após a aprovação, clique em **Merge pull request** -> **Confirm merge**.

### 2.4. Atualizar evidências no `README.md` e fazer merge do PR #3 (`docs/complete-devops-docs`)
1. Opcional: atualize os marcadores `<INSERIR_LINK_...>` na seção **Evidências do Pipeline (GitHub Actions)** do `README.md` na branch `docs/complete-devops-docs` com os links reais das runs de falha e sucesso e dê `git push`.
2. Abra: `https://github.com/Samuelrsouzaa/CheckMate_DevOps/compare/main...docs/complete-devops-docs?expand=1`
3. Aguarde o CI verde, peça a revisão do trio e clique em **Merge pull request**.

### 2.5. Publicar a tag de versão `v1.0.0` e liberar o pacote GHCR como público
```powershell
git checkout main
git pull origin main
git tag v1.0.0
git push origin v1.0.0
```
Quando o workflow da tag `v1.0.0` terminar:
1. Abra a página inicial do repositório no GitHub -> clique em **Packages** (barra lateral direita) -> **`checkmate_devops`**.
2. Vá em **Package settings** -> **Danger Zone** -> **Change visibility** -> selecione **Public**.
3. Copie a URL do pacote (`ghcr.io/samuelrsouzaa/checkmate_devops:v1.0.0`) para incluir no PDF de evidências e no Moodle.

---

## 3. Demonstração local de Deploy, Atualização, Rollback e Observabilidade

### 3.1. Preparar ambiente e subir o stack com Docker Compose
No PowerShell (com o Docker Desktop aberto):

```powershell
Copy-Item .env.example .env
# Opcional: edite .env para definir POSTGRES_PASSWORD e SECRET_KEY
docker compose pull
docker compose up -d --no-build
```

> Caso o pacote GHCR ainda esteja privado ou queira testar offline a partir do código local, use `docker compose up -d --build`.

Verifique os containers em execução e a saúde da API:
```powershell
docker compose ps
Invoke-RestMethod http://localhost:8000/health
docker compose logs --tail=30 api
```

### 3.2. Demonstrar atualização de versão e Rollback
1. **Atualização (ex.: para `v1.0.0`):**
   - No `.env`, defina `APP_TAG=v1.0.0`.
   - Execute:
     ```powershell
     docker compose pull api
     docker compose up -d --no-build api
     ```
2. **Rollback (retorno para tag anterior estável, ex.: `sha-<hash_anterior>`):**
   - No `.env`, altere `APP_TAG=sha-<hash_anterior>`.
   - Execute:
     ```powershell
     docker compose pull api
     docker compose up -d --no-build api
     Invoke-RestMethod http://localhost:8000/health
     ```

### 3.3. Demonstrar identificação de falha pós-implantação
1. Simule queda do banco de dados:
   ```powershell
   docker compose stop db
   ```
2. Consulte `/health` e observe o retorno HTTP **503 Service Unavailable** e o log `ERROR` estruturado em JSON:
   ```powershell
   curl.exe -i http://localhost:8000/health
   docker compose logs --tail=20 api
   ```
3. Restaure o banco e valide a recuperação:
   ```powershell
   docker compose start db
   Invoke-RestMethod http://localhost:8000/health
   ```

---

## 4. Checklist de entrega individual no Moodle (obrigatório para os 3!)

> **Atenção:** **Samuel Rodrigues de Sousa**, **Patrício Luca** e **Gabriel Prado** devem acessar o Moodle com suas próprias contas e enviar os mesmos links e documentos individualmente.

Cada integrante deve anexar/informar:
1. **Link do repositório GitHub:** `https://github.com/Samuelrsouzaa/CheckMate_DevOps`
2. **Link do artefato Docker publicado:** `https://github.com/Samuelrsouzaa/CheckMate_DevOps/pkgs/container/checkmate_devops` (tag `ghcr.io/samuelrsouzaa/checkmate_devops:v1.0.0`)
3. **Documento PDF de evidências** contendo:
   - Identificação dos 3 integrantes e descrição breve do **CheckMate API**.
   - Stack tecnológica utilizada.
   - Estratégia de versionamento (GitHub Flow, branches `feat/*` e `docs/*`, Pull Requests com revisão/aprovação do trio e commits organizados).
   - Explicação do pipeline CI/CD (`.github/workflows/ci-cd.yml`) e das verificações DevSecOps (`pip-audit`, Trivy, container *non-root*, secrets/variáveis externas).
   - **Capturas de tela + links** da **execução com falha** no PR #2 (`test_create_task_rejects_invalid_priority`), explicando a causa (`app/schemas/task.py` aceitava string livre) e a correção aplicada (`Literal["HIGH", "MED", "LOW"]`).
   - **Capturas de tela + links** da **execução bem-sucedida** após a correção e da publicação da imagem no GHCR (`v1.0.0`).
   - Estratégia de deploy local com `docker compose`, procedimento de atualização/rollback por tag e evidência do endpoint `/health` + logs JSON detectando falha com `db` parado.
4. **Material de apresentação:** `docs/apresentacao-slides.html` (pode salvar em PDF pelo botão **Salvar PDF**).

---

## 5. Roteiro sugerido da apresentação (divisão entre os 3 integrantes)

| Integrante | Parte da apresentação | Pontos-chave para demonstrar |
|---|---|---|
| **Samuel Rodrigues de Sousa** | Aplicação + Git/Colaboração | Objetivo do CheckMate (gestão de checklists e tarefas), remoção do frontend para focar na API REST, Swagger `/docs`, regras de negócio e estratégia GitHub Flow com branches, Pull Requests e revisões do trio. |
| **Patrício Luca** | Pipeline CI/CD + Testes Automatizados + Falha Controlada | Etapas do `.github/workflows/ci-cd.yml` (checkout, venv, `compileall`, `pytest`, artefato JUnit XML), apresentação das categorias de testes (32 casos) e demonstração da falha real no PR #2 seguida da correção no schema. |
| **Gabriel Prado** | Artefato Docker, Deploy/Rollback, DevSecOps e Observabilidade | `Dockerfile` multi-stage com `appuser` (*non-root*), `pip-audit` e Trivy, publicação versionada no GHCR (`v1.0.0` / `sha-*`), deploy com `docker compose`, rollback por `APP_TAG`, `/health` e detecção de queda do Postgres via logs JSON. |
