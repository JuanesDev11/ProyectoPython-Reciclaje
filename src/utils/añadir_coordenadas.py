import requests
import json
import time
import urllib.parse

INPUT = "centros_acopio.json"   # Tu archivo original
OUTPUT = "centros_con_coordenadas.json"

PHOTON_URL = "https://photon.komoot.io/api/"

with open(INPUT, "r", encoding="utf-8") as f:
    puntos = json.load(f)

results = []

for i, p in enumerate(puntos, start=1):
    nombre = p.get("nombre", "").strip()
    localidad = p.get("localidad", "").strip()

    # Consulta principal: nombre + localidad + Bogotá
    q = f"{nombre}, {localidad}, Bogotá, Colombia"

    print(f"[{i}/{len(puntos)}] buscando → {q}")

    params = {"q": q, "limit": 5}
    url = PHOTON_URL + "?" + urllib.parse.urlencode(params)

    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()

        data = r.json()
        features = data.get("features", [])

        if features:
            coords = features[0]["geometry"]["coordinates"]
            lon = coords[0]
            lat = coords[1]
        else:
            lat = None
            lon = None

    except Exception as e:
        print("  Error:", e)
        lat = None
        lon = None

    # Crear salida simple solo con lat/lon añadidas
    p_out = dict(p)
    p_out["lat"] = lat
    p_out["lon"] = lon

    results.append(p_out)

    time.sleep(0.5)  # cortesía para no saturar Photon

# Guardar archivo
with open(OUTPUT, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Listo. Resultado guardado en:", OUTPUT)
