import requests

def fetch_municipio_coordenadas(municipio):
    url = f"https://nominatim.openstreetmap.org/search?city={municipio}&country=Spain&format=json"
    headers = {
        "User-Agent": "FootRouteApp/1.0 (tucorreo@dominio.com)"  # IMPORTANTE: Nominatim requiere un User-Agent
    }
    response = requests.get(url, headers=headers)
    data = response.json()
    if data:
        return float(data[0]['lat']), float(data[0]['lon'])
    return None, None