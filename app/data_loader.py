import os
import csv
from .db import get_database


def initialize_database():
    db = get_database()

    csv_path = "restaurantes.csv"
    if not os.path.exists(csv_path):
        print(f" No se encontró el archivo '{csv_path}'")
        return

    print(" Se limpiarán los  datos anteriores")
    db["restaurantes"].delete_many({})
    db["platos"].delete_many({})
    db["menu_restaurante"].delete_many({})
    print(" Colecciones vaciadas.")

    print(" Se procedena a importar los datos del CSV")

    restaurantes_col = db["restaurantes"]
    platos_col = db["platos"]
    menu_col = db["menu_restaurante"]

    restaurantes_map = {}
    platos_map = {}

    with open(csv_path, newline='', encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        print(" Cabeceras detectadas:", reader.fieldnames)

        for row in reader:
            nombre_restaurante = row["nombre_restaurante"]
            if nombre_restaurante not in restaurantes_map:
                restaurante = {
                    "nombre": nombre_restaurante,
                    "direccion": row["direccion"],
                    "descripcion": row["descripcion"],
                    "location": [float(row["latitud"]), float(row["longitud"])]  # Asegúrate de que latitud y longitud sean números flotantes
                }
                restaurante_id = restaurantes_col.insert_one(restaurante).inserted_id
                restaurantes_map[nombre_restaurante] = restaurante_id
            else:
                restaurante_id = restaurantes_map[nombre_restaurante]

            nombre_plato = row["nombre_plato"]
            key_plato = (nombre_plato, row["descripcion_plato"])
            if key_plato not in platos_map:
                plato = {
                    "nombre": nombre_plato,
                    "descripcion": row["descripcion_plato"]
                }
                plato_id = platos_col.insert_one(plato).inserted_id
                platos_map[key_plato] = plato_id
            else:
                plato_id = platos_map[key_plato]

            menu_col.insert_one({
                "restaurante_id": restaurante_id,
                "plato_id": plato_id,
                "precio": float(row["precio"])
            })

    print(" CSV importado correctamente.")
