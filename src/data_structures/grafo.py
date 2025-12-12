import json
import math
import os

class Nodo:
   
    def __init__(self, id_nodo, data):
        
        self.id = id_nodo     
        self.data = data      
        
        if "lat" in data:
            self.lat = float(data["lat"])
        elif "latitude" in data:
            self.lat = float(data["latitude"])
        else:
            raise ValueError(f"No se encontró campo de latitud en el nodo {id_nodo}")
        
        if "lon" in data:
            self.lon = float(data["lon"])
        elif "longitude" in data:
            self.lon = float(data["longitude"])
        else:
            raise ValueError(f"No se encontró campo de longitud en el nodo {id_nodo}")

    def __repr__(self):
        
        return f"Nodo({self.id}, {self.data.get('nombre', self.data.get('name', ''))})"

"""
    Calcula la distancia entre dos puntos geográficos usando la fórmula de Haversine.
    
    Args:
        lat1 (float): Latitud del primer punto
        lon1 (float): Longitud del primer punto
        lat2 (float): Latitud del segundo punto
        lon2 (float): Longitud del segundo punto
    
    Returns:
        float: Distancia en km entre los dos puntos
    """
def haversine(lat1, lon1, lat2, lon2):
    
    R = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (math.sin(dlat/2)**2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2)

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


class Grafo:
 

    def __init__(self):

        
        self.nodo = {} 
        self.adj = {}       


    """
        Añade un nodo al grafo.
        
        Args:
            id_nodo (str): Identificador único del nodo
            data (dict): Información del nodo (nombre, coordenadas, etc.)
        
        Returns:
            Ninguno
    """
    def añadir_nodo(self, id_nodo, data):
        
        if id_nodo in self.nodo:
            return
        nodo = Nodo(id_nodo, data)
        self.nodo[id_nodo] = nodo
        self.adj[id_nodo] = {}

    """
        Añade una arista bidireccional entre dos nodos.
        
        Args:
            a (str): ID del primer nodo
            b (str): ID del segundo nodo
            peso (float): Peso de la arista (distancia en km)
        
        Returns:
            Ninguno
        
    """
    def añadir_arista(self, a, b, peso):
        
        if a not in self.nodo or b not in self.nodo:
            raise ValueError("Uno de los nodos no existe")
        self.adj[a][b] = peso
        self.adj[b][a] = peso   
    
    """
        Lista todos los IDs de los barrios en el grafo.
        Los barrios tienen IDs que comienzan con "B".
        
        Returns:
            list: Lista de IDs de barrios (ej: ["B1", "B2", ...])
    """
    def listar_barrios(self):
        
        return [nid for nid in self.nodo if nid.startswith("B")]
    
    """
        Lista todos los IDs de los centros de reciclaje en el grafo.
        Los centros tienen IDs que comienzan con "C".
        
        Returns:
            list: Lista de IDs de centros (ej: ["C1", "C2", ...])
    """
    def listar_centros(self):
        
        return [nid for nid in self.nodo if nid.startswith("C")]

    def get_node(self, node_id):
        """
        Obtiene un nodo del grafo por su ID.
        
        Args:
            node_id (str): ID del nodo a buscar
        
        Returns:
            Nodo: Objeto Nodo si existe, None si no existe
        """
        return self.nodo.get(node_id)
    
    """
        Carga los datos de barrios y centros desde archivos JSON.
    
        Args:
            barrios_file (str): Ruta al archivo JSON con información de barrios
                           (usa "latitude" y "longitude")
            centros_file (str): Ruta al archivo JSON con información de centros
                           (usa "lat" y "lon")
    
        Returns:
            Ninguno
    
    """
    def cargar_json(self, barrios_file, centros_file):
        
        
 
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        RUTA_RECURSOS = os.path.join(BASE_DIR, "Recursos")
 
        ruta_barrios = os.path.join(RUTA_RECURSOS, barrios_file)
        ruta_centros = os.path.join(RUTA_RECURSOS, centros_file)

        with open(ruta_barrios, "r", encoding="utf-8") as f:
            barrios = json.load(f)

        for i, b in enumerate(barrios, start=1):

            lat = b.get("latitude") or b.get("lat")
            lon = b.get("longitude") or b.get("lon")
        
            if lat is None or lon is None:
                continue
            
            node_id = f"B{i}"
            self.añadir_nodo(node_id, b)


        with open(ruta_centros, "r", encoding="utf-8") as f:
            centros = json.load(f)

        for i, c in enumerate(centros, start=1):

            lat = c.get("lat") or c.get("latitude")
            lon = c.get("lon") or c.get("longitude")
        
            if lat is None or lon is None:
                continue
            
            node_id = f"C{i}"
            self.añadir_nodo(node_id, c)

    """
        Normaliza un texto eliminando acentos y convirtiendo a minúsculas.
        Útil para comparaciones de strings insensibles a acentos.
        
        Args:
            texto (str): Texto a normalizar
        
        Returns:
            str: Texto normalizado (minúsculas, sin acentos)
    """
    def normalizar_texto(self, texto):
        
        if not texto:
            return ""
        texto = texto.lower().strip()
        reemplazos = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'ñ': 'n', 'ü': 'u'
        }
        for original, reemplazo in reemplazos.items():
            texto = texto.replace(original, reemplazo)
        return texto
    
    """
        Verifica si un centro de reciclaje acepta un tipo específico de residuo.
        
        Args:
            centro_id (str): ID del centro a verificar
            tipo_residuo (str): Tipo de residuo a buscar (ej: "Plástico", "Vidrio")
        
        Returns:
            bool: True si el centro acepta ese tipo de residuo, False en caso contrario
    """
    def centro_acepta_residuo(self, centro_id, tipo_residuo):
        
        centro = self.nodo.get(centro_id)
        if not centro:
            return False

        acepta = centro.data.get("acepta", [])
        if not acepta:
            return False

        for item in acepta:
            if self.normalizar_texto(item) == "todo tipo de residuos":
                return True

        tipo_normalizado = self.normalizar_texto(tipo_residuo)

        for item in acepta:
            item_normalizado = self.normalizar_texto(item)
            if tipo_normalizado in item_normalizado or item_normalizado in tipo_normalizado:
                return True
        
        return False
    
    """
        Obtiene todos los tipos de residuos únicos disponibles en los centros.
        
        Returns:
            list: Lista ordenada de tipos de residuos únicos (ej: ["Plástico", "Vidrio", ...])
        
        
    """
    def obtener_tipos_residuos(self):
        
        tipos = set()
        for cid in self.listar_centros():
            centro = self.nodo[cid]
            acepta = centro.data.get("acepta", [])
            for residuo in acepta:
                if residuo:  # Ignorar strings vacíos
                    tipos.add(residuo)
        return sorted(list(tipos))

    """
        Conecta cada barrio con los k centros de reciclaje más cercanos.
        Crea las aristas del grafo basándose en distancias geográficas.
        
        Args:
            tipo_residuo (str, opcional): Tipo de residuo para filtrar centros.
                                          Si se especifica, solo conecta con centros
                                          que acepten ese tipo de residuo.
            k (int, opcional): Número de centros más cercanos con los que conectar
                               cada barrio. Por defecto 5.

    """
    def conectar_barrios_con_centros(self, tipo_residuo=None, k=5):
        
        for bid in self.listar_barrios():
            b = self.nodo[bid]
            lista_distancias = []

            for cid in self.listar_centros():
                c = self.nodo[cid]
                
                if tipo_residuo and not self.centro_acepta_residuo(cid, tipo_residuo):
                    continue
                
                d = haversine(b.lat, b.lon, c.lat, c.lon)
                lista_distancias.append((cid, d))

            lista_distancias.sort(key=lambda x: x[1])
            cercanos = lista_distancias[:k]

            for cid, dist in cercanos:
                self.añadir_arista(bid, cid, dist)
    
    """
        Implementa el algoritmo de Dijkstra para encontrar los caminos más cortos
        desde un nodo inicial a todos los demás nodos del grafo.
        
        Args:
            inicio (str): ID del nodo de inicio
        
        Returns:
            tupla: (distancias, previos)
                - distancias (dict): Diccionario {nodo_id: distancia_mínima_desde_start}
                - previos (dict): Diccionario {nodo_id: nodo_previo_en_camino_óptimo}
        
    """
    def dijkstra(self, inicio):
        
        if inicio not in self.nodo:
            raise KeyError(f"El nodo {inicio} no existe en el grafo")

        dist = {n: float("inf") for n in self.nodo}
        prev = {n: None for n in self.nodo}
        dist[inicio] = 0

        visitados = set()

        while len(visitados) < len(self.nodo):
            current = min(
                (n for n in self.nodo if n not in visitados),
                key=lambda n: dist[n],
                default=None
            )

            if current is None or dist[current] == float("inf"):
                break

            visitados.add(current)

            for vecino, peso in self.adj[current].items():
                nueva = dist[current] + peso
                if nueva < dist[vecino]:
                    dist[vecino] = nueva
                    prev[vecino] = current

        return dist, prev

    """
        Encuentra el centro de reciclaje más cercano a un barrio usando Dijkstra.
        
        Args:
            barrio_id (str): ID del barrio desde el cual buscar (ej: "B1")
        
        Returns:
            dict o None: Diccionario con información del centro más cercano:
                {
                    'id': ID del centro (str),
                    'lat': latitud (float),
                    'lon': longitud (float),
                    'distancia': distancia en km según Dijkstra (float),
                    'nombre': nombre del centro (str),
                    'direccion': dirección del centro (str),
                    'localidad': localidad del centro (str),
                    'acepta': lista de tipos de residuos que acepta (list)
                }
                Retorna None si el barrio no existe o no hay centros accesibles.
        
    """

    def centro_mas_cercano_dijkstra(self, barrio_id):
        
        if barrio_id not in self.nodo:
            return None

        distancias, _ = self.dijkstra(barrio_id)

        centro_mas_cercano = None
        distancia_minima = float('inf')

        for cid in self.listar_centros():
            if distancias[cid] < distancia_minima:
                distancia_minima = distancias[cid]
                centro_mas_cercano = cid

        if centro_mas_cercano and distancia_minima != float('inf'):
            nodo_centro = self.nodo[centro_mas_cercano]
            return {
                'id': centro_mas_cercano,
                'lat': nodo_centro.lat,
                'lon': nodo_centro.lon,
                'distancia': distancia_minima,
                'nombre': nodo_centro.data.get('nombre', 'Sin nombre'),
                'direccion': nodo_centro.data.get('direccion', 'N/A'),
                'localidad': nodo_centro.data.get('localidad', 'N/A'),
                'acepta': nodo_centro.data.get('acepta', [])
            }
        
        return None

    """
        Encuentra el camino más corto entre dos nodos usando Dijkstra.
        
        Args:
            inicio (str): ID del nodo de inicio
            fin (str): ID del nodo de destino
        
        Returns:
            tuple: (camino, distancia)
                - camino (list): Lista de IDs de nodos en el camino óptimo
                                 (ej: ["B1", "C5"])
                - distancia (float): Distancia total del camino en km
                                     (float('inf') si no hay camino)
        
    """
    def camino_mas_corto(self, inicio, fin):
       
        dist, prev = self.dijkstra(inicio)

        if dist[fin] == float("inf"):
            return [], float("inf")

        camino = []
        actual = fin
        while actual is not None:
            camino.append(actual)
            actual = prev[actual]

        camino.reverse()
        return camino, dist[fin]


