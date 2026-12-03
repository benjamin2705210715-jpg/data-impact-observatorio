import json
from typing import Any
import requests

# Endpoint CKAN público de datos.gob.cl (reemplazable desde la barra lateral)
DEFAULT_API_URL = (
    "https://datos.gob.cl/api/3/action/datastore_search"
    "?resource_id=6a32d6f8-0263-4449-9c23-4781174a881d&limit=500"
)

FALLBACK_RECORDS: list[dict[str, Any]] = [
    {
        "comuna": "Santiago",
        "region": "Metropolitana",
        "categoria_servicio": "Salud Primaria",
        "anio": "2024",
        "poblacion_objetivo": 480000,
        "atenciones_realizadas": 612000,
    },
    {
        "comuna": "La Cisterna",
        "region": "Metropolitana",
        "categoria_servicio": "Salud Primaria",
        "anio": "2024",
        "poblacion_objetivo": 105000,
        "atenciones_realizadas": 118500,
    },
    {
        "comuna": "Puente Alto",
        "region": "Metropolitana",
        "categoria_servicio": "Seguridad Vecinal",
        "anio": "2024",
        "poblacion_objetivo": 620000,
        "atenciones_realizadas": 495000,
    },
    {
        "comuna": "Valparaíso",
        "region": "Valparaíso",
        "categoria_servicio": "Salud Primaria",
        "anio": "2024",
        "poblacion_objetivo": 315000,
        "atenciones_realizadas": 289000,
    },
    {
        "comuna": "Viña del Mar",
        "region": "Valparaíso",
        "categoria_servicio": "Medio Ambiente",
        "anio": "2024",
        "poblacion_objetivo": 335000,
        "atenciones_realizadas": 352000,
    },
    {
        "comuna": "Concepción",
        "region": "Biobío",
        "categoria_servicio": "Salud Primaria",
        "anio": "2024",
        "poblacion_objetivo": 240000,
        "atenciones_realizadas": 261000,
    },
    {
        "comuna": "Temuco",
        "region": "La Araucanía",
        "categoria_servicio": "Seguridad Vecinal",
        "anio": "2024",
        "poblacion_objetivo": 295000,
        "atenciones_realizadas": 221000,
    },
    {
        "comuna": "Antofagasta",
        "region": "Antofagasta",
        "categoria_servicio": "Medio Ambiente",
        "anio": "2024",
        "poblacion_objetivo": 410000,
        "atenciones_realizadas": 348000,
    },
]


def obtener_datos(url: str = DEFAULT_API_URL, timeout: int = 15) -> tuple[list[dict[str, Any]], bool]:
    """
    Obtiene registros desde una API pública de datos.gob.cl.
    Retorna (registros, uso_respaldo) para evitar caídas ante indisponibilidad externa.
    """
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        payload = json.loads(response.text)

        if isinstance(payload, dict):
            if "result" in payload and isinstance(payload["result"], dict):
                records = payload["result"].get("records", [])
                if isinstance(records, list) and len(records) > 0:
                    return records, False
            if "records" in payload and isinstance(payload["records"], list) and len(payload["records"]) > 0:
                return payload["records"], False
            if "data" in payload and isinstance(payload["data"], list) and len(payload["data"]) > 0:
                return payload["data"], False
        elif isinstance(payload, list) and len(payload) > 0:
            return payload, False

        return FALLBACK_RECORDS, True
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return FALLBACK_RECORDS, True
