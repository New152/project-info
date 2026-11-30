"""Flask application for Radio Map."""

from __future__ import annotations

import os

from flask import Flask, Response, jsonify, render_template, request

import api
import donnees

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/healthz")
def healthz():
    return jsonify({"status": "ok"})


@app.get("/api/top")
def top():
    return jsonify(api.top_stations(24))


@app.get("/api/search")
def search():
    nom = request.args.get("q", "").strip()
    if not nom:
        return jsonify([])

    stations = api.chercher_stations(nom, 24)
    if stations:
        historique = donnees.charger_radios()
        historique.append({"recherche": nom, "resultats": len(stations)})
        donnees.sauvegarder_radios(historique[-20:])
    return jsonify(stations)


@app.get("/api/pays")
def pays():
    return jsonify(api.liste_pays())


@app.get("/api/pays/<path:nom>")
def par_pays(nom):
    return jsonify(api.stations_par_pays(nom, 24))


@app.get("/api/proxy")
def proxy():
    # Resolve the stream from Radio Browser using its station UUID; never accept
    # a caller-supplied URL, which could turn this endpoint into an open proxy.
    station_id = request.args.get("id", "")
    if not station_id:
        return jsonify({"error": "Missing station id"}), 400

    upstream = api.ouvrir_flux(station_id)
    if upstream is None:
        return jsonify({"error": "Station stream unavailable"}), 502

    content_type = upstream.headers.get("Content-Type", "audio/mpeg")
    response = Response(
        upstream.iter_content(chunk_size=8192),
        content_type=content_type,
        status=upstream.status_code,
    )
    response.call_on_close(upstream.close)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=False,
    )
