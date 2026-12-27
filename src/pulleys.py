#!/usr/bin/python 3
# -*- coding: utf-8 -*-
"""
Spocita parametry dvou remenic a delku remene.
Poskytuje dve metody: calculate2Pulleys() a findDrivenDiameter().

calculate2Pulleys() na zaklade dodanych RMP, prumeru obou remenic a vzdalenosti stredu
vrati otacky hnane remenice a celkovou delku remenu.

findDrivenDiameter() na zaklade dodanych otacek a prumeru hnaci remenice a pozadovanych otacek
hnane remenice vrati prumer hnane tak aby mela pozadovane otacky.

Created on 28/06/2018, 10:38

@author: David Potucek
"""

from math import pi as pi

driverRPM = 1450
driverDia = 10
drivenDia = 18
distance = 65


def calculate2_pulleys(RPM, driverDia, drivenDia, distance):
    """Return (driven rpm, open-belt length) for two pulleys.

    Belt length uses the standard open-drive approximation:
    L ~= 2c + (pi/2)*(d1+d2) + (d2-d1)^2/(4c)
    """
    rpm = RPM * (driverDia/drivenDia)
    length = (2 * distance
              + (pi * (driverDia + drivenDia)) / 2
              + (drivenDia - driverDia) ** 2 / (4 * distance))
    return (rpm, length)

def find_driven_diameter(RPMDriver, RPMRequest, driverDia):
    if RPMDriver == RPMRequest:
        return driverDia
    else:
        return RPMDriver * driverDia / RPMRequest

def test_pulley():
    print('\n******************** testovaci run ********************')
    print('pro prumer hnaci remenice o prumeru {} cm, otacky {} RPM,'.format(driverDia, driverRPM))
    print('prumeru hnane remenice {} cm a vzdalenosti stredu remenic od sebe {} cm'.format(drivenDia, distance))
    otacky, delka = calculate2_pulleys(driverRPM, driverDia, drivenDia, distance)
    print('vychazi: otacky hnane remenice: {:.2f} RPM, delka remene: {:.2f} cm'.format(otacky, delka))
    print('')
    print('******************** zpetne ********************')
    prumer = find_driven_diameter(driverRPM, 805, driverDia)
    print('pro remenici o prumeru {} a otackach {} hledame prumer hnane remenice abychom dosahli otacek 805 RPM'.
          format(driverDia, driverRPM))
    print('melo by vyjit neco kolem 18 cm viz vyse, vychazi {:.2f} cm.'.format(prumer))




if __name__ == "__main__":
    test_pulley()

def calculate_compound_pulleys(RPM, d1, d2, d3, d4, c1, c2):
    """Two-stage compound belt drive on a shared intermediate shaft.

    Stage 1: driver d1 (RPM) -> d2 on the intermediate shaft.
    Stage 2: d3 on the same shaft -> d4.

    Returns (n2, n4, ratio, L1, L2):
      n2     intermediate-shaft RPM (= d3 RPM, they share the shaft)
      n4     final driven pulley RPM
      ratio  total speed ratio i = (d2/d1) * (d4/d3)
      L1, L2 open-belt lengths of stage 1 and stage 2 (same approximation
             as calculate2_pulleys)
    """
    for name, value in (('RPM', RPM), ('d1', d1), ('d2', d2), ('d3', d3),
                        ('d4', d4), ('c1', c1), ('c2', c2)):
        if value <= 0:
            raise ValueError(f"{name} must be greater than 0")

    n2 = RPM * (d1 / d2)
    n4 = n2 * (d3 / d4)
    ratio = (d2 / d1) * (d4 / d3)
    length1 = (2 * c1
               + (pi * (d1 + d2)) / 2
               + (d2 - d1) ** 2 / (4 * c1))
    length2 = (2 * c2
               + (pi * (d3 + d4)) / 2
               + (d4 - d3) ** 2 / (4 * c2))
    return (n2, n4, ratio, length1, length2)
