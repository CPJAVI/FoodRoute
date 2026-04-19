# test_clustering_visualization.py

from app.clustering import perform_clustering
from app.visualization import plot_scatter_clusters, plot_parallel_coordinates, generate_all_visualizations

def main():
    # Prueba el clustering
    resultados = perform_clustering(n_clusters=3)
    print("Centroides de los clusters:")
    print(resultados['centroids'])
    print("Restaurantes por cluster:")
    for cluster, info in resultados['restaurantes_por_cluster'].items():
        print(f"Cluster {cluster}: {len(info['restaurantes'])} restaurantes")

    # Mostrar los gráficos en pantalla
    plot_scatter_clusters(n_clusters=3)
    plot_parallel_coordinates(n_clusters=3)

    # O guardar los gráficos en archivos
    generate_all_visualizations(n_clusters=3, output_dir='static/plots')
    print("Gráficos guardados en static/plots/")

if __name__ == "__main__":
    main()