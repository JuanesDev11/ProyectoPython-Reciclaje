import json

with open('barrioos.json', 'r', encoding='utf-8') as file:
    barrios = json.load(file)

for i, barrio in enumerate(barrios, start=1):
    barrio['id'] = f'B{i}'

with open('barrios_con_ids.json', 'w', encoding='utf-8') as file:
    json.dump(barrios, file, ensure_ascii=False, indent=2)
