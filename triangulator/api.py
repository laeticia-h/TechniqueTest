"""API HTTP du Triangulator."""

from flask import Flask

from triangulator.binary import decode_pointset, encode_triangles
from triangulator.triangulation import triangulation


def create_app(fetch):
    app = Flask(__name__)

    @app.route("/triangulation/<pointset_id>")
    def get_triangulation(pointset_id):
        morceaux = pointset_id.split("-")
        tailles = []
        for morceau in morceaux:
            tailles.append(len(morceau))
        if tailles != [8, 4, 4, 4, 12]:
            return {"code": "INVALID_POINTSET_ID", "message": "Id invalide"}, 400

        for caractere in pointset_id.replace("-", ""):
            if caractere not in "0123456789abcdefABCDEF":
                return {"code": "INVALID_POINTSET_ID", "message": "Id invalide"}, 400

        try:
            data = fetch(pointset_id)
        except ValueError:
            return {"code": "POINTSET_NOT_FOUND", "message": "Id inconnu"}, 404
        except Exception:
            return {"code": "SERVICE_UNAVAILABLE", "message": "PointSetManager KO"}, 503

        if data is None:
            return {"code": "SERVICE_UNAVAILABLE", "message": "PointSetManager KO"}, 503

        try:
            points = decode_pointset(data)
        except ValueError:
            return {"code": "INVALID_DATA", "message": "PointSet corrompu"}, 503

        try:
            triangles = triangulation(points)
        except Exception:
            triangles = []
        if len(triangles) == 0:
            return {"code": "TRIANGULATION_FAILED", "message": "Echec du calcul"}, 500

        resultat = encode_triangles(points, triangles)
        return resultat, 200, {"Content-Type": "application/octet-stream"}

    @app.errorhandler(404)
    def route_inconnue(erreur):
        return {"code": "NOT_FOUND", "message": "Route inconnue"}, 404

    return app