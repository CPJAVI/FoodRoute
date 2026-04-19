import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from .db import get_database

def perform_clustering(n_clusters=3):
    """
    Realiza clustering K-means en los restaurantes basado en su ubicación y precios promedio.
    
    Args:
        n_clusters (int): Número de clusters a crear
        
    Returns:
        dict: Diccionario con los resultados del clustering
    """
    # Obtener la base de datos
    db = get_database()
    
    # Obtener todos los restaurantes
    restaurantes = list(db["restaurantes"].find())
    
    # Crear DataFrame con los datos necesarios
    data = []
    for rest in restaurantes:
        # Calcular precio promedio del restaurante
        menu_items = list(db["menu_restaurante"].find({"restaurante_id": rest["_id"]}))
        precio_promedio = np.mean([item["precio"] for item in menu_items]) if menu_items else 0
        
        data.append({
            'nombre': rest['nombre'],
            'latitud': rest['location'][0],
            'longitud': rest['location'][1],
            'precio_promedio': precio_promedio
        })
    
    df = pd.DataFrame(data)
    
    # Preparar características para el clustering
    features = df[['latitud', 'longitud', 'precio_promedio']].values
    
    # Normalizar los datos
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)
    
    # Aplicar K-means
    kmeans = KMeans(n_clusters=n_clusters, random_state=42)
    clusters = kmeans.fit_predict(features_scaled)
    
    # Añadir los clusters al DataFrame
    df['cluster'] = clusters
    
    # Preparar resultados
    resultados = {
        'centroids': kmeans.cluster_centers_,
        'restaurantes_por_cluster': {}
    }
    
    # Agrupar restaurantes por cluster
    for cluster in range(n_clusters):
        restaurantes_cluster = df[df['cluster'] == cluster]
        resultados['restaurantes_por_cluster'][cluster] = {
            'restaurantes': restaurantes_cluster[['nombre', 'latitud', 'longitud', 'precio_promedio']].to_dict('records'),
            'centroid': kmeans.cluster_centers_[cluster].tolist()
        }
    
    return resultados

def get_cluster_info(cluster_id):
    """
    Obtiene información detallada de un cluster específico.
    
    Args:
        cluster_id (int): ID del cluster a consultar
        
    Returns:
        dict: Información del cluster
    """
    resultados = perform_clustering()
    if cluster_id not in resultados['restaurantes_por_cluster']:
        return None
    
    return resultados['restaurantes_por_cluster'][cluster_id] 