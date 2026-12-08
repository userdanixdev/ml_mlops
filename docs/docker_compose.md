O **Docker Compose** é uma ferramenta utilizada para definir e gerenciar aplicações compostas por múltiplos containers Docker.

Por meio de um arquivo `docker-compose.yml`, podemos centralizar as configurações dos serviços, incluindo imagens, portas, variáveis de ambiente, redes, volumes e dependências entre containers.

No projeto MLOps, o **Docker Compose** é responsável por coordenar os serviços da **FastAPI** e do **MLflow**, permitindo que sejam construídos, iniciados e gerenciados de forma integrada.

Dessa maneira, em vez de executar comandos individualmente para cada container, podemos utilizar um único comando:

```bash
docker compose up -d
```

> Assim, o Docker Compose simplifica a execução e o gerenciamento de toda a aplicação containerizada.

Depois de criar os **Dockerfiles**, foi utilizado o **Docker Compose** para gerenciar os serviços em conjunto.

Arquivo: `compose.yaml`

```yaml
services:
  mlflow:
    build:
      context: .
      dockerfile: Dockerfile.mlflow

    container_name: mlflow-server

    command: >
      mlflow server
      --backend-store-uri sqlite:////mlflow/mlflow_project_cancer.db
      --artifacts-destination /mlflow/mlruns
      --host 0.0.0.0
      --port 5000
      --allowed-hosts mlflow:5000,localhost:*,127.0.0.1:*

    ports:
      - "5000:5000"

    volumes:
      - ./migration/data/mlflow_project_cancer.db:/mlflow/mlflow_project_cancer.db
      - ./migration/data/mlruns:/mlflow/mlruns

    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

      interval: 10s
      timeout: 5s
      retries: 10
      start_period: 20s

    restart: unless-stopped

  api:
    build:
      context: .
      dockerfile: Dockerfile

    container_name: mlops-api

    ports:
      - "8001:8000"

    environment:
      MLFLOW_TRACKING_URI: http://mlflow:5000
      MLFLOW_ARTIFACTS_DIR: /mlflow/mlruns
      DATABASE_PATH: /app/data/api/api_predictions.db

    volumes:
      - ./migration/data/mlruns:/mlflow/mlruns
      - ./data/api:/app/data/api

    depends_on:
      mlflow:
        condition: service_healthy

    restart: unless-stopped
```

O serviço utiliza o Dockerfile `Dockerfile.mlflow`. Seu banco de dados é disponibilizado por meio de um volume:

```yaml
- ./migration/data/mlflow_project_cancer.db:/mlflow/mlflow_project_cancer.db
```

Os artefatos também são disponibilizados por meio de um volume:

```yaml
- ./migration/data/mlruns:/mlflow/mlruns
```

> Isso permite que o container acesse os dados migrados sem precisar armazenar uma segunda cópia independente dentro de sua imagem.

A porta utilizada é:

```yaml
ports:
  - "5000:5000"
```

### Serviço FastAPI

A API utiliza o Dockerfile principal.

Sua configuração de porta é:

```yaml
ports:
  - "8001:8000"
```

Isso significa:

- Porta `8001`: porta disponibilizada no Windows.
- Porta `8000`: porta utilizada pela aplicação dentro do container.

A API recebe as seguintes variáveis de ambiente:

```yaml
MLFLOW_TRACKING_URI: http://mlflow:5000
MLFLOW_ARTIFACTS_DIR: /mlflow/mlruns
DATABASE_PATH: /app/data/api/api_predictions.db
```

O endereço `http://mlflow:5000` é utilizado porque, dentro da rede do Docker Compose, os serviços conseguem se comunicar utilizando o nome do serviço como endereço de rede. Não é necessário utilizar `localhost` para a comunicação interna entre os containers.


Foi utilizada a configuração:

```yaml
depends_on:
  mlflow:
    condition: service_healthy
```

Isso faz com que o Docker Compose aguarde o MLflow passar pela verificação de saúde antes de iniciar a API.

O MLflow possui um healthcheck que consulta:

```text
http://localhost:5000/health
```

Dessa maneira, a API não depende apenas da ordem de inicialização dos containers, mas também da disponibilidade do serviço MLflow.

### Erro de cabeçalho HTTP no MLflow

**Problema:**

Durante a inicialização da API, o container apresentou falhas de comunicação com o MLflow.

O erro identificado foi:

```text
Invalid Host header - possible DNS rebinding attack detected
```

O problema estava relacionado à validação do cabeçalho HTTP `Host` realizada pelo servidor MLflow.

**Causa:**

A API utilizava o endereço:

```text
http://mlflow:5000
```

Entretanto, o MLflow não estava permitindo esse nome de host nas requisições.

**Solução:**

Foi adicionada a seguinte opção ao comando de inicialização do MLflow no Docker Compose:

```text
--allowed-hosts mlflow:5000,localhost:*,127.0.0.1:*
```

Com isso, foram permitidos os hosts utilizados na comunicação interna e no acesso local.

Após a alteração, os containers foram recriados sem necessidade de reconstruir as imagens.

Comando utilizado:

```powershell
docker compose up -d --force-recreate
```

![docker_compose_up](images/docker_compose_up.png)

## Construção das imagens

As imagens foram construídas com:

```powershell
docker compose build
```

Foram geradas duas imagens:

```text
ml_mlops-api:latest
ml_mlops-mlflow:latest
```

![Images](images/ui_docker_desk_images.png)

> O tamanho apresentado pelo armazenamento do Docker Desktop foi aproximadamente 2,08 GB para cada imagem. Esses valores podem variar conforme a versão das dependências, camadas armazenadas e o ambiente Docker.

## Inicialização dos serviços

Para iniciar os serviços em segundo plano, foi utilizado:

```powershell
docker compose up -d
```

O parâmetro `-d` permite executar os containers em segundo plano, liberando o terminal. Para recriar os containers após uma alteração na configuração:

```powershell
docker compose up -d --force-recreate
```

*Esse comando foi utilizado após a correção do erro de cabeçalho HTTP do MLflow.*

Para verificar os serviços em execução:

```powershell
docker compose ps
```

O resultado obtido foi:

```text
NAME            IMAGE             SERVICE   STATUS
mlflow-server   ml_mlops-mlflow   mlflow    Up (healthy)
mlops-api       ml_mlops-api      api       Up
```

![conteiner_up](images/ui_conteiner_up.png)

> O MLflow apresentou o estado `healthy`, indicando que seu healthcheck estava funcionando. A API apresentou o estado `Up`, indicando que o container estava em execução. A API não possuía um healthcheck próprio configurado nessa etapa. Portanto, `Up` não deve ser interpretado como uma verificação completa de saúde da aplicação. 

### MLflow UI

Endereço:

http://localhost:5000

O acesso permite visualizar:

- Experimentos.
- Execuções.
- Parâmetros.
- Métricas.
- Artefatos.
- Model Registry.
- Versões registradas.

### FastAPI Swagger

Endereço:

http://localhost:8001/docs

**A interface Swagger permite visualizar e testar os endpoints disponibilizados pela API.**

O endpoint de inferência utilizado foi:

```text
POST /predict
```

O endpoint de histórico de predições também faz parte da aplicação:

```text
GET /predictions
```

> Após iniciar os serviços, foi realizado um teste de inferência por meio da interface Swagger. Foi utilizado um exemplo contendo os 30 atributos do conjunto de dados Breast Cancer Wisconsin onde se encontra no repositório.

A requisição foi enviada ao endpoint:

```text
POST /predict
```

O resultado retornado pela API foi:

```json
{
  "prediction": 0,
  "predicted_class": "malignant",
  "model_name": "breast-cancer-classifier",
  "model_version": "2"
}
```

O teste confirmou que:

1. A **FastAPI** recebeu a requisição **HTTP.**
2. Os 30 atributos foram processados pela aplicação.
3. A API conseguiu se comunicar com o servidor **MLflow.**
4. O modelo registrado foi carregado corretamente.
5. A versão 2 do modelo `breast-cancer-classifier` foi utilizada.
6. A inferência foi executada com sucesso.
7. A resposta foi devolvida ao **Swagger.**

O resultado confirmou a integração entre os serviços containerizados.

**Observação:** a classificação retornada pelo modelo é uma demonstração técnica da inferência e não representa um diagnóstico médico.

**Observação²:** a documentação técnica dos dockfiles e compose se encontram na raiz do projeto. Acesse por aqui:

[Documentação Técnica - Dockerfiles](https://github.com/userdanixdev/ml_mlops/tree/project_mlops){ .md-button}