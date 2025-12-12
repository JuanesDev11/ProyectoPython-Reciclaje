
from .Arbol import Arbol
from .NodoO import Nodo

class ArbolLocalidades(Arbol):
    #Constructor
    def __init__(self):
        super().__init__()
        
    #Metodo para construir arbol
    def construirArbol(self):
        localidades = self.generarLista("Localidades.txt")
        pregunta1 = self.agregarPregunta("A qué localidad pertenece?", self.raiz)
        self.agregarHijos(localidades, pregunta1)
        for i in range(len(localidades) - 1):
            localidad = localidades[i]
            nombre = localidad.elemento
            pregunta = self.agregarPregunta("A qué barrio pertenece?", localidad)
            barrios = self.generarLista(nombre + ".txt")
            self.agregarHijos(barrios, pregunta)
        sumapaz = localidades[-1]
        nombre_sumapaz=sumapaz.elemento
        pregunta2 = self.agregarPregunta("A qué vereda pertenece?", sumapaz)
        veredas = self.generarLista("Sumapaz.txt")
        self.agregarHijos(veredas, pregunta2)

    #Metodo para buscar
    def buscar(self,buscado):
        return self.buscarR(self.raiz,buscado)
