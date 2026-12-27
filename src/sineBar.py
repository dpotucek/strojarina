#!/usr/bin/python
# -*- coding: utf-8 -*-
"""
Created on 3.11.2016

@author: David Potucek
"""

import math

# Mock tools module for testing
class MockTools:
    @staticmethod
    def num_usr_in(prompt, default):
        return default
    
    @staticmethod
    def str_enum_usr_in(prompt, options, default):
        return default

try:
    import daptools.myTools as tools
except ImportError:
    tools = MockTools()

def get_user_input():
    m = 'c'
    a = 15
    cyl = 20
    m = tools.str_enum_usr_in('do you want to use link method or method of contacting cylinders?: ', ('l', 'c'), m)
    a = tools.num_usr_in("required angle?: ", a)
    cyl = tools.num_usr_in('size of the bigger cylinder?: ', cyl)
    return m, a, cyl

def validate_sine_bar_geometry(angle, big_cylinder, small_cylinder, centre_distance):
    """Common validity checks for the two-roller sine-bar setup.

    Raises ValueError when the angle is outside (0, 90) deg, a diameter is
    not positive, or the rollers would overlap: the centre distance must be
    at least (d1 + d2) / 2.  The touching case (equality) is the contact
    method and is allowed.
    """
    if not (0 < angle < 90):
        raise ValueError("angle must be between 0 and 90 degrees")
    if big_cylinder <= 0 or small_cylinder <= 0:
        raise ValueError("roller diameters must be greater than 0")
    min_centre = (big_cylinder + small_cylinder) / 2
    if centre_distance + 1e-9 < min_centre:
        raise ValueError(
            "centre distance {} is too small: rollers would overlap "
            "(need at least {:.2f})".format(centre_distance, min_centre))


def calculate_link_sine_bar(angle, cyl):
    rozvor = tools.num_usr_in('cylinder center distance?:', 3)
    prumer = 2 * rozvor * math.sin(0.5 * math.radians(angle)) + cyl
    validate_sine_bar_geometry(angle, cyl, prumer, rozvor)
    print('size of bigger cylinder {} and distance between centers of {}'.format(cyl, rozvor))
    print('smaller cylinder diameter to obtain angle of {} is {}.'.format(angle, prumer))
    return prumer


def calculate_contact_sine_bar(angle, cyl):
    vyraz_sinu = math.sin(0.5 * math.radians(angle))
    prumer = cyl * (1 - vyraz_sinu)/(1 + vyraz_sinu)
    validate_sine_bar_geometry(angle, cyl, prumer, (cyl + prumer) / 2)
    print('smaller cylinder diameter to obtain angle of {} deg is {}.'.format(angle, prumer))
    print('with diameter of bigger cylinder of {}'.format(cyl))
    return prumer

def test_link_method():
    dist = calculate_link_sine_bar(10, 0.375)
    print('\n\nTEST Result: with default value of link [3], result shall be {}, is {}'.format(0.8979, dist))
    import sys
    sys.exit()

def test_contact_method():
    dist = calculate_contact_sine_bar(1.5, 0.75)
    print('\n\nTEST Result: result shall be {}, is {}'.format(0.7306, dist))
    import sys
    sys.exit()


if __name__ == "__main__":
    print('Program to calculate sine bar cylinders.')
    method, angle, cSize = get_user_input()

    if method == 'l':
        calculate_link_sine_bar(angle, cSize)
    else:
        calculate_contact_sine_bar(angle, cSize)