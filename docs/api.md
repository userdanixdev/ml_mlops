# API de Inferência com FastAPI

Após concluir as etapas de preparação dos dados, treinamento, otimização, avaliação, registro dos modelos e monitoramento de Data Drift, o projeto avança para uma nova fase: a disponibilização do modelo de Machine Learning por meio de uma API de inferência.

Até esse momento, os modelos foram desenvolvidos e avaliados em um ambiente de experimentação. Entretanto, para que possam ser utilizados por outros sistemas ou aplicações, é necessário disponibilizar uma interface capaz de receber novos dados, executar previsões e retornar os resultados de maneira estruturada.

Para atender a essa necessidade, foi desenvolvido um serviço de inferência utilizando **FastAPI**, integrado ao **Pydantic** e ao **MLflow Model Registry**.

Essa etapa representa a transição entre o desenvolvimento experimental do modelo e sua disponibilização para consumo por outras aplicações, aproximando o projeto de um cenário real de produção.

## O que é uma API de inferência?

Uma API (Application Programming Interface) é uma interface que permite a comunicação entre diferentes aplicações e sistemas.

No contexto de Machine Learning, uma API de inferência disponibiliza um modelo treinado para receber novos dados e produzir previsões sem que seja necessário executar novamente todo o processo de treinamento.

O resultado é retornado em formato JSON, permitindo que outros sistemas consumam as previsões.

### Por que disponibilizar o modelo por meio de uma API?

A construção de uma API permite:

- Disponibilizar o modelo para aplicações externas.
- Separar o treinamento da execução de previsões.
- Padronizar o recebimento e o retorno dos dados.
- Validar as entradas antes de encaminhá-las ao modelo.
- Integrar o modelo a interfaces web e outros serviços.
- Registrar as requisições e previsões para análises posteriores.
- Criar uma estrutura preparada para implantação em ambientes de produção.

## Tecnologias utilizadas

### FastAPI

O FastAPI é um framework Python utilizado para desenvolver APIs de forma rápida e estruturada.

Entre seus principais recursos estão:

- Criação de endpoints HTTP.
- Validação e integração com modelos Pydantic.
- Documentação automática da API.
- Suporte a operações síncronas e assíncronas.
- Integração com bibliotecas do ecossistema Python.

Neste projeto, o FastAPI é responsável por disponibilizar o endpoint de inferência `/predict`, receber as características da amostra e coordenar a execução do modelo.

### Pydantic

O Pydantic é uma biblioteca utilizada para validação, conversão e estruturação de dados em Python, baseada em definições de tipos.

Sua utilização é importante porque os dados recebidos por uma API externa não devem ser encaminhados diretamente ao modelo sem verificações.

Por meio de schemas, podemos definir quais campos são obrigatórios e quais tipos de dados são esperados. O Pydantic também permite estabelecer restrições adicionais, quando necessário.

Neste projeto, foi criado o arquivo `schemas.py`, responsável por definir as estruturas de entrada e saída da API.

Um detalhe importante da implementação é que os nomes das 30 características não foram declarados manualmente. Eles são obtidos diretamente do conjunto de dados por meio das funções `load_dataset()` e `separate_features_target()`, já utilizadas no projeto.

A partir dos nomes das colunas, o Pydantic gera dinamicamente o modelo `PredictionInput`, utilizando `create_model()`.

Essa abordagem apresenta algumas vantagens:

- Evita a repetição manual dos nomes das características.
- Mantém o schema vinculado à estrutura do conjunto de dados.
- Preserva a ordem original das colunas.
- Facilita a manutenção caso a estrutura das características seja atualizada.

Os campos são definidos como numéricos por meio de `FiniteFloat`, que aceita valores inteiros e decimais, permite zero e rejeita valores não numéricos, infinitos e `NaN`.

Também foi configurado `extra="forbid"`, impedindo o envio de campos adicionais que não fazem parte do schema.

Para a resposta, foi definido o modelo `PredictionOutput`, responsável por estruturar as informações retornadas pela API.

### MLflow Model Registry

O MLflow continua sendo utilizado como componente responsável pelo gerenciamento e versionamento do modelo.

A API utiliza o modelo registrado no Model Registry por meio do alias `champion`, evitando manter uma cópia independente do artefato de inferência.

A versão associada ao alias é recuperada por meio do `MlflowClient`, enquanto o modelo é carregado utilizando `mlflow.pyfunc.load_model()`.

Dessa forma, a API permanece vinculada ao processo de versionamento e gerenciamento já estabelecido nas etapas anteriores do projeto.

## Organização e funcionamento da API

A implementação foi organizada no módulo `src/mlops/api/`, com dois arquivos principais:

| Arquivo | Responsabilidade |
|---|---|
| `schemas.py` | Geração dinâmica dos campos de entrada e definição da estrutura de saída. |
| `main.py` | Inicialização do FastAPI, carregamento do modelo e execução das previsões. |

### Geração dinâmica dos schemas

O arquivo `schemas.py` utiliza as funções de carregamento e separação dos dados já existentes no projeto para identificar automaticamente as características utilizadas pelo modelo.

A função `get_feature_names()` recupera os nomes das colunas do conjunto de características. Em seguida, `create_model()` gera o `PredictionInput` com os campos correspondentes.

Essa implementação evita declarar individualmente as 30 características e permite que o FastAPI utilize o schema gerado para validar as requisições e documentar automaticamente os campos esperados.

Além disso, o `PredictionOutput` estabelece uma estrutura padronizada para as respostas da API.

### Gerenciamento do ciclo de vida com Lifespan

No arquivo `main.py`, foi utilizado o recurso `lifespan` do FastAPI para controlar as etapas de inicialização e encerramento da aplicação.

Durante a inicialização (*startup*), a aplicação:

1. Configura o endereço de conexão com o MLflow Tracking.
2. Cria um cliente utilizando `MlflowClient`.
3. Recupera a versão do modelo associada ao alias `champion`.
4. Carrega o modelo registrado e disponibiliza o objeto em memória.

O modelo permanece carregado durante o funcionamento da API, evitando uma nova consulta ao Registry a cada requisição.

O recurso `yield` separa a etapa de inicialização da etapa de encerramento (*shutdown*), permitindo também adicionar procedimentos de finalização quando necessário.

Essa estratégia melhora a organização do serviço e evita operações desnecessárias durante as previsões.

## Endpoint de inferência

O principal endpoint implementado é:

`POST /predict`

O método HTTP POST é utilizado porque o cliente envia um conjunto de dados no corpo da requisição.

A entrada é composta pelas 30 características do conjunto Breast Cancer Wisconsin, incluindo atributos como:

- `mean_radius`
- `mean_texture`
- `mean_perimeter`
- `mean_area`
- `mean_smoothness`
- `worst_radius`
- `worst_texture`
- `worst_perimeter`

### Processamento da requisição

Quando uma requisição chega ao endpoint, o processamento ocorre da seguinte maneira:

1. **Recebimento e validação:** o FastAPI recebe os dados e utiliza o `PredictionInput` para verificar os campos obrigatórios e os tipos numéricos.
2. **Conversão dos dados:** os valores recebidos são convertidos em um dicionário por meio de `model_dump()`.
3. **Organização das características:** os nomes em formato `snake_case`, utilizados pela API, são convertidos novamente para os nomes originais das colunas do dataset.
4. **Preparação do DataFrame:** os dados são organizados em um DataFrame do Pandas, preservando a ordem original das características.
5. **Inferência:** o modelo carregado em memória executa `model.predict()` e retorna a classificação.
6. **Interpretação:** o resultado numérico é associado à respectiva classe, conforme o mapeamento definido na aplicação.
7. **Resposta:** o resultado é estruturado pelo `PredictionOutput` e retornado em formato JSON.

As classificações correspondem às categorias do conjunto de dados: maligno e benigno.

A resposta também apresenta o nome e a versão do modelo utilizado, permitindo identificar qual versão do artefato realizou a previsão.

Trata-se de uma demonstração técnica de Machine Learning, não de uma ferramenta para diagnóstico médico.

### Tratamento de erros

O endpoint também possui tratamento de exceções para evitar que falhas durante a execução sejam retornadas sem controle.

Erros relacionados aos valores processados podem resultar em uma resposta HTTP `400`, enquanto falhas inesperadas durante a inferência são tratadas como erros internos, com resposta HTTP `500`.

As validações realizadas pelo Pydantic também permitem que requisições com estrutura ou tipos incompatíveis sejam rejeitadas antes da execução da função de previsão.

## Documentação e execução local

O FastAPI disponibiliza automaticamente uma interface interativa por meio do Swagger UI.

Essa documentação permite visualizar os endpoints, consultar os campos exigidos e enviar requisições para testar o funcionamento da API.

No projeto, a aplicação é executada localmente por meio do Uvicorn:

```powershell
poetry run uvicorn mlops.api.main:app --reload --port 8001
```

A documentação interativa pode ser acessada em:

`http://127.0.0.1:8001/docs`

A porta `8001` foi escolhida para manter a API separada do servidor de documentação MkDocs, que utiliza a porta `8000` durante o desenvolvimento local.

O desenvolvimento e os testes da API serão realizados inicialmente em ambiente local, antes de avançar para a containerização e implantação.

## Persistência e monitoramento

A implementação atual já contempla o recebimento dos dados, a execução da inferência e o retorno estruturado das previsões.

Uma próxima evolução será integrar a API a um banco de dados SQLite para armazenar as características recebidas e os resultados das classificações.

Essa persistência permitirá manter um histórico das requisições e utilizar os dados coletados em análises posteriores de Data Drift.

A proposta inicial é utilizar SQLite no ambiente local, mantendo a possibilidade de evolução para uma solução de banco de dados gerenciada em nuvem durante a implantação.

É importante destacar que essa integração com o banco de dados ainda faz parte das próximas etapas de desenvolvimento.

## Considerações

A disponibilização do modelo por meio de uma API representa uma etapa importante no ciclo de vida de um projeto MLOps.

Com a implementação do FastAPI, Pydantic e MLflow Model Registry, o projeto já possui uma estrutura capaz de receber novas amostras, validar os dados, executar previsões e identificar a versão do modelo utilizado.

A geração dinâmica dos schemas também contribui para reduzir a duplicação de código e manter a estrutura de entrada alinhada às características do conjunto de dados.

As próximas etapas contemplarão a persistência das requisições em banco de dados, a integração com o monitoramento de Data Drift e a preparação da aplicação para implantação utilizando Docker e Kubernetes.

Dessa forma, o projeto evolui do treinamento e gerenciamento de modelos para sua disponibilização como serviço, aproximando-se de uma arquitetura de Machine Learning em ambiente de produção.