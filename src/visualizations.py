import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns


def grafico_plotly_cobertura(df: pd.DataFrame):
    """Gráfico 1 (Plotly): Interactivo de atenciones por comuna y categoría."""
    if df.empty:
        return px.bar(title="Sin datos disponibles para los filtros seleccionados")

    agrupado = (
        df.groupby(["comuna", "categoria_servicio"], as_index=False)["atenciones_realizadas"]
        .sum()
        .sort_values("atenciones_realizadas", ascending=False)
    )
    fig = px.bar(
        agrupado,
        x="comuna",
        y="atenciones_realizadas",
        color="categoria_servicio",
        hover_data=["categoria_servicio"],
        title="Atenciones Ciudadanas por Comuna y Categoría",
        labels={
            "comuna": "Comuna",
            "atenciones_realizadas": "Atenciones Realizadas",
            "categoria_servicio": "Categoría de Servicio",
        },
    )
    fig.update_layout(xaxis_tickangle=-35)
    return fig


def grafico_seaborn_boxplot(df: pd.DataFrame):
    """Gráfico 2 (Seaborn): Boxplot dinámico de tasa de cobertura por región."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if df.empty:
        ax.text(0.5, 0.5, "Sin datos para mostrar", ha="center", va="center")
        ax.axis("off")
        plt.tight_layout()
        return fig

    sns.set_theme(style="whitegrid")
    sns.boxplot(
        data=df,
        x="region",
        y="tasa_cobertura_pct",
        hue="categoria_servicio",
        ax=ax,
    )
    ax.set_title("Distribución de Tasa de Cobertura (%) por Región")
    ax.set_xlabel("Región")
    ax.set_ylabel("Tasa de Cobertura (%)")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(title="Categoría", bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.tight_layout()
    return fig


def grafico_seaborn_heatmap(df: pd.DataFrame):
    """Gráfico 3 (Seaborn): Heatmap dinámico de cobertura promedio por región y categoría."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    if df.empty:
        ax.text(0.5, 0.5, "Sin datos para mostrar", ha="center", va="center")
        ax.axis("off")
        plt.tight_layout()
        return fig

    pivote = df.pivot_table(
        index="region",
        columns="categoria_servicio",
        values="tasa_cobertura_pct",
        aggfunc="mean",
    )
    sns.set_theme(style="white")
    sns.heatmap(pivote, annot=True, fmt=".1f", cmap="YlGnBu", ax=ax)
    ax.set_title("Cobertura Promedio (%) según Región y Categoría")
    ax.set_xlabel("Categoría de Servicio")
    ax.set_ylabel("Región")
    plt.tight_layout()
    return fig
