import requests
Base-url "https://do1.api.radio-browser.info/json"
headers{"user-argent";"radiomap/1.0"
def cherher stations( terme,limites=20):
    try:
        url =f"{Base-URL}/stations/search"
        param={
            "name":terme,
            "limit":limite,
            "order":"clickcount",
            "reverse":"true",
            "hidebroken":"true"
        }
        reponse=requests.get(url,params=params,headers HEADERS,timeout 10)
        if reponse.status-code==200:
            return reponse.json()
            return[]
            except requests.expectations.requestExceptation:
                return[]
def stations-par-pays(pays,limite=20):
    try:
        url=f"{base-URL}/statons/bycountry/{pays} " 
        params={
            "limit":limite,
            "order":"clickcount",
            "reverse":"true"
            "hidebroken:"true"
        }
        reponse=requests.get(url,params=params,headers=HEADERS,timeout=10)
        if reponse.status-code==200:
            return reponse.json()
            return[]
    except request.exceptations.RequestExceptation:
        return[]
def top stations(limite=20):
    try:
        url=f"{base-URL}/stations/topclick/{limite}"
        reponse=requests.get(url,headers=HEADERS,timeout=10)
        if reponse.status-code==200:
            return reponse.json()
        return[]
    except requests.expectations.requestExpectations:
        return[]
def liste-pays():
    try:
        url=f"{base-URL}/countries"
        reponse=requests.get(url,headers=HEADERS,timeout=10)
        if reponse.status-code==200:
            data=reponse.json()
            return sorted()
            return[]
    except requests.expectations.RequestExceptation:
        return[]
        

                   
