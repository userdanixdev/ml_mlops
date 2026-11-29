# Monitoramento de Data Drift

O monitoramento de Data Drift é uma etapa importante do ciclo de vida de Machine Learning, pois permite identificar mudanças nas distribuições dos dados utilizados pelo modelo ao longo do tempo.

Durante a operação de um modelo, os dados recebidos podem apresentar características diferentes daquelas observadas durante o treinamento. Essas alterações podem estar relacionadas a mudanças no comportamento dos dados, características da população, processos de coleta ou outras condições que influenciam sua distribuição.

Neste projeto, foi implementado um mecanismo de monitoramento de Data Drift utilizando Python, Pandas e SciPy, com o objetivo de comparar os dados de referência utilizados no treinamento com um conjunto de dados simulados, identificando alterações estatisticamente significativas nas distribuições das features.

## Preparação dos dados de referência

Os dados de referência são obtidos a partir do dataset Breast Cancer Wisconsin, utilizando o processo de carregamento, separação entre features e target e divisão dos dados em treinamento e teste, previamente implementado no pipeline do projeto.

Para o monitoramento, são utilizados os dados de treinamento (`X_train`), que representam a referência das distribuições observadas durante a preparação do modelo.

O conjunto de referência possui:

- 455 registros;
- 30 features numéricas;
- Ausência da coluna target, pois o monitoramento nesta etapa é direcionado às distribuições das variáveis de entrada.

Os dados de referência são armazenados em:

`data/monitoring/reference_data.csv`

O módulo `reference_data.py` é responsável por preparar e persistir esse conjunto de dados para utilização nas análises de monitoramento.

## Simulação de Data Drift

Para validar o mecanismo de detecção, foi implementada uma simulação artificial de Data Drift.

A simulação utiliza os dados de referência como base, criando uma cópia do conjunto de dados e aplicando alterações em determinadas features, enquanto as demais permanecem inalteradas.

Foram introduzidas alterações nas seguintes variáveis:

| Feature | Alteração simulada |
|---|---:|
| mean radius | +20% |
| mean texture | +15% |
| mean area | +25% |

*As alterações são realizadas por meio de multiplicadores aplicados aos valores originais, permitindo simular mudanças nas distribuições das features.*

Sendo assim, o `simulate_data_drift.py` é responsável por gerar o conjunto de dados simulados.
Essa abordagem permite validar o comportamento do detector diante de alterações previamente conhecidas.

## Detecção estatística de Data Drift

A identificação de alterações nas distribuições é realizada utilizando o teste estatístico Kolmogorov-Smirnov (KS), disponibilizado pela biblioteca SciPy através da função `ks_2samp`.

O teste compara as distribuições de duas amostras independentes, permitindo avaliar se existem evidências estatísticas de diferenças entre elas.

Neste projeto, cada feature dos dados de referência é comparada individualmente com a respectiva feature dos dados simulados.

### Implementação principal

O mecanismo de detecção está implementado no módulo `detect_data_drift.py`.

```python
from scipy.stats import ks_2samp

drift_results = {}

for column in reference_data.columns:
    stat, p_value = ks_2samp(
        reference_data[column],
        current_data[column]
    )

    drift_results[column] = {
        "statistic": stat,
        "p_value": p_value,
        "drift_detected": p_value < 0.05
    }
```

O código percorre todas as features disponíveis nos dados de referência, executando o teste KS para cada variável.

Os resultados são armazenados em um dicionário contendo três informações:

- `statistic`: estatística KS, que representa a distância máxima entre as distribuições acumuladas das duas amostras;
- `p_value`: valor de significância estatística obtido pelo teste;
- `drift_detected`: indicador booleano que classifica a feature como apresentando evidência estatística de Data Drift quando o p-value é inferior a 0.05.

### Critério de detecção

Foi adotado o nível de significância de 0.05.

| Condição | Interpretação |
|---|---|
| p-value < 0.05 | Evidência estatística de diferença entre as distribuições |
| p-value >= 0.05 | Não foram encontradas evidências estatísticas suficientes de diferença entre as distribuições |

O resultado do teste não determina, isoladamente, que o modelo perdeu desempenho. A identificação de Data Drift indica uma mudança na distribuição dos dados, que pode exigir investigação ou análises adicionais.

A execução do monitoramento identificou evidências estatísticas de Data Drift em três das 30 features analisadas.

| Feature | Estatística KS | p-value | Drift |
|---|---:|---:|---|
| mean radius | 0.358242 | 2.503416e-26 | Detectado |
| mean texture | 0.261538 | 4.378765e-14 | Detectado |
| mean area | 0.221978 | 3.116206e-10 | Detectado |

As três variáveis identificadas correspondem às features que tiveram alterações introduzidas durante a simulação.

As demais 27 features não apresentaram evidência estatística de mudança, considerando o teste aplicado e o nível de significância adotado.

Esse resultado valida o funcionamento inicial do mecanismo de detecção, demonstrando que as alterações simuladas foram identificadas pelo teste estatístico.

## Considerações finais

A implementação inicial do monitoramento de Data Drift permite comparar as distribuições dos dados de referência com dados simulados, utilizando o teste Kolmogorov-Smirnov para identificar alterações estatisticamente significativas.

A simulação realizada demonstrou que o mecanismo identificou as três features alteradas artificialmente, validando o funcionamento da abordagem adotada.

Entretanto, a identificação de Data Drift não implica necessariamente degradação do desempenho do modelo. Mudanças nas distribuições devem ser investigadas considerando o contexto dos dados e, quando possível, associadas à avaliação das métricas de desempenho do modelo.

Como próximos aprimoramentos desta etapa, serão desenvolvidas visualizações interativas para comparação das distribuições, facilitando a interpretação das discrepâncias identificadas e a análise dos resultados do monitoramento.
