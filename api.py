import requests
base_URL="https://de1.api.radio-browser.info/json"
HEADERS={"User-Argent":"radiomap/1.0"}
def chercher_stations( terme,limites=20):
    try:
        url =f"{Base_URL}/stations/search"
        params={
            "name":terme,
            "limit":limite,
            "order":"clickcount",
            "reverse":"true",
            "hidebroken":"true"
        }
        reponse=requests.get(url,params=params,headers=HEADERS,timeout=10)
        if reponse.status_code==200:
            return reponse.json()
            return[]
            except requests.exceptions.RequestException:
                return[]
def stations_par_pays(pays,limite=20):
    try:
        url=f"{base_URL}/stations/bycountry/{pays} " 
        params={
            "limit":limite,
            "order":"clickcount",
            "reverse":"true",
            "hidebroken":"true"
        }
        reponse=requests.get(url,params=params,headers=HEADERS,timeout=10)
        if reponse.status_code==200:
            return reponse.json()
            return[]
    except requests.exceptions.RequestException:
        return[]
def top_stations(limite=20):
    try:
        url=f"{base_url}/stations/topclick/{limite}"
        reponse=requests.get(url,headers=HEADERS,timeout=10)
        if reponse.status_code==200:
            return reponse.json()
        return[]
    except requests.exceptions.RequestException:
        return[]
def liste_pays():
    try:
        url=f"{base_url}/countries"
        reponse=requests.get(url,headers=HEADERS,timeout=10)
        if reponse.status_code==200:
            data=reponse.json()
            return sorted(
                [p for p in data if p.get("stationcount",0)>5],
                key=lambda x:x.get("name","")
            )
            return[]
    except requests.exceptions.RequestException:
        return[]
        

                   
