# app/routes.py
from flask import render_template, request, jsonify
from bson.objectid import ObjectId
from .db import get_database
from app.utils.location import fetch_municipio_coordenadas
from .utils.distance_calculator import calculate_distance
from .data_loader import initialize_database
import json, requests

def configure_routes(app):

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.route('/init_db')
    def init_db():
        initialize_database()
        return "✅ Base de datos inicializada desde CSV."

    @app.route('/buscar_restaurantes')
    def buscar_restaurantes():
        db = get_database()

        query = request.args.get('query', '').strip()
        municipio = request.args.get('municipio', '').strip()
        user_location_raw = request.args.get('user_location', '').strip()

        user_location = None

        if municipio:
            lat, lon = fetch_municipio_coordenadas(municipio)
            if lat and lon:
                user_location = [lat, lon]

        if not user_location and user_location_raw:
            try:
                coords = json.loads(user_location_raw)
                if isinstance(coords, list) and len(coords) == 2:
                    user_location = coords
            except:
                pass

        restaurantes = []

        if query:
            restaurantes_nombre = list(db["restaurantes"].find({
                "nombre": {"$regex": query, "$options": "i"}
            }))

            platos = list(db["platos"].find({
                "nombre": {"$regex": query, "$options": "i"}
            }))
            plato_ids = [p["_id"] for p in platos]

            restaurantes_plato = []
            if plato_ids:
                menu_items = db["menu_restaurante"].find({"plato_id": {"$in": plato_ids}})
                restaurante_ids = list({item["restaurante_id"] for item in menu_items})
                restaurantes_plato = list(db["restaurantes"].find({
                    "_id": {"$in": restaurante_ids}
                }))

            todos = restaurantes_nombre + restaurantes_plato
            restaurantes_dict = {str(r['_id']): r for r in todos}
            restaurantes = list(restaurantes_dict.values())
        else:
            restaurantes = list(db["restaurantes"].find())

        if user_location:
            for r in restaurantes:
                if 'location' in r and isinstance(r['location'], list) and len(r['location']) == 2:
                    r['distance'] = calculate_distance(user_location, r['location'])
                else:
                    r['distance'] = None
            restaurantes.sort(key=lambda r: r['distance'] if r['distance'] is not None else float('inf'))

        return render_template('search_results.html', results=restaurantes)

    @app.route('/mapa')
    def mapa():
        db = get_database()
        restaurantes = list(db["restaurantes"].find())
        return render_template('map.html', restaurantes=restaurantes)

    @app.route('/restaurante/<restaurante_id>')
    def ver_restaurante(restaurante_id):
        db = get_database()
        try:
            restaurante_obj_id = ObjectId(restaurante_id)
            restaurante = db["restaurantes"].find_one({"_id": restaurante_obj_id})
        except Exception as e:
            print(" Error de ObjectId:", e)
            return jsonify({"error": "ID de restaurante inválido"}), 400

        if not restaurante:
            return jsonify({"error": "Restaurante no encontrado"}), 404

        menu_items = list(db["menu_restaurante"].find({"restaurante_id": restaurante_obj_id}))
        print(" Restaurante ID:", restaurante_obj_id)
        print(" Menú encontrado:", menu_items)

        plato_ids = [item["plato_id"] for item in menu_items]
        platos_dict = {
            plato["_id"]: plato
            for plato in db["platos"].find({"_id": {"$in": plato_ids}})
        }

        menu = []
        for item in menu_items:
            plato = platos_dict.get(item["plato_id"])
            if plato:
                menu.append({
                    "plato": plato,
                    "precio": item["precio"]
                })

        return render_template('restaurant_menu.html', restaurante=restaurante, menu=menu)