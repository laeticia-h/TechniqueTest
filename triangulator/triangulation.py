"""Algorithme de triangulation."""

def orientation(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangulation(points):
    if not isinstance(points, list):
        raise ValueError("points doit être une liste")
    for point in points:
        if len(point) != 2:
            raise ValueError("un point doit avoir 2 coordonnées")
        if not isinstance(point[0], (int, float)):
            raise ValueError("x n'est pas un nombre")
        if not isinstance(point[1], (int, float)):
            raise ValueError("y n'est pas un nombre")

    if len(points) < 3:
        return []

    a_trier = []
    for i in range(len(points)):
        a_trier.append([points[i][0], points[i][1], i])
    a_trier.sort()

    indices = []
    for element in a_trier:
        indices.append(element[2])

    triangles, contour = _diviser(points, indices)

    resultat = []
    for triangle in triangles:
            triangle.sort()
            resultat.append((triangle[0], triangle[1], triangle[2]))
    return resultat


def _diviser(
    points: list, indices: list[int], gauche: int = 0, droite: int | None = None
) -> tuple[list, list[int]]:
    if droite is None:
        droite = len(indices) - 1

    if gauche == droite:
        return [], [indices[gauche]]

    milieu = (gauche + droite) // 2
    triangles_gauche, contour_gauche = _diviser(points, indices, gauche, milieu)
    triangles_droite, contour_droite = _diviser(points, indices, milieu + 1, droite)

    ig = contour_gauche.index(indices[milieu])
    idr = contour_droite.index(indices[milieu + 1])
    triangles_milieu, contour = _fusionner(
        points, contour_gauche, contour_droite, ig, idr
    )

    return triangles_gauche + triangles_droite + triangles_milieu, contour


def _fusionner(points, gauche, droite, ig, idr):
    ng = len(gauche)
    nd = len(droite)
    triangles = []

    change = True
    while change:
        change = False
        while orientation(
            points[gauche[ig]], points[droite[idr]], points[gauche[(ig - 1) % ng]]
        ) < 0:
            ig = (ig - 1) % ng
            change = True
        while orientation(
            points[gauche[ig]], points[droite[idr]], points[droite[(idr + 1) % nd]]
        ) < 0:
            idr = (idr + 1) % nd
            change = True

    idr_depart = idr
    pas_gauche = 0
    pas_droite = 0

    while True:
        pg = points[gauche[ig]]
        pd = points[droite[idr]]
        candidat_gauche = points[gauche[(ig + 1) % ng]]
        candidat_droite = points[droite[(idr - 1) % nd]]

        gauche_valide = orientation(pg, pd, candidat_gauche) > 0 and pas_gauche < ng
        droite_valide = orientation(pg, pd, candidat_droite) > 0 and pas_droite < nd

        if not gauche_valide and not droite_valide:
            break

        prendre_droite = False
        if droite_valide and not gauche_valide:
            prendre_droite = True
        if (
            droite_valide
            and gauche_valide
            and orientation(pg, candidat_droite, candidat_gauche) > 0
        ):
            prendre_droite = True

        if prendre_droite:
            triangles.append([gauche[ig], droite[idr], droite[(idr - 1) % nd]])
            idr = (idr - 1) % nd
            pas_droite = pas_droite + 1
        else:
            triangles.append([gauche[ig], droite[idr], gauche[(ig + 1) % ng]])
            ig = (ig + 1) % ng
            pas_gauche = pas_gauche + 1

    contour = []

    nombre = nd - pas_droite + 1
    if nd == 1:
        nombre = 1
    i = idr_depart
    for _ in range(nombre):
        contour.append(droite[i])
        i = (i + 1) % nd

    nombre = ng - pas_gauche + 1
    if ng == 1:
        nombre = 1
    i = ig
    for _ in range(nombre):
        contour.append(gauche[i])
        i = (i + 1) % ng

    return triangles, contour