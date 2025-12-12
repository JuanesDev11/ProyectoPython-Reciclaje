from abc import ABC, abstractmethod
from src.data_structures.NodoO import Nodo
import os

class Arbol(ABC):

    def __init__(self):
        self.raiz=Nodo("Bogotá")
    
    
    @abstractmethod
    def construirArbol(self):
        pass

    """
    Metodo para generar lista de Nodos
     Parametro: archivo que va a leer
    """
    def generarLista(self, archivo):
        barrios = []
        try:
            PROYECTO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            RUTA_RECURSOS = os.path.join(PROYECTO_ROOT, "Recursos")
            ruta_archivo = os.path.join(RUTA_RECURSOS, archivo)
    
            with open(ruta_archivo, 'r', encoding='utf-8') as leer:
                for linea in leer:
                    barrio = linea.strip()
                    if barrio:
                        nodo = Nodo(barrio)
                        barrios.append(nodo)
        except Exception as e:
            print(f"Error: {e}")
        return barrios
    #Metodos para enlazar
    """
    Metodo para agregar hijos
     Parametro: hijos - Lista de nodos hijos
     Parametro: origen - Nodo padre
    """
    def agregarHijos(self, hijos, origen):
        for hijo in hijos:
            hijo.padre = origen
        origen.hijos.extend(hijos)

    """
    Metodo para agregar pregunta
     Parametro: Pregunta - Pregunta para agregar
     Parametro: Origen- Nodo padre
    """
    def agregarPregunta(self, pregunta, origen):
        nodoPregunta = Nodo(pregunta)
        nodoPregunta.padre = origen
        origen.pregunta = nodoPregunta
        return nodoPregunta
     #Metodo para buscar
    @abstractmethod
    def buscar(self,buscado):
        pass
    def buscarR(self,nodo,buscado):
        if nodo is not None:
            if nodo.elemento.lower()== buscado.lower():
                return nodo
            if nodo.pregunta is not None:
                encontrado=self.buscarR(nodo.pregunta,buscado)
                if encontrado is not None:
                    return encontrado
            if nodo.hijos: 
                for nodo1 in nodo.hijos:
                    encontrado=self.buscarR(nodo1,buscado)
                    if encontrado is not None:
                        return encontrado
        return None
    
    def ver_pregunta(self, padre):
        return padre.pregunta.elemento
    
    def ver_hijos(self, pregunta):
        hijos=[]
        for hijo in pregunta.hijos:
            hijos.append(hijo.elemento)
        return hijos
