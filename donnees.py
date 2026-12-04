import json
ficher="radios.json"
def charger_radios():
    try:
        with open(ficher,"r",encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
def souvegarder_radios(elements):
    try:
        with open(ficher,"w",encoding="utf-8") as f:
            json.dump(elements, f, indent=2, ensure_ascii=False)
    except OSError :
        print("erreur de sauvegarde")

