#!/usr/bin/python
# -*- coding: utf-8 -*-
"""
Spočítá hloubku, kterou musi mit ploška na hřídeli, pokud znám průměr hřídele a žádanou
šířku plošky.
Umí spočítat i čtverec na hřídeli, přepínač je v prvním parametru.
Created on 22/02/2021, 14:03

@author: David Potucek
"""

from math import sqrt

# Mock functions for testing
def str_enum_usr_in(prompt, options, default):
    return default

def num_usr_in(prompt, default):
    return default

try:
    from daptools.myTools import str_enum_usr_in, num_usr_in
except ImportError:
    pass  # Use mock functions defined above


class PlochyNaHrideli:
    """Trida pro vypocet hloubky plosky a ctverce na hrideli."""
    
    def hloubka_plosky(self, prumer, sirka_plosky):
        """Vypocte hloubku plosky na hrideli.
        Ploska je tetrava rovnobezna s osou; hloubka je vzdalenost tetivy od obvodu:
        h = R - sqrt(R^2 - (w/2)^2).
        :param prumer: prumer hridele v mm
        :param sirka_plosky: sirka plosky v mm
        :return: hloubka rezu v mm
        """
        if sirka_plosky > prumer:
            raise ValueError("Šířka plošky nemůže být větší než průměr hřídele")
        polomer = prumer / 2
        h = polomer - sqrt(polomer ** 2 - (sirka_plosky / 2) ** 2)
        return h

    def hloubka_ctverce(self, prumer):
        """Vypocte hloubku maximalniho ctverce na hrideli (ctverec vepsany kruznici).
        Hrana a = D/sqrt(2), hrana je od osy ve vzdalenosti a/2, takze
        h = R - a/2 = R * (1 - 1/sqrt(2)).
        :param prumer: prumer hridele v mm
        :return: tuple (hloubka rezu v mm, delka hrany ctverce v mm)
        """
        delka_hrany = prumer / sqrt(2)
        hloubka = prumer / 2 - delka_hrany / 2
        return hloubka, delka_hrany
    
    def hloubka_ctverce_custom(self, prumer, delka_hrany):
        """Vypocte hloubku ctverce na hrideli pro zadanou delku hrany.
        :param prumer: prumer hridele v mm
        :param delka_hrany: pozadovana delka hrany ctverce v mm
        :return: hloubka rezu v mm
        """
        if delka_hrany > prumer:
            raise ValueError("Délka hrany čtverce nemůže být větší než průměr hřídele")

        # Ctverec je na ose; vzdalenost od stredu k jeho hrane je a/2.
        hloubka = prumer / 2 - delka_hrany / 2
        return hloubka


# Zachovani zpetne kompatibility
def hloubka_plosky(prumer, sirka_plosky):
    pnh = PlochyNaHrideli()
    return pnh.hloubka_plosky(prumer, sirka_plosky)

def hloubka_ctverce(prumer):
    pnh = PlochyNaHrideli()
    hloubka, delka_hrany = pnh.hloubka_ctverce(prumer)
    return hloubka  # zachovani zpetne kompatibility - vraci jen hloubku

def hloubka_ctverce_custom(prumer, delka_hrany):
    pnh = PlochyNaHrideli()
    return pnh.hloubka_ctverce_custom(prumer, delka_hrany)


if __name__ == "__main__":
    pnh = PlochyNaHrideli()
    defaultPrumer = 25
    defaultSirkaPlosky = 7
    varianty = ('c', 'p')
    choice = str_enum_usr_in('chces spocitat ctverec {zadej c, nebo nic}, nebo plošku na hřídeli {zadej p}', varianty, 'c')
    if choice == 'c':           # pocitame ctverec
        print('počítáme čtverec na hřídeli.')
        prumer = num_usr_in('Zadej průměr hřídele: ', defaultPrumer)
        hloubkaRezu, delkaHrany = pnh.hloubka_ctverce(prumer)
        print('Pro průměr hřídele {}mm je hloubka řezu čtverce {:3.2f}mm a délka hrany {:3.2f}mm'.format(prumer, hloubkaRezu, delkaHrany))
    else:
        print('počítáme plošku na hřídeli.')
        prumer = num_usr_in('Zadej průměr hřídele: ', defaultPrumer)
        sirkaPlosky = num_usr_in('Zadej šířku plošky: ', defaultSirkaPlosky)
        hloubkaRezu = pnh.hloubka_plosky(prumer, sirkaPlosky)
        print('Pro průměr hřídele {}mm a šířku plošky {}mm je hloubka řezu {:3.2f}'.
              format(prumer, sirkaPlosky, hloubkaRezu))