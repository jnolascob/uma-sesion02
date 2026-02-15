import json
import urllib.request
from datetime import datetime

# ══════════════════════════════════════
# Funciones que el chatbot puede llamar
# ══════════════════════════════════════

def obtener_fecha_hora():
    """Devuelve la fecha y hora actual."""
    ahora = datetime.now()
    return json.dumps({
        "fecha": ahora.strftime("%d/%m/%Y"),
        "hora": ahora.strftime("%H:%M"),
        "dia_semana": ahora.strftime("%A")
    })


def calcular_precio(producto: str, cantidad: int, precio_unitario: float):
    """Calcula el precio total de un producto con IGV incluido."""
    subtotal = cantidad * precio_unitario
    iva = subtotal * 0.18
    total = subtotal + iva
    return json.dumps({
        "producto": producto,
        "cantidad": cantidad,
        "precio_unitario": precio_unitario,
        "subtotal": round(subtotal, 2),
        "iva": round(iva, 2),
        "total": round(total, 2)
    })

def obtener_clima():
    """Obtiene el pronóstico del clima actual desde Open-Meteo (Berlín por defecto)."""
    url = "https://api.open-meteo.com/v1/forecast?latitude=-12.0453041&longitude=-77.2394714&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
    return json.dumps({
        "actual": {
            "temperatura_c": data["current"]["temperature_2m"],
            "viento_km_h": data["current"]["wind_speed_10m"],
            "hora": data["current"]["time"],
        },
        "unidades": data["current_units"],
        "hourly": data["hourly"],
    })

# ══════════════════════════════════════
# Definición de herramientas para OpenAI
# ══════════════════════════════════════

HERRAMIENTAS = [
    {
        "type": "function",
        "name": "obtener_fecha_hora",
        "description": "Obtiene la fecha y hora actual del sistema. Usa esta función cuando el usuario pregunte por la fecha, la hora o el día de la semana.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "calcular_precio",
        "description": "Calcula el precio total de un producto incluyendo IVA (18%). Usa esta función cuando el usuario pida calcular costos o presupuestos.",
        "parameters": {
            "type": "object",
            "properties": {
                "producto": {
                    "type": "string",
                    "description": "Nombre del producto"
                },
                "cantidad": {
                    "type": "integer",
                    "description": "Cantidad de unidades"
                },
                "precio_unitario": {
                    "type": "number",
                    "description": "Precio por unidad en pesos"
                }
            },
            "required": ["producto", "cantidad", "precio_unitario"],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "obtener_clima",
        "description": "Obtiene el pronóstico del clima actual (temperatura, viento) y datos horarios. Usa esta función cuando el usuario pregunte por el clima o el tiempo.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    }
]


# ══════════════════════════════════════
# Registro de funciones disponibles
# ══════════════════════════════════════

FUNCIONES_DISPONIBLES = {
    "obtener_fecha_hora": obtener_fecha_hora,
    "calcular_precio": calcular_precio,
    "obtener_clima": obtener_clima,
}
