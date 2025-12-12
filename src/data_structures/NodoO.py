class Nodo:
    #Constructor
    def __init__(self, elemento: str):
        self.elemento: str= elemento
        self.padre:Nodo = None 
        self.pregunta:Nodo = None 
        self.hijos: list=[]
