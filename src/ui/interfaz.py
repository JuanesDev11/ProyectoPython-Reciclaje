import sys
import os

# Agregar la raíz del proyecto al path
PROYECTO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, PROYECTO_ROOT)

import customtkinter as ctk
import folium 
import webview 
import json
from src.data_structures.Arbol_Localidades import ArbolLocalidades
from src.data_structures.grafo import Grafo
from src.data_structures.Arbol_Desechos import ArbolResiduos


import os



# Obtener la raíz del proyecto (carpeta interfaz/)
base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Apuntar a la carpeta Recursos
ruta_json = os.path.join(base_dir, "Recursos", "barrioos.json")

print("Cargando JSON desde:", ruta_json)  # Útil para depurar



with open(ruta_json, "r", encoding="utf-8") as f:
    datos = json.load(f)
    barrios_final = {}
    
    # Llenar el diccionario con los datos del JSON
    for barrio in datos:
        nombre = barrio.get("name", "").strip()
        if nombre and "latitude" in barrio and "longitude" in barrio:
            barrios_final[nombre] = {
                "latitude": barrio["latitude"],
                "longitude": barrio["longitude"]
            }
    
    

    
    
def mostrar_mapa(latb, lonb, lat_centro=None, lon_centro=None, info_centro=None):
        
        mapa = folium.Map(location=[latb, lonb], zoom_start=12)
        folium.Marker([latb,lonb], tooltip="Tu ubicacion", popup="Tu barrio",
                 icon=folium.Icon(color='blue', icon='home', prefix='fa')).add_to(mapa)
        
        if lat_centro and lon_centro and info_centro:
            folium.Marker(
                [lat_centro, lon_centro],
                tooltip=f"♻️ {info_centro['nombre']}", 
                popup="Centro de reciclaje",
                icon=folium.Icon(color='green', icon='recycle', prefix='fa')
            ).add_to(mapa)


        ruta_absoluta = os.path.abspath("mapa.html")
        mapa.save(ruta_absoluta)

        webview.create_window("MAPA", ruta_absoluta)
        webview.start()


class PantallaInicio(ctk.CTkFrame):
    def __init__(self, padre, cambiar_pantalla):
        super().__init__(padre, fg_color="light gray")
      
        ctk.CTkLabel(self, text="Eco", text_color="green", 
                    font=("Arial Rounded MT Bold", 24, "bold")).pack(pady=20)
        
        ctk.CTkLabel(self, text="Cycle🍃", text_color="dark green", 
                    font=("Arial Rounded MT Bold", 32, "bold")).pack(pady=10)
        
        ctk.CTkButton(self, text="♻️", 
                     command=lambda: cambiar_pantalla(pantalla2), 
                     height=100, width=100,font=("Arial Rounded MT Bold", 16),fg_color="#209E31",corner_radius=1000 ).place(relx=0.5,rely=0.45,anchor="center")
        

        
class PantallaDos(ctk.CTkFrame):
    
    def __init__(self, padre, cambiar_pantalla):
        super().__init__(padre, fg_color="light gray")
        
        ctk.CTkButton(self, text="⬅", 
                     command=lambda: cambiar_pantalla(pantalla_inicio), 
                     height=30, width=30, font=("Arial Rounded MT Bold", 16),fg_color="dark green", corner_radius=2000).grid(row=0, column=0, sticky="w", padx=10, pady=10)

        
    
        ctk.CTkLabel(self, text="BIENVENIDO", text_color="green", 
                    font=("Arial Rounded MT Bold", 32, "bold")).grid(row=1, column=0, columnspan=3, pady=20)
        
        ctk.CTkLabel(self, text="Empieza a cambiar el mundo", text_color="black", 
                    font=("Arial Rounded MT Bold", 16)).grid(row=2, column=0, columnspan=3, pady=20)
        
        self.arbol = ArbolLocalidades()
        self.arbol.construirArbol()

        
        self.arbol_desechos = ArbolResiduos()
        self.arbol_desechos.construirArbol()

        self.grafo = Grafo()
        self.grafo.cargar_json("barrioos.json", "centros_acopio_original.json")

        
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, weight=0)
        
        ubicacion=ctk.CTkLabel(self, text="Danos tu ubicacion",text_color="black",
                               font=("Arial Rounded MT Bold",14,"bold"))
        ubicacion.grid(row=2, column=0, sticky= "w", padx=20, pady=(10,6))
        
        if self.arbol.raiz.pregunta:
            localidades_bogota = self.arbol.ver_hijos(self.arbol.raiz.pregunta)
        else:
            localidades_bogota=[]

        self.combo_localidad = ctk.CTkComboBox( 
            self,
            values=localidades_bogota,
            width=250,
            height=35,
            font=("Arial", 12),
            dropdown_font=("Arial", 11),
            state="readonly",
            command=self.on_localidad_seleccionada

        )

        self.combo_localidad.grid(row=3, column=0, sticky="w", padx=20, pady=(0,6))
        self.combo_localidad.set("Selecciona la localidad en la que vives")
        
        self.combo_barrios = ctk.CTkComboBox( 
            self,
            values=["Primero selecciona la localidad"],
            width=250,
            height=35,
            font=("Arial", 12),
            dropdown_font=("Arial", 11),
            state="readonly",
            command=self.on_barrio_seleccionado

        )
        self.combo_barrios.grid(row=4, column=0, sticky="w", padx=20, pady=(0,6))
        self.combo_barrios.set("Selecciona el barrio en el que vives")

        self.combo_veredas = ctk.CTkComboBox( 
            self,
            values=["Primero selecciona un barrio"],
            width=250,
            height=35,
            font=("Arial", 12),
            dropdown_font=("Arial", 11),
            state="readonly",

        )
        self.combo_veredas.grid(row=5, column=0, sticky="w", padx=20, pady=(0,6))
        self.combo_veredas.set("Selecciona la vereda en la que vives")
        
        
        self.nodo_localidad_actual=None
        self.nodo_barrio_actual=None
        self.barrio_id_grafo=None
        self.latb = None
        self.lonb = None
        self.nodo_tipo_desecho_actual=None
        self.tipo_desecho_seleccionado=None
        
        reciclar=ctk.CTkLabel(self, text="Que quieres reciclar",text_color="black",
                               font=("Arial Rounded MT Bold",14,"bold"))
        reciclar.grid(row=2, column=2, sticky= "e", padx=20, pady=(10,6))
        
        
        if self.arbol_desechos.raiz:
            combo_tipo_desechos = self.arbol_desechos.ver_hijosd(self.arbol_desechos.raiz)
        else:
            combo_tipo_desechos=[]
        
        self.combo_tipo_desechos = ctk.CTkComboBox( 
            self,
            values=combo_tipo_desechos,
            width=250,
            height=35,
            font=("Arial", 12),
            dropdown_font=("Arial", 11),
            state="readonly",
            command=self.on_tipo_desecho_seleccionado

        )

        self.combo_tipo_desechos.grid(row=3, column=2, sticky="e", padx=20, pady=(0,6))
        self.combo_tipo_desechos.set("Selecciona el tipo de desecho que quieres reusar")
        
        self.combo_desecho_especifico = ctk.CTkComboBox( 
            self,
            values=["Primero selecciona el tipo"],
            width=250,
            height=35,
            font=("Arial", 12),
            dropdown_font=("Arial", 11),
            state="readonly",
            command=self.on_desecho_especifico_seleccionado

        )

        self.combo_desecho_especifico.grid(row=4, column=2, sticky="e", padx=20, pady=(0,6))
        self.combo_desecho_especifico.set("Selecciona el tipo de desecho especifico")
        
       
        
        
        ctk.CTkButton(self, text="VER EN MAPA", fg_color="#6FF381", 
                text_color="black", command = self.obtener_barrio, 
                    height=40, width=200).grid(row=6, column=1, pady=30)
        
    def on_localidad_seleccionada(self, localidad):
        self.nodo_localidad_actual=None
           
        if self.arbol.raiz.pregunta:   
            for hijo in self.arbol.raiz.pregunta.hijos:
                if hijo.elemento.lower()==localidad.lower():
                    self.nodo_localidad_actual=hijo
                    break

        if self.nodo_localidad_actual and self.nodo_localidad_actual.pregunta:
            barrios=self.arbol.ver_hijos(self.nodo_localidad_actual.pregunta)

            if barrios:
                self.combo_barrios.configure(values=barrios)
                self.combo_barrios.set("Selecciona el barrio en el que vives")
            else:
                self.combo_barrios.configure(values=["No hay barrios para esta localidad"])
                self.combo_barrios.set("No hay barrios")
        else:
            self.combo_barrios.configure(values=["No hay barrios para esta localidad"])
            self.combo_barrios.set("No hay barrios")
        self.combo_veredas.configure(values=["Primero selecciona un barrio"])
        self.combo_veredas.set("Selecciona una vereda")
        self.nodo_barrio_actual=None

    def on_barrio_seleccionado(self, barrio_elegido):
        self.nodo_barrio_actual=None
        self.barrio_id_grafo = None 

        if self.nodo_localidad_actual and self.nodo_localidad_actual.pregunta:
            for hijo in self.nodo_localidad_actual.pregunta.hijos:
                if hijo.elemento.lower()==barrio_elegido.lower():
                    self.nodo_barrio_actual=hijo
                    break

        if barrio_elegido in barrios_final:
            self.latb = barrios_final[barrio_elegido]["latitude"]
            self.lonb = barrios_final[barrio_elegido]["longitude"]
            self.barrio_id_grafo=self.encontrar_barrio_en_grafo(barrio_elegido)

        else:
            self.latb = None
            self.lonb = None
            
            if self.nodo_barrio_actual and self.nodo_barrio_actual.pregunta:
                veredas=self.arbol.ver_hijos(self.nodo_barrio_actual.pregunta)

                if veredas:
                    self.combo_veredas.configure(values=veredas)
                    self.combo_veredas.set("Selecciona la vereda en la que vives")
                else:
                    self.combo_veredas.configure(values=["No hay barrios para esta localidad"])
                    self.combo_veredas.set("No hay barrios")
            else:
                self.combo_veredas.configure(values=["No hay barrios para esta localidad"])
                self.combo_veredas.set("No hay barrios")

    def on_tipo_desecho_seleccionado(self, tipo_elegido):
        self.nodo_tipo_desecho_actual=None
        self.tipo_desecho_seleccionado = tipo_elegido

        for hijo in self.arbol_desechos.raiz.hijos:
            if hijo.elemento.lower()==tipo_elegido.lower():
                self.nodo_tipo_desecho_actual=hijo
                break    

        if self.nodo_tipo_desecho_actual:
            combo_desecho_especifico=[]

            for hijo in self.nodo_tipo_desecho_actual.hijos:
                combo_desecho_especifico.append(hijo.elemento)
            
        if combo_desecho_especifico:
            self.combo_desecho_especifico.configure(values=combo_desecho_especifico)
            self.combo_desecho_especifico.set("Selecciona el desecho especifico")
        else:
            self.combo_desecho_especifico.configure(values="No hay desechos disponibles")
            self.combo_desecho_especifico.set("No hay desechos")
    
    def on_desecho_especifico_seleccionado(self, desecho_especifico):
    
        self.tipo_desecho_seleccionado = desecho_especifico

    def encontrar_barrio_en_grafo(self, nombre_barrio):
    
        for barrio_id in self.grafo.listar_barrios():
            nodo = self.grafo.get_node(barrio_id)
            if nodo:
                nombre_en_grafo = nodo.data.get('name', '').lower()
                if nombre_en_grafo == nombre_barrio.lower():
                    return barrio_id
        return None

    def obtener_centro_mas_cercano(self):
    
        if not self.latb or not self.lonb:
            self.mostrar_error("Por favor selecciona un barrio válido")
            return
    
        if not self.barrio_id_grafo:
            self.mostrar_error("No se pudo encontrar el barrio en el sistema")
            return
    
        if not self.tipo_desecho_seleccionado:
            self.mostrar_error("Por favor selecciona el tipo de desecho a reciclar")
            return
    
        try:
            
            self.grafo.conectar_barrios_con_centros(
                tipo_residuo=self.tipo_desecho_seleccionado,
                k=5
                )
        
        
            centro_info = self.grafo.centro_mas_cercano_dijkstra(self.barrio_id_grafo)
        
            if not centro_info:
                self.mostrar_error(
                    f"No se encontraron centros de reciclaje que acepten '{self.tipo_desecho_seleccionado}' "
                    f"cerca de tu ubicación"
                )
                return
        
        
            mostrar_mapa(
                self.latb, 
                self.lonb,
                centro_info['lat'],
                centro_info['lon'],
                centro_info
            )
        
        except Exception as e:
            self.mostrar_error(f"Error al buscar el centro de reciclaje: {str(e)}")
            print(f"Error detallado: {e}")

    def mostrar_error(self, mensaje):
    
        ventana_error = ctk.CTkToplevel(self)
        ventana_error.title("Error")
        ventana_error.geometry("400x150")
        ventana_error.resizable(False, False)
    
        ctk.CTkLabel(
            ventana_error, 
            text=mensaje,
            font=("Arial", 14),
            wraplength=350
        ).pack(pady=30)
    
        ctk.CTkButton(
            ventana_error,
            text="Aceptar",
            command=ventana_error.destroy,
            fg_color="#209E31"
            ).pack(pady=10)



    def obtener_barrio(self):
        
        barrio_elegido = self.combo_barrios.get()
    
        if not barrio_elegido or barrio_elegido == "Selecciona el barrio en el que vives":
            self.mostrar_error("Por favor selecciona un barrio válido")
            return
    
    
        if barrio_elegido not in barrios_final:
            self.mostrar_error("No se encontraron las coordenadas del barrio")
            return
    
        coordenadas_barrio = barrios_final[barrio_elegido]
        latb = coordenadas_barrio["latitude"]
        lonb = coordenadas_barrio["longitude"]
    
        print(f"\n{'='*50}")
        print(f"Barrio seleccionado: {barrio_elegido}")
        print(f"Coordenadas: ({latb}, {lonb})")
    
    
        if self.tipo_desecho_seleccionado and self.barrio_id_grafo:
            try:
                self.grafo.conectar_barrios_con_centros(
                    tipo_residuo=self.tipo_desecho_seleccionado,
                    k=5
                )

                centro_info = self.grafo.centro_mas_cercano_dijkstra(self.barrio_id_grafo)
            
                if centro_info:
                    print(f"Centro de reciclaje más cercano:")
                    print(f"Nombre: {centro_info['nombre']}")
                    print(f"Dirección: {centro_info['direccion']}")
                    print(f"Localidad: {centro_info['localidad']}")
                    print(f"Distancia: {centro_info['distancia']:.2f} km")
                    print(f"Acepta: {', '.join(centro_info['acepta'])}")
                    print(f"{'='*50}\n")
                
                    mostrar_mapa(
                        latb, 
                        lonb,
                        centro_info['lat'],
                        centro_info['lon'],
                        centro_info
                    )
                else:
                    print(f"No se encontraron centros para '{self.tipo_desecho_seleccionado}'")
                    print(f"Mostrando solo tu ubicación")
                    print(f"{'='*50}\n")
                    mostrar_mapa(latb, lonb)
                
            except Exception as e:
                print(f"Error al buscar centro: {e}")
                print(f"Mostrando solo tu ubicación")
                print(f"{'='*50}\n")
                mostrar_mapa(latb, lonb)
        else:
            print(f"No se seleccionó tipo de desecho")
            print(f"Mostrando solo tu ubicación")
            print(f"{'='*50}\n")
            mostrar_mapa(latb, lonb)



    def ver_barrio(self):

        barrio=self.combo_barrios.get()

def cambiar_pantalla(destino):
    global actual
    
    pantalla_inicio.pack_forget()
    pantalla2.pack_forget()
    
    destino.pack(fill="both", expand=True)    
    pantalla_actual = destino
    

ventana=ctk.CTk()
ventana.title("desechos.com")
ventana.configure(fg_color="purple")
ventana.geometry("1000x1000")


pantalla_inicio=PantallaInicio(ventana, cambiar_pantalla) 
pantalla2=PantallaDos(ventana, cambiar_pantalla)


actual=pantalla_inicio
actual.pack(fill="both",expand=True)
ventana.mainloop()
