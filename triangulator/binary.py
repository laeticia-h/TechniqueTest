def decode_pointset(data):
    nb_points = int.from_bytes(data[0:4], "little")
    if len(data) < 4 or len(data) != 4 + nb_points * 8:
        raise ValueError("taille des données incorrecte")

    points = []
    for i in range(nb_points):
        coordonnees = []
        for j in range(2):
            position = 4 + i * 8 + j * 4
            bits = int.from_bytes(data[position : position + 4], "little")
            signe = bits // 2**31
            exposant = (bits // 2**23) % 256
            mantisse = bits % 2**23

            valeur = 0.0
            if exposant == 255:
                valeur = float("nan")
            elif exposant != 0:
                valeur = (1 + mantisse / 2**23) * 2 ** (exposant - 127)
            if signe == 1:
                valeur = -valeur
            coordonnees.append(valeur)
        points.append((coordonnees[0], coordonnees[1]))
    return points


def encode_pointset(points):
    resultat = len(points).to_bytes(4, "little")

    for point in points:
        for valeur in point:
            bits = 0
            if str(valeur) == "nan":
                bits = 0x7fc00000
            elif valeur != 0:
                signe = 0
                if valeur < 0:
                    signe = 1
                    valeur = -valeur
                exposant = 0
                while valeur >= 2:
                    valeur = valeur / 2
                    exposant = exposant + 1
                while valeur < 1:
                    valeur = valeur * 2
                    exposant = exposant - 1
                mantisse = round((valeur - 1) * 2**23)
                bits = signe * 2**31 + (exposant + 127) * 2**23 + mantisse
            resultat = resultat + bits.to_bytes(4, "little")
    return resultat


def encode_triangles(points, triangles):
    resultat = encode_pointset(points)
    resultat = resultat + len(triangles).to_bytes(4, "little")
    for triangle in triangles:
        for indice in triangle:
            resultat = resultat + indice.to_bytes(4, "little")
    return resultat