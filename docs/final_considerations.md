## Limitações de Infraestrutura 

Durante a etapa de implantação e gerenciamento dos componentes da arquitetura MLOps no Kubernetes, foram identificados alguns aspectos importantes relacionados à infraestrutura, ao gerenciamento de recursos computacionais e à persistência de dados.

Essas observações permitem compreender as limitações do ambiente utilizado e apontam melhorias relevantes para uma futura evolução da arquitetura.

### 1. Escalabilidade Vertical do MLflow

A escalabilidade vertical do MLflow foi analisada, considerando a possibilidade de ampliar os recursos computacionais disponíveis para o container por meio das propriedades `requests` e `limits` do Kubernetes.

Entretanto, devido à instabilidade de comunicação com o cluster, não foi possível concluir os testes de dimensionamento e validação do consumo de CPU e memória.

Durante a investigação, foram observados erros recorrentes de `TLS handshake timeout`, além de indisponibilidade temporária da Metrics API, responsável por disponibilizar as métricas utilizadas pelo comando `kubectl top`.

Dessa forma, a escalabilidade vertical do MLflow não foi aplicada, permanecendo sua configuração original de recursos computacionais.

### 2. Limitações do Docker Desktop

O Docker Desktop foi utilizado como ambiente local para executar o Kubernetes durante o desenvolvimento e a validação da arquitetura.

Embora seja uma alternativa prática para estudos, prototipagem e desenvolvimento, esse ambiente adiciona uma camada de virtualização entre o sistema operacional e os componentes do cluster.

Essa arquitetura pode introduzir limitações relacionadas a:

- Disponibilidade de recursos computacionais.
- Comunicação entre os Nodes e os componentes do plano de controle.
- Estabilidade da comunicação com o Kubelet.
- Coleta e disponibilização de métricas.
- Latência e comunicação de rede entre os serviços.

Os erros recorrentes de `TLS handshake timeout` observados durante os testes demonstraram dificuldades de comunicação com a API do Kubernetes, embora não tenham representado necessariamente uma falha dos serviços implantados.

Para ambientes de produção ou experimentos que exigem maior estabilidade e previsibilidade, recomenda-se avaliar alternativas de execução do Kubernetes diretamente em uma infraestrutura Linux.

### 3. Recomendação de Utilização do Kubernetes em Linux

Para uma evolução da infraestrutura, recomenda-se utilizar uma distribuição Linux diretamente em uma máquina física ou em uma máquina virtual dedicada, evitando a dependência de camadas adicionais de virtualização do Docker Desktop.

Entre as alternativas estão:

- **Ubuntu Server:** distribuição adequada para hospedar ambientes Kubernetes e serviços de infraestrutura.
- **Kubernetes com containerd:** utilização de um runtime de containers integrado ao ambiente Linux.
- **K3s:** distribuição simplificada do Kubernetes, adequada para laboratórios, ambientes de desenvolvimento e infraestrutura com recursos limitados.
- **Kubernetes convencional:** opção para ambientes que exigem maior controle sobre os componentes e configurações do cluster.

A utilização de Linux diretamente permite maior controle sobre os recursos computacionais, a comunicação de rede, os serviços do sistema operacional e a configuração dos componentes do Kubernetes.

Essa abordagem também facilita a investigação de problemas relacionados ao Kubelet, certificados TLS, Metrics Server e disponibilidade da API de métricas.

### 4. Impacto do SQLite no Desempenho do MLflow

Outro aspecto relevante da arquitetura está relacionado à utilização do SQLite como backend de armazenamento dos dados de rastreamento do MLflow.

O SQLite é um banco de dados relacional baseado em arquivo, que apresenta vantagens como simplicidade de configuração, baixo consumo de recursos e facilidade de utilização em projetos locais e ambientes de desenvolvimento.

Entretanto, possui limitações importantes quando utilizado em ambientes com múltiplos processos ou usuários realizando operações simultâneas.

Entre as principais limitações estão:

- **Concorrência de escrita:** o SQLite permite apenas uma transação de escrita por vez, podendo gerar contenção quando várias operações tentam modificar o banco simultaneamente.
- **Bloqueios de banco:** operações concorrentes podem provocar esperas ou erros relacionados ao bloqueio do arquivo.
- **Escalabilidade:** o desempenho pode ser comprometido conforme aumenta o volume de execuções, parâmetros, métricas e usuários.
- **Disponibilidade:** o banco depende da integridade e disponibilidade do arquivo utilizado para armazenamento.
- **Ambientes distribuídos:** o compartilhamento de um arquivo SQLite entre múltiplas instâncias do MLflow não é uma estratégia recomendada para ambientes distribuídos.

Para o contexto deste projeto, o SQLite atende à finalidade de armazenar experimentos, parâmetros, métricas e informações do Model Registry em um ambiente de desenvolvimento.

Entretanto, para uma arquitetura de produção, recomenda-se avaliar a migração para um banco de dados cliente-servidor, como PostgreSQL.

O PostgreSQL oferece mecanismos mais robustos de concorrência, gerenciamento de transações e conexões simultâneas, tornando-se uma alternativa mais apropriada para ambientes com múltiplos serviços e usuários.

### 5. Perspectivas de Evolução da Arquitetura

Considerando os resultados obtidos e as limitações identificadas, algumas melhorias podem ser implementadas em uma futura evolução do projeto:

- Migrar a execução do Kubernetes para uma infraestrutura Linux dedicada.
- Substituir o SQLite pelo PostgreSQL como backend de armazenamento do MLflow.
- Configurar adequadamente os recursos de CPU e memória dos containers.
- Implementar monitoramento contínuo dos recursos computacionais.
- Avaliar a utilização de Prometheus e Grafana para coleta, armazenamento e visualização de métricas.
- Implementar mecanismos de persistência e backup dos bancos de dados e artefatos.
- Avaliar estratégias de alta disponibilidade para os componentes da arquitetura.

### 6. Conclusão

O desenvolvimento deste projeto permitiu implementar e explorar diferentes componentes de uma arquitetura MLOps, incluindo preparação de dados, treinamento e otimização de modelos, rastreamento de experimentos com MLflow, registro de modelos, monitoramento de Data Drift, disponibilização de inferências por meio do FastAPI e implantação dos serviços utilizando Kubernetes.

Além da implementação dos componentes, os testes permitiram identificar limitações relacionadas ao ambiente de execução, ao gerenciamento de recursos e às tecnologias utilizadas para persistência de dados.

As dificuldades encontradas reforçam a importância de considerar não apenas o funcionamento individual das aplicações, mas também a infraestrutura necessária para garantir estabilidade, desempenho, escalabilidade e confiabilidade em ambientes distribuídos.

Assim, as observações apresentadas estabelecem possibilidades concretas para a evolução do projeto, aproximando sua arquitetura de um ambiente MLOps mais robusto e adequado às exigências de produção.