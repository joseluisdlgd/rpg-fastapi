import json
import os
import random
from uuid import uuid4
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="RPG API - Gestión y Batallas")

# --- 1. PERSISTENCIA DE DATOS ---
CHARACTERS_FILE = "characters_db.json"
BATTLES_FILE = "battles_db.json"

def load_data(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    return []

def save_data(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

# Cargar datos al iniciar
characters = load_data(CHARACTERS_FILE)
battles = load_data(BATTLES_FILE)

# --- 2. MODELOS DE DATOS (Pydantic) ---

class Character(BaseModel):
    name: str
    skin_color: str
    race: str
    strength: int
    agility: int
    magic: int
    knowledge: int

class BattleRequest(BaseModel):
    id_1: str
    id_2: str

# --- 3. ENDPOINTS: 6.1 GESTIÓN DE PERSONAJES ---

@app.post("/characters", status_code=201)
def create_character(char: Character):
    new_char = char.dict()
    new_char["id"] = str(uuid4())
    characters.append(new_char)
    save_data(CHARACTERS_FILE, characters)
    return new_char

@app.get("/characters")
def list_characters():
    return characters

@app.get("/characters/{id}")
def get_character(id: str):
    for c in characters:
        if c["id"] == id:
            return c
    raise HTTPException(status_code=404, detail="Personaje no encontrado")

@app.put("/characters/{id}")
def update_character(id: str, updated_data: Character):
    for c in characters:
        if c["id"] == id:
            c.update(updated_data.dict())
            c["id"] = id  # Asegurar que el ID no cambie
            save_data(CHARACTERS_FILE, characters)
            return c
    raise HTTPException(status_code=404, detail="Personaje no encontrado")

@app.delete("/characters/{id}")
def delete_character(id: str):
    for i, c in enumerate(characters):
        if c["id"] == id:
            characters.pop(i)
            save_data(CHARACTERS_FILE, characters)
            return {"mensaje": "Personaje eliminado correctamente"}
    raise HTTPException(status_code=404, detail="Personaje no encontrado")

# --- 4. ENDPOINTS: 6.2 SISTEMA DE BATALLAS ---

@app.post("/battle")
def start_battle(battle_request: BattleRequest):
    # Buscar personajes
    p1 = next((c for c in characters if c["id"] == battle_request.id_1), None)
    p2 = next((c for c in characters if c["id"] == battle_request.id_2), None)

    if not p1 or not p2:
        raise HTTPException(status_code=404, detail="Uno o ambos personajes no existen")

    # LÓGICA DE COMBATE DEFINIDA:
    # Fuerza -> Daño físico base
    # Agilidad -> Bonus de evasión/velocidad
    # Magia -> Bonus de ataques especiales
    # Conocimiento -> Bonus de estrategia
    def calcular_puntos(c):
        fisico = c["strength"] * 1.5
        evasion = c["agility"] * 0.8
        magia = c["magic"] * 1.2
        estrategia = c["knowledge"] * 1.0
        suerte = random.randint(1, 20)
        return fisico + evasion + magia + estrategia + suerte

    score1 = calcular_puntos(p1)
    score2 = calcular_puntos(p2)

    # Determinar ganador
    if score1 > score2:
        ganador = p1["name"]
        resumen = f"{p1['name']} ganó gracias a su superioridad en combate."
    elif score2 > score1:
        ganador = p2["name"]
        resumen = f"{p2['name']} superó a su rival en el campo de batalla."
    else:
        ganador = "Empate"
        resumen = "Ambos luchadores demostraron igual destreza."

    # Crear resultado detallado
    resultado_batalla = {
        "id_batalla": str(uuid4()),
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ganador": ganador,
        "puntajes": {
            p1["name"]: round(score1, 2),
            p2["name"]: round(score2, 2)
        },
        "resumen": resumen
    }

    # Guardar en el historial de batallas
    battles.append(resultado_batalla)
    save_data(BATTLES_FILE, battles)

    return resultado_batalla

@app.get("/battles")
def get_battle_history():
    """Opcional: Permite ver todas las batallas guardadas"""
    return battles