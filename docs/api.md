# API de Inferência com FastAPI

Após concluir as etapas de preparação dos dados, treinamento, otimização, avaliação, registro dos modelos e monitoramento de **Data Drift**, o projeto avança para uma nova fase: a disponibilização do modelo de Machine Learning por meio de uma **API** de inferência.

Até esse momento, os modelos foram desenvolvidos e avaliados em um ambiente de experimentação. Entretanto, para que possam ser utilizados por outros sistemas ou aplicações, é necessário disponibilizar uma interface capaz de receber novos dados, executar previsões e retornar os resultados de maneira estruturada.

Para atender a essa necessidade, foi desenvolvido um serviço de inferência utilizando **FastAPI**, integrado ao **Pydantic** e ao **MLflow Model Registry**.

> Essa etapa representa a transição entre o desenvolvimento experimental do modelo e sua disponibilização para consumo por outras aplicações, aproximando o projeto de um cenário real de produção.

## O que é uma API de inferência?

Uma **API (Application Programming Interface)** é uma interface que permite a comunicação entre diferentes aplicações e sistemas.

No contexto de **Machine Learning**, uma API de inferência disponibiliza um modelo treinado para receber novos dados e produzir previsões sem que seja necessário executar novamente todo o processo de treinamento.

O resultado é retornado em formato **JSON**, permitindo que outros sistemas consumam as previsões.

![response](images/response_.png)

### Por que disponibilizar o modelo por meio de uma API?

A construção de uma API permite:

- Disponibilizar o modelo para aplicações externas.
- Separar o treinamento da execução de previsões.
- Padronizar o recebimento e o retorno dos dados.
- Validar as entradas antes de encaminhá-las ao modelo.
- Integrar o modelo a interfaces web e outros serviços.
- Registrar as requisições e previsões para análises posteriores.
- Criar uma estrutura preparada para implantação em ambientes de produção.

### FastAPI

O **FastAPI** é um framework **Python** utilizado para desenvolver **APIs** de forma rápida e estruturada.

Entre seus principais recursos estão:

- Criação de endpoints **HTTP.**
- Validação e integração com modelos **Pydantic.**
- Documentação automática da **API.**
- Suporte a operações síncronas e assíncronas.
- Integração com bibliotecas do ecossistema Python.

> Neste projeto, o **FastAPI** é responsável por disponibilizar o endpoint de inferência `/predict`, receber as características da amostra e coordenar a execução do modelo.

### Pydantic

O **Pydantic** é uma biblioteca utilizada para validação, conversão e estruturação de dados em **Python,**baseada em definições de tipos.

Sua utilização é importante porque os dados recebidos por uma **API** externa não devem ser encaminhados diretamente ao modelo sem verificações. Por meio de schemas, podemos definir quais campos são obrigatórios e quais tipos de dados são esperados. O **Pydantic** também permite estabelecer restrições adicionais, quando necessário.

*Neste projeto, foi criado o arquivo `schemas.py`, responsável por definir as estruturas de entrada e saída da API.* Os dados de entrada foram obtidos diretamente do conjunto de dados por meio das funções `load_dataset()` e `separate_features_target()`, já utilizadas no projeto.

> A partir dos nomes das colunas, o **Pydantic** gera dinamicamente o modelo **`PredictionInput`**, utilizando **`create_model()`.**

Os campos são definidos como numéricos por meio de **`FiniteFloat`**, que aceita valores inteiros e decimais, permite zero e rejeita valores não numéricos, infinitos e **`NaN`**. Além disso, também foi configurado **`extra="forbid"`**, impedindo o envio de campos adicionais que não fazem parte do schema.

> Para a resposta, foi definido o modelo **`PredictionOutput`**, responsável por estruturar as informações retornadas pela **API.**

### Considerações:

O **MLflow** continua sendo utilizado como componente responsável pelo gerenciamento e versionamento do modelo.

A **API** utiliza o modelo registrado no **Model Registry** por meio do alias **`champion`**, evitando manter uma cópia independente do artefato de inferência. A versão associada ao alias é recuperada por meio do **`MlflowClient`**, enquanto o modelo é carregado utilizando **`mlflow.pyfunc.load_model()`**.


Confira a documentação técnica completa aqui:

[FastAPI](https://github.com/userdanixdev/ml_mlops/tree/project_mlops/src/mlops/api){ .md-button}
