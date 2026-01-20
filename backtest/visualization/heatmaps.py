import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from typing import Optional


def plot_heatmap(
    results_df: pd.DataFrame,
    x_param: str,
    y_param: str,
    metric: str,
    title: Optional[str] = None,
):
    """
    Genera un mapa de calor para visualizar los resultados de la optimización.

    Args:
        results_df (pd.DataFrame): DataFrame de resultados del GridRunner.
        x_param (str): Nombre del parámetro para el eje X.
        y_param (str): Nombre del parámetro para el eje Y.
        metric (str): Nombre de la métrica a visualizar en el mapa de calor.
        title (Optional[str]): Título del gráfico.
    """
    if results_df.empty:
        print("El DataFrame de resultados está vacío. No se puede generar el mapa de calor.")
        return

    pivot_table = results_df.pivot_table(index=y_param, columns=x_param, values=metric)
    
    plt.figure(figsize=(12, 8))
    sns.heatmap(pivot_table, annot=True, fmt=".2f", cmap="viridis")
    
    if title:
        plt.title(title)
    else:
        plt.title(f'Heatmap de {metric} por {x_param} y {y_param}')
        
    plt.xlabel(x_param)
    plt.ylabel(y_param)
    plt.show()


def rank_strategies(
    results_df: pd.DataFrame,
    metric: str = "total_return_pct",
    ascending: bool = False,
) -> pd.DataFrame:
    """
    Clasifica las combinaciones de parámetros según una métrica.

    Args:
        results_df (pd.DataFrame): DataFrame de resultados.
        metric (str): Métrica por la cual ordenar.
        ascending (bool): Orden ascendente o descendente.

    Returns:
        pd.DataFrame: El DataFrame ordenado.
    """
    if results_df.empty:
        print("El DataFrame de resultados está vacío.")
        return pd.DataFrame()

    return results_df.sort_values(by=metric, ascending=ascending)
