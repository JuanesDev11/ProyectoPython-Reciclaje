import json
import re

def leer_tipos_residuos(archivo_txt):
    residuos_por_centro = {}
    
    with open(archivo_txt, 'r', encoding='utf-8') as file:
        contenido = file.read()

    centros = re.split(r'\n(?=[^\n]+\nTipo:)', contenido)
    
    for centro in centros:
        if 'Tipo:' in centro:
            lineas = centro.strip().split('\n')
            nombre = lineas[0].strip()

            tipo_linea = lineas[1].replace('Tipo:', '').strip()
            
            if tipo_linea:

                tipos = [t.strip() for t in tipo_linea.split(',')]
                residuos_por_centro[nombre] = tipos
            else:
                residuos_por_centro[nombre] = []
    
    return residuos_por_centro


def normalizar_nombre(nombre):

    nombre = nombre.lower()
    reemplazos = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'ñ': 'n', 'ü': 'u'
    }
    for original, reemplazo in reemplazos.items():
        nombre = nombre.replace(original, reemplazo)
    return nombre.strip()


def encontrar_tipos(nombre_centro, residuos_dict):
    nombre_normalizado = normalizar_nombre(nombre_centro)
    
    for key in residuos_dict.keys():
        if normalizar_nombre(key) == nombre_normalizado:
            return residuos_dict[key]
    
    for key in residuos_dict.keys():
        key_normalizado = normalizar_nombre(key)
        if key_normalizado in nombre_normalizado or nombre_normalizado in key_normalizado:
            return residuos_dict[key]
    
    return []


def main():
    print("📖 Leyendo archivo TXT...")
    residuos_por_centro = leer_tipos_residuos('tipo_de_residuo.txt')
    print(f"✓ Se encontraron {len(residuos_por_centro)} centros en el TXT")
    
    print("\n📖 Leyendo archivo JSON...")
    with open('centros_acopio_original.json', 'r', encoding='utf-8') as file:
        centros = json.load(file)
    print(f"✓ Se encontraron {len(centros)} centros en el JSON")
    
    print("\n🔄 Procesando centros...")
    centros_encontrados = 0
    centros_no_encontrados = []
    
    for centro in centros:
        nombre = centro['nombre']
        tipos_residuos = encontrar_tipos(nombre, residuos_por_centro)
        centro['acepta'] = tipos_residuos
        
        if tipos_residuos:
            centros_encontrados += 1
            print(f"  ✓ {nombre}: {len(tipos_residuos)} tipos de residuos")
        else:
            centros_no_encontrados.append(nombre)
            print(f"  ⚠ {nombre}: No se encontró información")
    
    with open('centros_reciclaje_actualizado.json', 'w', encoding='utf-8') as file:
        json.dump(centros, file, ensure_ascii=False, indent=2)
    
    print(f"\n✓ Archivo guardado como: centros_reciclaje_actualizado.json")
    print(f"\n📊 Resumen:")
    print(f"  • Centros con información: {centros_encontrados}")
    print(f"  • Centros sin información: {len(centros_no_encontrados)}")
    
    if centros_no_encontrados:
        print(f"\n⚠ Centros sin información encontrada:")
        for nombre in centros_no_encontrados:
            print(f"  - {nombre}")
    
    print(f"\n📋 Ejemplo del primer centro:")
    print(json.dumps(centros[0], indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()