from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import webbrowser


def visualize_data_drift(drift_results):
    reference_data = pd.read_csv(
        "data/monitoring/reference_data.csv"
    )

    current_data = pd.read_csv(
        "data/monitoring/current_data.csv"
    )

    drift_features = drift_results.loc[
        drift_results["drift_detected"], "feature"
    ].tolist()

    if not drift_features:
        print("Nenhuma feature com Data Drift detectado.")
        return

    fig = make_subplots(
        rows=len(drift_features),
        cols=1,
        subplot_titles=drift_features
    )

    for i, feature in enumerate(drift_features, start=1):

        fig.add_trace(
            go.Histogram(
                x=reference_data[feature],
                name="Referência",
                opacity=0.6,
                histnorm="probability density",
                nbinsx=30
            ),
            row=i,
            col=1
        )

        fig.add_trace(
            go.Histogram(
                x=current_data[feature],
                name="Dados atuais",
                opacity=0.6,
                histnorm="probability density",
                nbinsx=30
            ),
            row=i,
            col=1
        )

    fig.update_layout(
        title="Comparação das Distribuições - Data Drift",
        height=350 * len(drift_features),
        barmode="overlay",
        template="plotly_white"
    )

    fig.update_xaxes(title_text="Valores das features")
    fig.update_yaxes(title_text="Densidade")

    output_path = Path("reports/figures/data_drift.html")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig.write_html(output_path)
    webbrowser.open(output_path.resolve().as_uri())

    print(f"\nGráfico interativo gerado em: {output_path}")

    return output_path