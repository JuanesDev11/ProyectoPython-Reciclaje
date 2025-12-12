from .Arbol import Arbol
from .NodoO import Nodo
class ArbolResiduos(Arbol):
    #Constructor
    def __init__(self):
        self.raiz=Nodo("Residuos")
    #Metodo para crear arbol
    def construirArbol(self):
        residuos=self.generarLista("TipoResiduo.txt")
        self.agregarHijos(residuos,self.raiz)
        for tipo in residuos:
            nombre=tipo.elemento
            tipoResiduos=self.generarLista(nombre+".txt")
            self.agregarHijos(tipoResiduos,tipo)
    
    #Metodo para buscar
    def buscar(self,buscado):
        return self.buscarR(self.raiz,buscado)
    
    def ver_hijosd(self, nodo):
        hijos=[]
        for hijo in nodo.hijos:
            hijos.append(hijo.elemento)
        return hijos