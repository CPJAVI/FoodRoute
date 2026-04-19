import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from .clustering import perform_clustering

def plot_scatter_clusters(n_clusters=3, save_path=None):
    """
    Genera un gráfico de dispersión 2D de los restaurantes, coloreados por cluster.
    
    Args:
        n_clusters (int): Número de clusters a visualizar
        save_path (str, optional): Ruta donde guardar el gráfico. Si es None, muestra el gráfico.
    """
    # Obtener resultados del clustering
    resultados = perform_clustering(n_clusters)
    
    # Crear DataFrame con todos los restaurantes
    restaurantes = []
    for cluster_id, cluster_info in resultados['restaurantes_por_cluster'].items():
        for rest in cluster_info['restaurantes']:
            restaurantes.append({
                'nombre': rest['nombre'],
                'latitud': rest['latitud'],
                'longitud': rest['longitud'],
                'cluster': cluster_id
            })
    
    df = pd.DataFrame(restaurantes)
    
    # Crear el gráfico
    plt.figure(figsize=(12, 8))
    
    # Plotear cada cluster con un color diferente
    for cluster in range(n_clusters):
        cluster_data = df[df['cluster'] == cluster]
        plt.scatter(
            cluster_data['longitud'],
            cluster_data['latitud'],
            label=f'Cluster {cluster}',
            alpha=0.7
        )
        
        # Plotear el centroide
        centroid = resultados['restaurantes_por_cluster'][cluster]['centroid']
        plt.scatter(
            centroid[1],  # longitud
            centroid[0],  # latitud
            c='black',
            marker='*',
            s=200,
            edgecolors='white',
            linewidths=1
        )
    
    plt.title('Distribución Geográfica de Restaurantes por Cluster')
    plt.xlabel('Longitud')
    plt.ylabel('Latitud')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    if save_path:
        plt.savefig(save_path)
        plt.close()
    else:
        plt.show()

def plot_parallel_coordinates(n_clusters=3, save_path=None):
    """
    Genera un gráfico de coordenadas paralelas para visualizar las tres dimensiones
    (latitud, longitud, precio promedio) de los restaurantes.
    
    Args:
        n_clusters (int): Número de clusters a visualizar
        save_path (str, optional): Ruta donde guardar el gráfico. Si es None, muestra el gráfico.
    """
    # Obtener resultados del clustering
    resultados = perform_clustering(n_clusters)
    
    # Crear DataFrame con todos los restaurantes
    restaurantes = []
    for cluster_id, cluster_info in resultados['restaurantes_por_cluster'].items():
        for rest in cluster_info['restaurantes']:
            restaurantes.append({
                'nombre': rest['nombre'],
                'latitud': rest['latitud'],
                'longitud': rest['longitud'],
                'precio_promedio': rest['precio_promedio'],
                'cluster': cluster_id
            })
    
    df = pd.DataFrame(restaurantes)
    
    # Normalizar los datos para mejor visualización
    df_normalized = df.copy()
    for col in ['latitud', 'longitud', 'precio_promedio']:
        df_normalized[col] = (df[col] - df[col].min()) / (df[col].max() - df[col].min())
    
    # Crear el gráfico
    plt.figure(figsize=(15, 8))
    
    # Plotear cada restaurante como una línea
    for cluster in range(n_clusters):
        cluster_data = df_normalized[df_normalized['cluster'] == cluster]
        for _, row in cluster_data.iterrows():
            plt.plot(
                ['Latitud', 'Longitud', 'Precio Promedio'],
                [row['latitud'], row['longitud'], row['precio_promedio']],
                c=f'C{cluster}',
                alpha=0.3
            )
    
    plt.title('Coordenadas Paralelas de Restaurantes por Cluster')
    plt.grid(True, alpha=0.3)
    
    # Añadir leyenda
    for cluster in range(n_clusters):
        plt.plot([], [], c=f'C{cluster}', label=f'Cluster {cluster}')
    plt.legend()
    
    if save_path:
        plt.savefig(save_path)
        plt.close()
    else:
        plt.show()

def generate_all_visualizations(n_clusters=3, output_dir='static/plots'):
    """
    Genera todas las visualizaciones y las guarda en el directorio especificado.
    
    Args:
        n_clusters (int): Número de clusters a visualizar
        output_dir (str): Directorio donde guardar los gráficos
    """
    import os
    os.makedirs(output_dir, exist_ok=True)
    
    plot_scatter_clusters(n_clusters, os.path.join(output_dir, 'scatter_clusters.png'))
    plot_parallel_coordinates(n_clusters, os.path.join(output_dir, 'parallel_coordinates.png')) 