# API de Inferência com FastAPI

Após concluir as etapas de preparação dos dados, treinamento, otimização, avaliação, registro dos modelos e monitoramento de Data Drift, o projeto avança para uma nova fase: a disponibilização do modelo de Machine Learning por meio de uma API de inferência.

Até esse momento, os modelos foram desenvolvidos e avaliados em um ambiente de experimentação. Entretanto, para que possam ser utilizados por outros sistemas ou aplicações, é necessário disponibilizar uma interface capaz de receber novos dados, executar previsões e retornar os resultados de maneira estruturada.

Para atender a essa necessidade, será utilizada a biblioteca **FastAPI**, responsável pela construção da API de inferência.

Essa etapa representa a transição entre o desenvolvimento experimental do modelo e sua utilização em uma aplicação, aproximando o projeto de um cenário real de produção.

## O que é uma API de inferência?

Uma API (Application Programming Interface) é uma interface que permite a comunicação entre diferentes aplicações e sistemas.

No contexto de Machine Learning, uma API de inferência disponibiliza um modelo treinado para receber novos dados e produzir previsões sem que seja necessário executar novamente todo o processo de treinamento.

O resultado será retornado em formato JSON, permitindo que outros sistemas consumam as previsões.

### Por que disponibilizar o modelo por meio de uma API?

A construção de uma API permite:

- Disponibilizar o modelo para aplicações externas.
- Separar o treinamento da execução de previsões.
- Padronizar o recebimento e o retorno dos dados.
- Validar as entradas antes de encaminhá-las ao modelo.
- Integrar o modelo a interfaces web e outros serviços.
- Registrar as requisições e previsões para análises posteriores.
- Criar uma estrutura preparada para implantação em ambientes de produção.

## As tecnologias utilizadas

### FastAPI

O FastAPI é um framework Python utilizado para desenvolver APIs de forma rápida e estruturada.

Entre seus principais recursos estão:

- Criação de endpoints HTTP.
- Validação e integração com modelos Pydantic.
- Documentação automática da API.
- Suporte a operações síncronas e assíncronas.
- Integração com bibliotecas do ecossistema Python.

Neste projeto, o FastAPI será responsável por disponibilizar o endpoint de inferência `/predict`.

### Pydantic

O Pydantic é uma biblioteca utilizada para validação, conversão e estruturação de dados em Python, baseada em definições de tipos.

Sua utilização é importante porque os dados recebidos por uma API externa não devem ser encaminhados diretamente ao modelo sem verificações. Por meio de schemas, podemos definir quais campos são obrigatórios, quais tipos de dados são esperados e quais regras devem ser respeitadas.

Por exemplo, uma característica como `mean_radius` deve receber um valor numérico. Caso seja enviada uma informação incompatível, o Pydantic poderá identificar o problema e impedir que uma entrada inválida prossiga para a inferência.

O Pydantic também permite estabelecer restrições adicionais por meio de `Field`, como valores maiores que zero (`gt=0`) ou maiores ou iguais a zero (`ge=0`).

> Essas validações ajudam a padronizar as entradas e reduzir erros durante a execução da aplicação.

### MLflow Model Registry

O MLflow continuará sendo utilizado como componente responsável pelo gerenciamento do modelo.

A API utilizará o modelo registrado no Model Registry por meio do alias `champion`, evitando manter uma cópia independente do artefato de inferência.

Dessa forma, o modelo disponibilizado pela API permanece vinculado ao processo de versionamento e gerenciamento já estabelecido nas etapas anteriores do projeto.

## Arquitetura e fluxo de inferência

O fluxo de funcionamento da API será organizado da seguinte maneira:

1. **Recebimento dos dados:** um cliente envia uma requisição HTTP contendo as características da amostra em formato JSON.
2. **Validação:** o FastAPI recebe os dados e utiliza o Pydantic para verificar os campos, tipos e restrições definidos no schema.
3. **Preparação dos dados:** as características são organizadas na mesma estrutura e ordem utilizadas durante o treinamento do modelo.
4. **Inferência:** o modelo registrado no MLflow recebe os dados e realiza a classificação.
5. **Retorno:** a API devolve a previsão em formato JSON.
6. **Persistência:** os dados recebidos e os resultados poderão ser armazenados em banco de dados para rastreabilidade e análises posteriores.
7. **Monitoramento:** os dados coletados poderão alimentar as análises de Data Drift, permitindo acompanhar alterações na distribuição das características recebidas em produção.

O modelo será carregado durante a inicialização da aplicação e mantido disponível em memória para atender às requisições. Isso evita consultar o Registry a cada previsão.

A persistência em SQLite será utilizada inicialmente no ambiente local, com possibilidade de evolução para uma solução de banco de dados gerenciada em nuvem durante a implantação.

## Endpoint de inferência

O principal endpoint da aplicação será:

`POST /predict`

O método HTTP POST será utilizado porque o cliente enviará um conjunto de dados no corpo da requisição.

A entrada será composta pelas 30 características do conjunto Breast Cancer Wisconsin, incluindo atributos como:

- `mean_radius`
- `mean_texture`
- `mean_perimeter`
- `mean_area`
- `mean_smoothness`
- `worst_radius`
- `worst_texture`
- `worst_perimeter`

A API receberá todas as 30 características exigidas pelo modelo.

Após a validação e execução da inferência, a resposta conterá informações como:

- Classe prevista.
- Resultado da classificação.
- Identificação do modelo utilizado.
- Versão do modelo.

As classificações correspondem às categorias do conjunto de dados: maligno e benigno. Trata-se de uma demonstração técnica de Machine Learning, não de uma ferramenta para diagnóstico médico.

> O desenvolvimento da API será realizado inicialmente em ambiente local, antes de avançar para a implantação.


## Considerações 

A disponibilização do modelo por meio de uma API representa uma etapa importante no ciclo de vida de um projeto MLOps.

Além de permitir que o modelo seja consumido por outras aplicações, essa abordagem estabelece uma estrutura para controlar as entradas, registrar previsões e acompanhar o comportamento do modelo após sua disponibilização.

Com a integração entre FastAPI, Pydantic, MLflow e SQLite, o projeto passa a contemplar não apenas o desenvolvimento e gerenciamento do modelo, mas também sua disponibilização e preparação para operação em um ambiente de produção.