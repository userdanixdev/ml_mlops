
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


def visualize_data_drift(drift_results):

    reference_data = pd.read_csv(
        "data/monitoring/reference_data.csv"
    )

    current_data = pd.read_csv(
        "data/monitoring/current_data.csv"
    )

    output_dir = Path("reports/figures/monitoring")
    output_dir.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid")

    drift_features = drift_results.loc[
        drift_results["drift_detected"], "feature"
    ].tolist()

    # 1. Comparação das distribuições

    if drift_features:

        fig, axes = plt.subplots(
            len(drift_features),
            1,
            figsize=(12, 4 * len(drift_features))
        )

        if len(drift_features) == 1:
            axes = [axes]

        for ax, feature in zip(axes, drift_features):

            sns.histplot(
                reference_data[feature],
                color="steelblue",
                label="Referência",
                stat="density",
                bins=30,
                alpha=0.4,
                ax=ax
            )

            sns.histplot(
                current_data[feature],
                color="darkorange",
                label="Dados atuais",
                stat="density",
                bins=30,
                alpha=0.4,
                ax=ax
            )

            ax.set_title(f"Distribuição: {feature}")
            ax.set_xlabel("Valores")
            ax.set_ylabel("Densidade")
            ax.legend()

        fig.suptitle(
            "Comparação das Distribuições - Data Drift",
            fontsize=15,
            fontweight="bold"
        )

        fig.tight_layout()

        fig.savefig(
            output_dir / "distribution_comparison.png",
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

        print("Gráfico de distribuições gerado.")

    else:
        print("Nenhuma feature com Data Drift detectado.")

    # 2. Estatística KS por feature

    plot_ks_statistics(drift_results, output_dir)

    # 3. Heatmap das métricas estatísticas

    plot_drift_heatmap(drift_results, output_dir)

    # 4. Resumo geral do monitoramento

    plot_drift_summary(drift_results, output_dir)

    print("\nGráficos do monitoramento gerados com sucesso.")
    print(f"Diretório: {output_dir}")

    return output_dir


def plot_ks_statistics(drift_results, output_dir):

    results = drift_results.sort_values(
        by="statistic",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(12, 10))

    sns.barplot(
        data=results,
        x="statistic",
        y="feature",
        hue="drift_detected",
        palette={
            True: "tomato",
            False: "steelblue"
        },
        ax=ax
    )

    ax.set_title("Estatística KS por Feature")
    ax.set_xlabel("Estatística KS")
    ax.set_ylabel("Features")
    ax.legend(title="Drift detectado")

    fig.tight_layout()

    fig.savefig(
        output_dir / "ks_statistics.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Gráfico de estatística KS gerado.")


def plot_drift_heatmap(drift_results, output_dir):

    metrics = drift_results.set_index("feature")[
        ["statistic", "p_value"]
    ]

    fig, axes = plt.subplots(
        1, 2,
        figsize=(12, 10)
    )

    sns.heatmap(
        metrics[["statistic"]],
        annot=True,
        fmt=".3f",
        cmap="YlOrRd",
        linewidths=0.5,
        ax=axes[0]
    )

    axes[0].set_title("Estatística KS")

    sns.heatmap(
        metrics[["p_value"]],
        annot=True,
        fmt=".3g",
        cmap="YlGnBu_r",
        linewidths=0.5,
        ax=axes[1]
    )

    axes[1].set_title("P-value")

    fig.suptitle(
        "Heatmap das Métricas de Data Drift",
        fontsize=15,
        fontweight="bold"
    )

    fig.tight_layout()

    fig.savefig(
        output_dir / "drift_heatmap.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Heatmap de Data Drift gerado.")


def plot_drift_summary(drift_results, output_dir):

    drift_count = int(
        drift_results["drift_detected"].sum()
    )

    no_drift_count = len(drift_results) - drift_count

    summary = pd.DataFrame({
        "Status": ["Com Drift", "Sem Drift"],
        "Quantidade": [drift_count, no_drift_count]
    })

    fig, ax = plt.subplots(figsize=(8, 5))

    sns.barplot(
        data=summary,
        x="Status",
        y="Quantidade",
        hue="Status",
        palette=["tomato", "steelblue"],
        legend=False,
        ax=ax
    )

    for container in ax.containers:
        ax.bar_label(container, padding=3)

    ax.set_title("Resumo Geral - Monitoramento Data Drift")
    ax.set_xlabel("Status das Features")
    ax.set_ylabel("Quantidade de Features")

    fig.tight_layout()

    fig.savefig(
        output_dir / "drift_summary.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Gráfico de resumo geral gerado.")
