"""Solution dilution and mixing endpoints (redeni)."""

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float
from daptools.redeni import dilution, mixing


bp = Blueprint('mixtures', __name__)


@bp.route('/api/redeni/dilution', methods=['POST'])
def calculate_dilution():
    data = request.get_json(silent=True) or {}

    try:
        v_start = safe_float(data.get('v_start'), 'v_start')
        c_poc = safe_float(data.get('c_poc'), 'c_poc')
        c_cil = safe_float(data.get('c_cil'), 'c_cil')

        v_voda = dilution(v_start, c_poc, c_cil)
        v_final = v_start + v_voda

        result = {
            'success': True,
            'v_start': v_start,
            'c_poc': c_poc,
            'c_cil': c_cil,
            'v_voda': round(v_voda, 4),
            'v_voda_ml': round(v_voda * 1000, 1),
            'v_final': round(v_final, 4)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/redeni/mixing', methods=['POST'])
def calculate_mixing():
    data = request.get_json(silent=True) or {}

    try:
        v_cil = safe_float(data.get('v_cil'), 'v_cil')
        c_poc = safe_float(data.get('c_poc'), 'c_poc')
        c_cil = safe_float(data.get('c_cil'), 'c_cil')

        v_kapalina, v_voda = mixing(v_cil, c_poc, c_cil)

        result = {
            'success': True,
            'v_cil': v_cil,
            'c_poc': c_poc,
            'c_cil': c_cil,
            'v_kapalina': round(v_kapalina, 4),
            'v_kapalina_ml': round(v_kapalina * 1000, 1),
            'v_voda': round(v_voda, 4),
            'v_voda_ml': round(v_voda * 1000, 1)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)
