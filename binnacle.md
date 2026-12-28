# Diário de bordo

Anotações do andamento do Tech Challenge da Fase 4. É a trilha de decisões do projeto (a parte de governança pede responsáveis e decisões registradas) e a fonte para o README e o vídeo.

Organizado por **dia**: o estado atual é sempre a última entrada. Cada entrada traz o que foi feito e, quando houver, **Decisões** e **Em aberto**.

---

## 14/12/2026 - German

Comecei o Stage 0 pela base: projeto Python com `uv`, DVC com remoto no Google Drive e os dados brutos versionados. Dois PRs mergeados na `develop`: #1 (`chore:` setup do projeto) e #2 (`data:` ponteiros do DVC).

### Projeto com uv

- Python **3.12** fixado em `.python-version`.
- `pyproject.toml` com o DVC no grupo `dev` (`dvc[gdrive]>=3.67` e `pyopenssl>=25`, a mesma correção de compatibilidade com o `cryptography` que precisamos na Fase 3).
- `uv.lock` resolvido para Windows, Linux e macOS, só com o PyPI público (conferi: os 115 pacotes vêm de `pypi.org`).
- `.gitattributes` forçando LF em todos os arquivos de texto. Na Fase 3 os `.sh` quebraram no Windows por causa de CRLF.
- `.gitignore`: mantive o modelo de Python do GitHub e acrescentei `.env.*` (com exceção para `.env.example`), os arquivos locais do MLflow (`mlflow.db`, `mlruns/`, `mlartifacts/`) e pastas de IDE.

O repositório local fica em `C:\dev\tech-challenge-04`, **fora do OneDrive**: o cache do DVC guarda uma segunda cópia do `loan.csv` (1,2 GB) e o OneDrive tentaria sincronizar tudo isso, além de travar arquivos em uso.

### Dados no DVC

- `data/raw/loan.csv` (1,2 GB, 2.260.668 linhas) e `data/raw/LCDataDictionary.xlsx` versionados com DVC. No Git ficam só os ponteiros `.dvc`.
- Remoto `gdrive_storage`: subpasta **`fase4`** dentro da pasta do Drive que já usamos como remoto na Fase 3. Os objetos da Fase 3 continuam em `files/`, ao lado.
- `dvc push` feito e conferido: `dvc status -c` responde que cache e remoto estão em sincronia.

Os Parquet de referência e de produção **não** estão no remoto ainda: eles vão sair do script da base de treino (`make data`), como etapas do `dvc.yaml`.

### Três problemas no caminho

1. **`uv lock` falhava** ao tentar resolver para PyPy no Windows: o `pywin32`, dependência do DVC, não tem versão para PyPy. Restringi o `[tool.uv] environments` ao CPython, que é o que usamos. O `uv add` também tinha gravado `dvc>=2.13.0` como piso, o que deixaria instalar um DVC 2.x; subi para `>=3.67`.
2. **`dvc push` com `invalid_grant`.** O token do Google fica salvo por client ID em `%LOCALAPPDATA%\pydrive2fs\Cache\<client_id>\default.json`. Como o cliente OAuth é o mesmo da Fase 3, o DVC achou o token antigo, que já tinha expirado (app em modo teste: 7 dias). Tirei o arquivo do lugar, rodei o push de novo e o navegador abriu para um login novo.
3. **"Confirm ... exists and you can access it".** O DVC **não cria** a pasta de destino do remoto (`gdrive://<id>/fase4`): ela precisa existir antes. Criei a subpasta `fase4` pela API do Drive; depois disso o push subiu os 2 arquivos.

### Decisões

- **Remoto numa subpasta própria**, não na raiz da pasta da Fase 3: além de separar os dados das duas fases, evita que um `dvc gc --cloud` rodado aqui apague os objetos da Fase 3, que este projeto não referencia.
- **Credenciais só em `.dvc/config.local`**, que o `.dvc/.gitignore` mantém fora do Git. Telemetria do DVC desligada só na minha máquina (também no `config.local`).
- **Fluxo de branches:** `main` = entrega (já está protegida), `develop` = integração, uma branch por tarefa a partir da `develop`, com PR. Branch mergeada é apagada.

### Para alinhar com o Fellipe

1. **Setup do DVC na tua máquina** (o client ID e o secret são os do cliente OAuth da Fase 3; o primeiro `dvc pull` abre o navegador):

   ```powershell
   git clone https://github.com/GerBru/ml-engineering-04.git
   cd ml-engineering-04
   git checkout develop
   uv sync --group dev
   uv run dvc remote modify --local gdrive_storage gdrive_client_id "<id>"
   uv run dvc remote modify --local gdrive_storage gdrive_client_secret "<secret>"
   uv run dvc pull
   ```

   Se der `invalid_grant`, é o token da Fase 3 vencido: tira o `default.json` da pasta do `pydrive2fs` e roda de novo.
2. **Ordem para alterar dado:** `dvc add` → commit do `.dvc` → `dvc push` → `git push`. Sem o `dvc push`, quem recebe o ponteiro não consegue fazer `dvc pull`.
3. **Prefixos de commit** (lista do plano): `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `build`, `data`. O hook de `commit-msg` no pre-commit é teu no Stage 0.

### Em aberto

- Proteção da `develop` e exclusão automática de branch depois do merge.
- CI no GitHub Actions (lint + pytest).
- Base de treino (`make data`): referência de 2013, 8 lotes de produção (2014T1 a 2015T4) e `manifest.json` com os hashes.
- Juntos: lista de features, definição do alvo e esquema do `drift_<lote>.json`.

---

## 19/12/2026 - German

Escopo reduzido aos requisitos obrigatórios do enunciado.

- `README.md` com a checklist de entrega: só o que o enunciado pede, incluindo o vídeo STAR.

### Decisões

- **Sem extras:** saem CI, testes automatizados, pre-commit, Makefile, Docker, Prometheus/Grafana, `dvc.yaml` e `manifest.json`. O prazo é curto.
- **Ficam** `uv` e DVC, que já estavam prontos, além do fluxo de branches com PR e dos commits semânticos (requisito do enunciado).
- **Prefixos de commit:** `feat`, `fix`, `docs`, `refactor`, `chore`, `data`.
- **Divisão da dupla pelo ponto forte de cada um** (antes era pelo ponto fraco, para aprender; o prazo não permite mais): German fica com modelagem, drift, governança/LGPD, análise causal e roteiro do vídeo; Fellipe com ingestão, contrato Pandera, runner, MLflow, alertas e arquitetura.

### Em aberto

- Script de ingestão (Fellipe): referência de 2013 e 8 lotes de produção (2014T1 a 2015T4).
- Seção do modelo no `config.yaml` (German): alvo, features e colunas removidas.

---

## 28/12/2026 - German

Seção do modelo no `config.yaml`: alvo, recorte e as 20 features (16 numéricas, 4 categóricas). Recorte: 36 meses, só pedidos individuais, desfecho final; 100.422 empréstimos em 2013 e 445 mil de 2014 a 2015.

Rascunho da governança no README: PII, base legal, retenção e vieses. A análise causal tem as primeiras evidências; o resto espera os resultados do drift.

Baseline: `training/train.py` (treino, SHAP e registro no MLflow) e `src/credit_monitor/model.py` (`predict_proba`). Testado com uma referência provisória fora do repositório; o modelo oficial sai quando a ingestão estiver pronta.

### Decisões

- **Só atributos da concessão.** Colunas pós-concessão saem por vazamento; um XGBoost rápido com as 20 features dá AUC de 0,678 na validação de 2013, sem sinal de vazamento.
- **`grade` fica nos dados, fora do modelo:** repete a informação do `int_rate` e é usada no contrato e na análise causal.
- **`initial_list_status` fora:** é política do Lending Club, passa de 27% para 59% de `w` entre 2013 e 2015 e não melhora o AUC.
- **Redundantes fora** (|Spearman| > 0,8 com uma feature mantida), como `installment` e `tot_hi_cred_lim`.

### Para a análise causal

- Sem simulação, o AUC por trimestre fica estável (0,68 a 0,70), mas o modelo subestima o risco cada vez mais: em 2015T4 o default real é 14,7% e o previsto, 10,1%. O drift natural aparece na calibração, não no AUC.
