# Relatório de Data Drift

**Data da execução:** 29/11/2026 16:38:10

## Resumo

- Features analisadas: 30
- Features com drift detectado: 3
- Features sem drift detectado: 27
- Nível de significância: 0.05

![resumo_geral](images/drift_summary.png)

## Resultados da análise

| feature                 |   statistic |     p_value | drift_detected   |
|:------------------------|------------:|------------:|:-----------------|
| mean radius             |    0.358242 | 2.50342e-26 | True             |
| mean texture            |    0.261538 | 4.37877e-14 | True             |
| mean perimeter          |    0        | 1           | False            |
| mean area               |    0.221978 | 3.11621e-10 | True             |
| mean smoothness         |    0        | 1           | False            |
| mean compactness        |    0        | 1           | False            |
| mean concavity          |    0        | 1           | False            |
| mean concave points     |    0        | 1           | False            |
| mean symmetry           |    0        | 1           | False            |
| mean fractal dimension  |    0        | 1           | False            |
| radius error            |    0        | 1           | False            |
| texture error           |    0        | 1           | False            |
| perimeter error         |    0        | 1           | False            |
| area error              |    0        | 1           | False            |
| smoothness error        |    0        | 1           | False            |
| compactness error       |    0        | 1           | False            |
| concavity error         |    0        | 1           | False            |
| concave points error    |    0        | 1           | False            |
| symmetry error          |    0        | 1           | False            |
| fractal dimension error |    0        | 1           | False            |
| worst radius            |    0        | 1           | False            |
| worst texture           |    0        | 1           | False            |
| worst perimeter         |    0        | 1           | False            |
| worst area              |    0        | 1           | False            |
| worst smoothness        |    0        | 1           | False            |
| worst compactness       |    0        | 1           | False            |
| worst concavity         |    0        | 1           | False            |
| worst concave points    |    0        | 1           | False            |
| worst symmetry          |    0        | 1           | False            |
| worst fractal dimension |    0        | 1           | False            |

## Interpretação

O teste **Kolmogorov-Smirnov (KS)** foi utilizado para comparar as distribuições dos dados de referência e dos dados simulados. Features com **p-value** inferior a **0.05** foram classificadas como apresentando evidência estatística de **Data Drift.**

![ks_statistic](images/ks_statistics.png)

> Este resultado indica diferença estatística entre as distribuições, não necessariamente impacto prático ou degradação do modelo.

Confira a documentação técnica completa aqui:

[ Monitoring - Data Drift](https://github.com/userdanixdev/ml_mlops/tree/project_mlops/src/mlops/monitoring){ .md-button}

