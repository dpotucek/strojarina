"""Thread-related endpoints: differential threads, thread search, tapping drills."""

import math
from functools import lru_cache

from flask import Blueprint, jsonify, request

from app.common import api_error_response, safe_float, safe_int
from differentialThread import DifferentialThread
from differential_diagram import render as render_differential_diagram
from findThread import ThreadPool
from tappingDrills import MetricThread
from thread_order import sorted_threads


# Thread pitch constants for performance
STOUPANI_MM = [0.4, 0.45, 0.5, 0.6, 0.7, 0.75, 0.8, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0]
STOUPANI_TPI = [4, 4.5, 5, 5.5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 20, 24, 28, 32, 36, 40, 44, 48, 56, 64, 72, 80]

bp = Blueprint('threads', __name__)


def _thread_pool():
    """Singleton ThreadPool - parses FINDTHRD.DAT once per process."""
    return _thread_pool_cached()


@lru_cache(maxsize=1)
def _thread_pool_cached():
    return ThreadPool()


@lru_cache(maxsize=1)
def get_tapping_drill_page_data():
    pool = _thread_pool()
    threads = []
    for thread_id, thread in enumerate(pool.threadBin):
        diameter = thread.diaMM
        pitch = thread.pitchMM
        if (not isinstance(diameter, (int, float)) or not isinstance(pitch, (int, float))
                or not math.isfinite(diameter) or not math.isfinite(pitch)
                or diameter <= 0 or pitch <= 0):
            continue
        if thread.is_metric() and 'HOLTZ' in thread.name:
            continue
        threads.append({
            'id': thread_id,
            'name': thread.name,
            'diameter_mm': diameter,
            'pitch_mm': pitch,
            'core_mm': thread.coreMM,
            'is_metric': thread.is_metric(),
        })

    metric_threads = sorted(
        (thread for thread in threads if thread['is_metric']),
        key=lambda thread: (thread['diameter_mm'], thread['pitch_mm'], thread['name']),
    )
    strength_values = MetricThread.sily
    metric_drill_table = []
    for thread in metric_threads:
        metric_drill_table.append({
            **thread,
            'drills': [
                f"{MetricThread.countTapDrillSingle(thread['diameter_mm'], thread['pitch_mm'], strength):.2f}"
                for strength in strength_values
            ],
        })
    return {
        'metric_threads': metric_threads,
        'inch_threads': sorted_threads(
            (thread for thread in threads if not thread['is_metric'])),
        'strength_values': strength_values,
        'metric_drill_table': metric_drill_table,
    }


def _threads_with_pitch(pitch, jednotky):
    """Return the catalogue threads (FINDTHRD.DAT) that have exactly this pitch.

    Ordered metric-first (see thread_order). Used to tell the user *which*
    threads make a directly available pitch, instead of just stating that it
    exists.
    """
    units = 'mm' if jednotky == 'mm' else 'tpi'
    found = _thread_pool().search_threads(pitch, units, 'pitch')
    threads = []
    for t in found:
        threads.append({
            'name': t.name,
            'diameter_mm': t.diaMM if isinstance(t.diaMM, (int, float)) else None,
            'diameter_in': t.diaInch if isinstance(t.diaInch, (int, float)) else None,
            'pitch_mm': t.pitchMM if isinstance(t.pitchMM, (int, float)) else None,
            'pitch_tpi': t.pitchTPI if isinstance(t.pitchTPI, (int, float)) else None,
        })
    return sorted_threads(threads)


@bp.route('/api/differential', methods=['POST'])
def calculate_differential():
    data = request.get_json(silent=True) or {}
    try:
        pozadovane_stoupani = safe_float(data.get('pozadovane_stoupani'), 'pozadovane_stoupani')
        jednotky = data.get('jednotky', 'mm')

        # Kontrola, zda je požadované stoupání přímo dostupné
        dostupne_hodnoty = STOUPANI_MM if jednotky == 'mm' else STOUPANI_TPI
        if pozadovane_stoupani in dostupne_hodnoty:
            return jsonify({
                'success': False,
                'pozadovane_stoupani': pozadovane_stoupani,
                'jednotky': jednotky,
                'error': f'Stoupání {pozadovane_stoupani} {jednotky} je přímo dostupné - nepotřebujete diferenciální závit!',
                'threads': _threads_with_pitch(pozadovane_stoupani, jednotky),
            })

        dt = DifferentialThread()

        kombinace = dt.vyzkousej_kombinace(pozadovane_stoupani, STOUPANI_TPI, STOUPANI_MM, jednotky)

        if kombinace:
            odchylka = abs(pozadovane_stoupani - kombinace[2])
            result = {
                'success': True,
                'pozadovane_stoupani': pozadovane_stoupani,
                'jednotky': jednotky,
                'hruby_zavit': kombinace[0],
                'jemny_zavit': kombinace[1],
                'efektivni_stoupani': kombinace[2],
                'odchylka': odchylka,
                'hruby_zavity': _threads_with_pitch(kombinace[0], jednotky),
                'jemny_zavity': _threads_with_pitch(kombinace[1], jednotky),
                'diagram': render_differential_diagram(
                    kombinace[0], kombinace[1], kombinace[2],
                    lang=data.get('lang', 'cz'),
                    tpi=jednotky in ('in', 'tpi'),
                    deviation=odchylka, precise=odchylka < 1e-9),
            }
        else:
            result = {
                'success': False,
                'error': 'Nelze najít vhodnou kombinaci'
            }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/find-thread', methods=['POST'])
def find_thread_api():
    data = request.get_json(silent=True) or {}
    try:
        value = safe_float(data.get('value'), 'value')
        units = data.get('units', 'mm')
        criterion = data.get('criterion', 'diameter')

        thread_pool = _thread_pool()
        results = thread_pool.search_threads(value, units, criterion)

        threads_data = []
        for thread in results:
            threads_data.append({
                'name': thread.name,
                'diameter_mm': thread.diaMM if thread.diaMM != 'N/A' else None,
                'diameter_in': thread.diaInch if thread.diaInch != 'N/A' else None,
                'pitch_mm': thread.pitchMM if thread.pitchMM != 'N/A' else None,
                'pitch_tpi': thread.pitchTPI if thread.pitchTPI != 'N/A' else None
            })
        threads_data = sorted_threads(threads_data)

        result = {
            'success': True,
            'value': value,
            'units': units,
            'criterion': criterion,
            'threads': threads_data,
            'count': len(threads_data)
        }
    except Exception as e:
        return api_error_response(e)
    return jsonify(result)


@bp.route('/api/tapping-drills', methods=['POST'])
def calculate_tapping_drill():
    data = request.get_json(silent=True) or {}
    try:
        thread_strength = safe_float(data.get('thread_strength', 75), 'thread_strength')
        if not 20 < thread_strength <= 100:
            raise ValueError('Thread strength must be greater than 20% and at most 100%')

        if 'thread_id' in data:
            thread_id = safe_int(data.get('thread_id'), 'thread_id')
            pool = _thread_pool()
            if thread_id < 0 or thread_id >= len(pool.threadBin):
                raise ValueError('Unknown thread')
            thread = pool.threadBin[thread_id]
            if (not isinstance(thread.diaMM, (int, float))
                    or not isinstance(thread.pitchMM, (int, float))
                    or not math.isfinite(thread.diaMM) or not math.isfinite(thread.pitchMM)
                    or thread.diaMM <= 0 or thread.pitchMM <= 0):
                raise ValueError('Selected thread does not have usable diameter and pitch data')
            if thread.is_metric() and 'HOLTZ' in thread.name:
                raise ValueError('Unknown thread')
            thread_name = thread.name
            thread_diameter = thread.diaMM
            thread_pitch = thread.pitchMM
            unit = 'mm' if thread.is_metric() else 'in'
        else:
            thread_diameter = safe_float(data.get('thread_diameter'), 'thread_diameter')
            thread_pitch = safe_float(data.get('thread_pitch'), 'thread_pitch')
            if thread_diameter <= 0 or thread_pitch <= 0:
                raise ValueError('Thread diameter and pitch must be greater than 0')
            thread_name = None
            unit = 'mm'

        drill_diameter = MetricThread.countTapDrillSingle(
            thread_diameter, thread_pitch, thread_strength
        )
        result = {
            'success': True,
            'thread_name': thread_name,
            'thread_diameter': thread_diameter,
            'thread_pitch': thread_pitch,
            'thread_strength': thread_strength,
            'unit': unit,
            'drill_diameter': round(drill_diameter, 3),
            'drill_diameter_mm': round(drill_diameter, 3),
            'drill_diameter_in': round(drill_diameter / 25.4, 4),
        }
        return jsonify(result)
    except (ValueError, TypeError) as error:
        return jsonify({'success': False, 'error': str(error)}), 400
