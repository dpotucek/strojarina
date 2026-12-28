#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regular polygon profiles cut on a round shaft.

A regular n-gon centred on the shaft axis is described by its
circumradius (centre -> corner) and its inradius (centre -> face):

    a      = 2 * circumradius * sin(pi/n)       edge length
    inrad  = circumradius * cos(pi/n)           centre -> face
    h      = R - inrad                          depth of cut per face

Two questions are answered for every polygon:

  * ``max``  - the largest n-gon that still fits inside the shaft of
               diameter D: its corners lie on the circumference, so
               circumradius = R and
                   a = D * sin(pi/n),   h = R * (1 - cos(pi/n)).
  * ``edge`` - how deep the faces must be cut so that the edge measures
               the requested a (the polygon keeps the axis):
                   h = R - a / (2 * tan(pi/n)),
               valid up to a = D * tan(pi/n) (faces tangent to the shaft).
  * ``stock`` - the smallest stock that yields a given edge, corners
               left sharp (full edge, no rounded corners): the stock
               circle must pass through the corners,
                   D_min = a / sin(pi/n),   SW = a * cot(pi/n).
  * ``eccentric`` - the same edge cut off-centre on a dividing head with
               three sectors: the first cut is made at the vertex
               position (offset e0 from the axis) and the face carries
               over to the next position, so the face width is the
               across-flats measure of the centred polygon,
                   W = a * cot(pi/n),
               and the index offsets (the axial eccentricity of the bit
               for the k-th sector) are
                   e_k = R - (W/2) * cos(2*pi*k/n),  k = 0..n-1,
               e0 = R - W/2 is the first cut (the vertex), the largest
               value is the last cut (the opposite flat / face).

n = 4 reduces to the old square formulas (a = D/sqrt(2), h = R - a/2).
"""

import math


def _check_sides(sides):
    """Validate the number of sides of the polygon (integer >= 3)."""
    if isinstance(sides, bool) or not isinstance(sides, int):
        raise ValueError("Počet stran musí být celé číslo")
    if sides < 3:
        raise ValueError("Mnohoúhelník musí mít alespoň 3 strany")


def _check_positive(value, name):
    """Validate a positive length."""
    if value <= 0:
        raise ValueError(f"{name} musí být větší než 0")


class ShaftPolygon:
    """Výpočty pravidelných mnohoúhelníků na hřídeli (čtverec, šestihran, ...)."""

    def max_polygon(self, sides, diameter):
        """Největší pravidelný n-úhelník, který se vejde do průměru hřídele.

        Rohy leží na obvodu hřídele (vepsaný), strana a = D*sin(pi/n),
        hloubka řezu h = R*(1 - cos(pi/n)).

        :param sides: počet stran n (celé číslo >= 3)
        :param diameter: průměr hřídele v mm
        :return: dict s klíči edge_length, depth, across_flats, inradius
        """
        _check_sides(sides)
        _check_positive(diameter, "Průměr hřídele")
        radius = diameter / 2.0
        edge_length = diameter * math.sin(math.pi / sides)
        inradius = radius * math.cos(math.pi / sides)
        depth = radius - inradius
        return {
            'sides': sides,
            'diameter': diameter,
            'edge_length': edge_length,
            'depth': depth,
            'inradius': inradius,
            'across_flats': 2.0 * inradius,
        }

    def polygon_for_edge(self, sides, diameter, edge_length):
        """Hloubka řezu pro n-úhelník s danou délkou hrany na hřídeli.

        Mnohoúhelník je na ose; stěny jsou ve vzdálenosti
        a / (2*tan(pi/n)) od osy, hloubka h = R - a / (2*tan(pi/n)).

        :param sides: počet stran n (celé číslo >= 3)
        :param diameter: průměr hřídele v mm
        :param edge_length: požadovaná délka hrany v mm
        :return: dict s klíči edge_length, depth, across_flats, inradius
        """
        _check_sides(sides)
        _check_positive(diameter, "Průměr hřídele")
        _check_positive(edge_length, "Délka hrany")
        radius = diameter / 2.0
        inradius = edge_length / (2.0 * math.tan(math.pi / sides))
        if inradius > radius:
            raise ValueError(
                "Délka hrany je pro daný průměr příliš velká "
                "(stěny by ležely mimo hřídel)")
        return {
            'sides': sides,
            'diameter': diameter,
            'edge_length': edge_length,
            'depth': radius - inradius,
            'inradius': inradius,
            'across_flats': 2.0 * inradius,
        }

    def max_edge(self, sides, diameter):
        """Největší možná hrana n-úhelníku na hřídeli (stěny na tečně): D*tan(pi/n)."""
        _check_sides(sides)
        _check_positive(diameter, "Průměr hřídele")
        return diameter * math.tan(math.pi / sides)

    def eccentric_for_edge(self, sides, diameter, edge_length, eccentricity):
        """Excentrický řez n-úhelníku: mnohoúhelník posunutý mimo osu hřídele.

        Mnohoúhelník o hraně a (opsaná Rc = a/(2 sin(pi/n)), vepsaná
        r = a/(2 tan(pi/n))) je posunutý o excentricitu e od osy hřídele;
        směr posunu je totožný s vnější normálou plochy k = 0. Hloubka
        řezu na plochu k (od obvodu k rovině plochy) je
            h_k = R - r - e*cos(2*pi*k/n),  k = 0..n-1.
        Všechny rohy zůstanou v materiálu, pokud e + Rc <= R, tj.
            e_max = R - Rc.

        :param sides: počet stran n (celé číslo >= 3)
        :param diameter: průměr hřídele v mm
        :param edge_length: délka hrany v mm
        :param eccentricity: posunutí osy mnohoúhelníku od osy hřídele v mm
        :return: dict s klíči edge_length, eccentricity, eccentricity_max,
                 depths (seznam po plochách), depth_min, depth_max,
                 across_flats, circumradius, inradius
        """
        _check_sides(sides)
        _check_positive(diameter, "Průměr hřídele")
        _check_positive(edge_length, "Délka hrany")
        if isinstance(eccentricity, bool) or eccentricity < 0:
            raise ValueError("Excentricita nesmí být záporná")
        radius = diameter / 2.0
        circumradius = edge_length / (2.0 * math.sin(math.pi / sides))
        inradius = edge_length / (2.0 * math.tan(math.pi / sides))
        e_max = radius - circumradius
        if eccentricity > e_max + 1e-12:
            raise ValueError(
                "Excentricita je příliš velká – rohy by vyšly mimo hřídel "
                f"(max. {e_max:.3f} mm)")
        depths = [radius - inradius - eccentricity * math.cos(2.0 * math.pi * k / sides)
                  for k in range(sides)]
        return {
            'sides': sides,
            'diameter': diameter,
            'edge_length': edge_length,
            'eccentricity': eccentricity,
            'eccentricity_max': e_max,
            'depths': depths,
            'depth_min': min(depths),
            'depth_max': max(depths),
            'across_flats': 2.0 * inradius,
            'circumradius': circumradius,
            'inradius': inradius,
        }

    @staticmethod
    def shim_for_eccentricity(eccentricity):
        """Tloušťka podložky pod jednu čelist tříčelisťového sklíčidla pro excentricitu e.

        Tři čelisti po 120°: posun osy o e otevře na dvou nepodložených
        čelistech mezeru e*cos(60°) = e/2; sklíčidlo při dotažení pojede
        o e/2 dál a o stejných e/2 i podložená čelist, takže podložka musí
        nahradit e + e/2 = 1,5*e.
        """
        if eccentricity < 0:
            raise ValueError("Excentricita nesmí být záporná")
        return 1.5 * eccentricity

    @staticmethod
    def eccentricity_for_shim(shim):
        """Excentricita, kterou v tříčelisťovém sklíčidle vyvolá podložka tloušťky s (e = 2s/3)."""
        if shim < 0:
            raise ValueError("Tloušťka podložky nesmí být záporná")
        return shim / 1.5

    def stock_for_edge(self, sides, edge_length):
        """Nejmenší materiál (kruh), ze kterého jde vyřezat n-úhelník o dané hraně.

        Rohy zůstávají ostré (celá délka hrany, žádné zaoblení): kruh musí
        projít rohy, takže jeho průměr je opsaná kružnice mnohoúhelníku
            D_min = a / sin(pi/n),
        a SW (mezi protilehlými plochami, pro sudé n) = a * cot(pi/n).

        :param sides: počet stran n (celé číslo >= 3)
        :param edge_length: požadovaná délka hrany v mm
        :return: dict s klíči edge_length, diameter (minimum), across_flats,
                 inradius, circumradius
        """
        _check_sides(sides)
        _check_positive(edge_length, "Délka hrany")
        circumradius = edge_length / (2.0 * math.sin(math.pi / sides))
        inradius = edge_length / (2.0 * math.tan(math.pi / sides))
        return {
            'sides': sides,
            'edge_length': edge_length,
            'diameter': 2.0 * circumradius,
            'inradius': inradius,
            'circumradius': circumradius,
            'across_flats': 2.0 * inradius,
        }


# Pravidelné profily nabízené v UI: (id, počet stran, název CZ, název EN).
# Čtverec je zároveň profilem n=4, pod kterým se skrývají dřívější funkce.
POLYGONS = (
    {'id': 'triangle', 'sides': 3, 'name_cz': 'Trojúhelník', 'name_en': 'Triangle'},
    {'id': 'square', 'sides': 4, 'name_cz': 'Čtverec', 'name_en': 'Square'},
    {'id': 'hexagon', 'sides': 6, 'name_cz': 'Šestihran', 'name_en': 'Hexagon'},
    {'id': 'octagon', 'sides': 8, 'name_cz': 'Osmihran', 'name_en': 'Octagon'},
    {'id': 'dodecagon', 'sides': 12, 'name_cz': 'Dvanáctihran', 'name_en': 'Dodecagon'},
)


def polygon_by_id(polygon_id):
    """Vrátí definici profilu podle id, nebo vyhodí ValueError."""
    for polygon in POLYGONS:
        if polygon['id'] == polygon_id:
            return polygon
    raise ValueError(f"Neznámý profil: {polygon_id}")
