A arquitetura final desta etapa pode ser representada da seguinte maneira:

```text
                    WINDOWS
                       |
                       |
                Docker Desktop
                     WSL 2
                       |
                Docker Engine
                       |
                 Docker Compose
                       |
             Rede interna Docker
                       |
          +------------+------------+
          |                         |
          |                         |
    MLflow Server              FastAPI
     Container                 Container
          |                         |
          |                         |
     Porta 5000                Porta 8000
          |                         |
          |                         |
   SQLite + MLruns          API + Modelo
          |                         |
          +------------+------------+
                       |
                 Volumes Docker
                       |
             Persistência no Windows


Acesso pelo navegador:


MLflow UI:
http://localhost:5000

FastAPI Swagger:
http://localhost:8001/docs
```

> A porta interna da API é `8000`, mas a porta publicada no Windows é `8001`. A comunicação entre os serviços ocorre pela rede interna do Docker Compose, utilizando o nome `mlflow` para localizar o servidor MLflow.

## Principais comandos utilizados no PowerShell:

**Verificar Docker:**

```powershell
docker --version
docker compose version
```

**Verificar WSL:**

```powershell
wsl --list --verbose
```

**Validar a configuração do Compose:**

```powershell
docker compose config
```

**Construir as imagens:**

```powershell
docker compose build
```

**Iniciar os serviços:**

```powershell
docker compose up -d
```

**Recriar os containers:**

```powershell
docker compose up -d --force-recreate
```

**Verificar os containers:**

```powershell
docker compose ps
```

**Visualizar os logs:**

```powershell
docker compose logs
```

**Visualizar logs de um serviço específico:**

```powershell
docker compose logs mlflow
docker compose logs api
```

**Acompanhar os logs em tempo real:**

```powershell
docker compose logs -f
```

**Parar os serviços:**

```powershell
docker compose down
```

O comando `docker compose down` interrompe e remove os containers e a rede criada pelo Compose, mas não remove os diretórios locais utilizados como volumes.

Não utilizar `docker compose down -v` indiscriminadamente, pois a remoção de volumes pode causar perda de dados persistidos em volumes gerenciados pelo Docker.

## Considerações sobre persistência e segurança

A containerização não significa que os dados precisam ficar armazenados dentro das imagens.

Neste projeto, foram utilizados volumes para manter os dados importantes fora do ciclo de vida dos containers.

Os principais caminhos utilizados foram:

| Finalidade | Caminho no Windows | Caminho no container |
|---|---|---|
| Banco MLflow | `migration/data/mlflow_project_cancer.db` | `/mlflow/mlflow_project_cancer.db` |
| Artefatos MLflow | `migration/data/mlruns/` | `/mlflow/mlruns/` |
| Banco da API | `data/api/` | `/app/data/api/` |

Essa organização permite recriar os containers sem precisar reconstruir o histórico de experimentos ou perder os dados persistidos nos diretórios locais.

O backup original foi mantido separadamente em:

```text
migration/backup/
```

> É importante manter cópias de segurança independentes dos dados persistentes, especialmente do banco SQLite e dos artefatos do MLflow.

Nesta etapa, os serviços foram disponibilizados localmente por meio das portas publicadas no Windows.

Isso significa que os endereços:

```text
http://localhost:5000
http://localhost:8001/docs
```

são acessíveis na própria máquina.

**A containerização, por si só, não torna a aplicação publicamente acessível pela internet. Para permitir acesso externo, será necessário configurar uma infraestrutura de disponibilização, considerando rede, firewall, segurança, exposição de portas e hospedagem. Essa necessidade deverá ser tratada em uma etapa posterior de implantação.**

## Considerações:

A etapa de containerização foi concluída com sucesso.

Foram implementados:

- Ambiente Docker Desktop com backend WSL 2.
- Dois Dockerfiles independentes.
- Gerenciamento dos serviços com Docker Compose.
- Migração do banco de dados e dos artefatos do MLflow.
- Backup de segurança dos dados originais.
- Correção dos caminhos de armazenamento.
- Persistência dos dados por meio de volumes.
- Comunicação entre FastAPI e MLflow.
- Acesso ao MLflow UI pelo navegador.
- Acesso ao Swagger da FastAPI pelo navegador.
- Teste de inferência com o modelo registrado.

*Dessa forma, a aplicação passou a possuir um ambiente de execução containerizado e reproduzível, estabelecendo a base necessária para a próxima etapa do projeto: a orquestração dos containers com Kubernetes.*

---



