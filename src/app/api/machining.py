"""Machining endpoints: knurling, shaft surfaces, material bending, cutting conditions."""

import math

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float, safe_int
from knurling import count_crest_num4_dia
from material_bending_diagram import render as render_bending_diagram
from plochyNaHrideli import PlochyNaHrideli
from shaft_polygons import POLYGONS, ShaftPolygon, polygon_by_id
from shaft_polygon_diagram import render as render_polygon_diagram
from cutting_conditions import (
    DEFAULT_MACHINE_SPEEDS,
    MATERIALS,
    OPERATIONS,
    TOOLS,
    calculate_conditions,
    get_recommendations,
)


bp = Blueprint('machining', __name__)


@bp.route('/api/knurling', methods=['POST'])
def calculate_knurling():
    data = request.get_json(silent=True) or {}
    try:
        pitch = safe_float(data.get('pitch'), 'pitch')
        diameter = safe_float(data.get('diameter'), 'diameter')
        crest_count, required_circumference, ideal_diameter = count_crest_num4_dia(pitch, diameter)

        result = {
            'success': True,
            'pitch': pitch,
            'diameter': diameter,
            'crest_count': crest_count,
            'required_circumference': round(required_circumference, 3),
            'ideal_diameter': round(ideal_diameter, 2),
            'diameter_difference': round(ideal_diameter - diameter, 2)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/shaft-surfaces', methods=['POST'])
def calculate_shaft_surfaces():
    data = request.get_json(silent=True) or {}
    try:
        calculation_type = data.get('type')  # 'flat' or 'square'
        diameter = safe_float(data.get('diameter'), 'diameter')
        pnh = PlochyNaHrideli()

        if calculation_type == 'square':
            depth, edge_length = pnh.hloubka_ctverce(diameter)
            result = {
                'success': True,
                'type': 'square',
                'diameter': diameter,
                'depth': round(depth, 2),
                'edge_length': round(edge_length, 2)
            }
        elif calculation_type == 'square_custom':
            edge_length = safe_float(data.get('edge_length'), 'edge_length')
            depth = pnh.hloubka_ctverce_custom(diameter, edge_length)
            result = {
                'success': True,
                'type': 'square_custom',
                'diameter': diameter,
                'edge_length': edge_length,
                'depth': round(depth, 2)
            }
        else:  # flat surface
            width = safe_float(data.get('width'), 'width')
            depth = pnh.hloubka_plosky(diameter, width)
            result = {
                'success': True,
                'type': 'flat',
                'diameter': diameter,
                'width': width,
                'depth': round(depth, 2)
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/shaft-polygon', methods=['POST'])
def calculate_shaft_polygon():
    """Regular polygon on a round shaft.

    Request: {"polygon": "hexagon" | "square" | ..., "sides": 6 (optional),
              "mode": "max" | "edge" | "stock",
              "diameter": 25,               (max, edge)
              "edge_length": 15}            (edge, stock)
    Modes:
      max   - largest n-gon inscribed in the shaft of the given diameter
      edge  - cut depth for a requested edge on the given shaft
      stock - smallest stock circle (diameter) that yields the edge with
              sharp corners: D_min = a / sin(pi/n)
    The polygon id decides the side count; ``sides`` is accepted for callers
    that only know the number.
    """
    data = request.get_json(silent=True) or {}
    try:
        polygon = polygon_by_id(data.get('polygon')) if data.get('polygon') else None
        sides = polygon['sides'] if polygon else safe_int(data.get('sides'), 'sides')
        if polygon is None:
            polygon = next((p for p in POLYGONS if p['sides'] == sides), None)
        polygon_id = polygon['id'] if polygon else str(sides)

        mode = data.get('mode')
        sp = ShaftPolygon()

        if mode == 'max':
            diameter = safe_float(data.get('diameter'), 'diameter')
            result = sp.max_polygon(sides, diameter)
        elif mode == 'edge':
            diameter = safe_float(data.get('diameter'), 'diameter')
            edge_length = safe_float(data.get('edge_length'), 'edge_length')
            result = sp.polygon_for_edge(sides, diameter, edge_length)
        elif mode == 'stock':
            edge_length = safe_float(data.get('edge_length'), 'edge_length')
            stock = sp.stock_for_edge(sides, edge_length)
            diameter = stock['diameter']
            result = sp.max_polygon(sides, diameter)
        elif mode == 'ecc':
            diameter = safe_float(data.get('diameter'), 'diameter')
            edge_length = safe_float(data.get('edge_length'), 'edge_length')
            eccentricity = safe_float(data.get('eccentricity', 0.0), 'eccentricity')
            result = sp.eccentric_for_edge(sides, diameter, edge_length, eccentricity)
        else:
            raise ValueError("Mode must be 'max', 'edge', 'stock' or 'ecc'")

        across_flats = result['across_flats'] if sides % 2 == 0 else None
        lang = 'en' if data.get('lang') == 'en' else 'cz'
        if mode == 'ecc':
            eccentricity = result['eccentricity']
            diagram = render_polygon_diagram(
                sides, diameter, result['edge_length'], result['depth_min'],
                result['across_flats'], polygon_id, mode, lang=lang,
                eccentricity=eccentricity)
            return jsonify({
                'success': True,
                'polygon': polygon_id,
                'sides': sides,
                'mode': mode,
                'diameter': round(diameter, 3),
                'edge_length': round(result['edge_length'], 3),
                'eccentricity': round(eccentricity, 3),
                'eccentricity_max': round(result['eccentricity_max'], 3),
                'depths': [round(d, 3) for d in result['depths']],
                'depth_min': round(result['depth_min'], 3),
                'depth_max': round(result['depth_max'], 3),
                'across_flats': round(result['across_flats'], 3) if sides % 2 == 0 else None,
                'shim': round(sp.shim_for_eccentricity(eccentricity), 3),
                'diagram': diagram,
            })
        return jsonify({
            'success': True,
            'polygon': polygon_id,
            'sides': sides,
            'mode': mode,
            'diameter': round(diameter, 3),
            'edge_length': round(result['edge_length'], 3),
            'depth': round(result['depth'], 3),
            'across_flats': round(across_flats, 3) if across_flats is not None else None,
            'max_edge': round(sp.max_edge(sides, diameter), 3),
            'diagram': render_polygon_diagram(
                sides, diameter, result['edge_length'], result['depth'],
                result['across_flats'], polygon_id, mode, lang=lang),
        })
    except Exception as e:
        return api_error_response(e)


@bp.route('/api/material-bending', methods=['POST'])
def calculate_material_bending():
    data = request.get_json(silent=True) or {}
    try:
        thickness = safe_float(data.get('thickness'), 'thickness')  # mm
        radius = safe_float(data.get('radius'), 'radius')        # mm
        angle = safe_float(data.get('angle'), 'angle')          # degrees

        # Convert to inches for calculation (as in original)
        thickness_in = thickness / 25.4
        radius_in = radius / 25.4

        # Convert angle to radians
        angle_rad = math.radians(angle)

        # Calculate x factor based on radius/thickness ratio
        x = 0.4 * thickness_in
        if radius_in < (2 * thickness_in):
            x = 0.3333 * thickness_in
        if radius_in > (4 * thickness_in):
            x = 0.5 * thickness_in

        # Calculate lengths
        material_length_in = angle_rad * (radius_in + x)
        outer_length_in = angle_rad * (radius_in + thickness_in)
        inner_length_in = angle_rad * radius_in

        # Convert back to mm
        material_length = material_length_in * 25.4
        outer_length = outer_length_in * 25.4
        inner_length = inner_length_in * 25.4

        result = {
            'success': True,
            'thickness': thickness,
            'radius': radius,
            'angle': angle,
            'material_length': round(material_length, 2),
            'outer_length': round(outer_length, 2),
            'inner_length': round(inner_length, 2),
            'diagram': render_bending_diagram(radius, thickness, angle,
                                              lang=data.get('lang', 'cz')),
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/cutting-conditions/recommendations')
def cutting_conditions_recommendations():
    return jsonify({
        "materials": MATERIALS,
        "tools": TOOLS,
        "operations": OPERATIONS,
        "recommendations": get_recommendations(),
    })


@bp.route('/api/cutting-conditions/calculate', methods=['POST'])
def calculate_cutting_conditions():
    data = request.get_json(silent=True) or {}
    try:
        speed_values = data.get("machine_speeds", DEFAULT_MACHINE_SPEEDS)
        if isinstance(speed_values, str):
            speed_values = [safe_float(value.strip(), "machine_speeds")
                            for value in speed_values.split(",") if value.strip()]
        elif isinstance(speed_values, list):
            speed_values = [safe_float(value, "machine_speeds") for value in speed_values]
        else:
            raise ValueError("Machine speeds must be a comma-separated string or a list")
        result = calculate_conditions(
            material=data.get("material"),
            tool=data.get("tool"),
            operation=data.get("operation"),
            diameter=safe_float(data.get("diameter"), "diameter"),
            cutting_speed=safe_float(data.get("cutting_speed"), "cutting_speed"),
            feed=safe_float(data.get("feed"), "feed"),
            machine_speeds=speed_values,
            teeth=safe_int(data.get("teeth", 1), "teeth"),
        )
        return jsonify({"success": True, **result})
    except (ValueError, TypeError) as error:
        return jsonify({"success": False, "error": str(error)}), 400
