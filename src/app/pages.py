"""Page routes (HTML views) for strojarina.

Every calculator page exists in a Czech and an English variant. The two
variants share one handler: the language-specific differences are the URL
slug and the template suffix (_en.html). Data-heavy handlers pass extra
template context through `context` callables.

Routes are registered from the PAGES table via add_url_rule, which keeps
the ~35 former duplicate handler functions down to a single factory.
"""

import math

from flask import Blueprint, render_template

from app.api.threads import get_tapping_drill_page_data
from cutting_conditions import (
    DEFAULT_MACHINE_SPEEDS,
    CUTTING_LABELS,
    MATERIALS,
    OPERATIONS,
    TOOLS,
)
from tapers import (
    ISO_TAPERS,
    MORSE_TAPERS,
    TAPER_LABELS,
    taper_static_data,
)
from hardness_conversion import METAL_REFERENCE_MATERIALS
from reamer_allowance import reamer_table
from triangle_diagram import render as render_triangle_diagram
from differential_diagram import render as render_differential_diagram
from division_plate_diagram import render as render_plate_diagram
from pulleys_diagram import render as render_pulleys_diagram
from sine_bar_diagram import render as render_sine_bar_diagram
from material_bending_diagram import render as render_material_bending_diagram
from tapping_drill_diagram import render as render_tapping_drill_diagram
from thread_params_diagram import render as render_thread_params_diagram
from shaft_polygon_explain import render_eccentric as render_eccentric_explain
from shaft_polygon_explain import render_shim as render_shim_explain
from DivisionPlatePlain import calculate_disks_radius
from dilution_tables import (
    DILUTION_VOLUMES_ML,
    DILUTION_WATER_TABLE,
    MIXING_COMPONENTS_TABLE,
    MIXING_VOLUMES_L,
)


bp = Blueprint('pages', __name__)


def _reamers_context(language):
    return {'rows': reamer_table()}


def _taper_context(language):
    morse_angles, iso_angle = taper_static_data()
    return {
        'lang': language,
        'labels': TAPER_LABELS[language],
        'morse_tapers': MORSE_TAPERS,
        'taper_angles': morse_angles,
        'iso_tapers': ISO_TAPERS,
        'iso_angle': iso_angle,
    }


def _cutting_context(language):
    return {
        'lang': language,
        'labels': CUTTING_LABELS[language],
        'materials': MATERIALS,
        'tools': TOOLS,
        'operations': OPERATIONS,
        'defaults': DEFAULT_MACHINE_SPEEDS,
    }


def _differential_context(language):
    """Example diagram before the first calculation (2.00 mm / 1.75 mm -> 0.25 mm)."""
    lang = 'cz' if language == 'cs' else 'en'
    return {'differential_diagram': render_differential_diagram(2.0, 1.75, 0.25, lang=lang)}


def _division_plate_context(language):
    """Example diagram before the first calculation (the default form values 14 / 112)."""
    lang = 'cz' if language == 'cs' else 'en'
    return {'plate_diagram': render_plate_diagram(14, 112, calculate_disks_radius(14, 112), lang=lang)}


def _triangle_context(language):
    """Symbol-only triangle sketches shown before the first calculation."""
    lang = 'cz' if language == 'cs' else 'en'
    return {
        'right_diagram': render_triangle_diagram(lang=lang, kind='right'),
        'common_diagram': render_triangle_diagram(lang=lang, kind='general'),
        'isosceles_diagram': render_triangle_diagram(lang=lang, kind='isosceles'),
    }


def _thread_finder_context(language):
    """Thread-values schematic above the finder form."""
    lang = 'cz' if language == 'cs' else 'en'
    return {'thread_params_diagram': render_thread_params_diagram(lang=lang)}


def _redeni_context():
    return {
        'dilution_volumes_ml': DILUTION_VOLUMES_ML,
        'dilution_water_table': DILUTION_WATER_TABLE,
        'mixing_volumes_l': MIXING_VOLUMES_L,
        'mixing_components_table': MIXING_COMPONENTS_TABLE,
    }


def _material_bending_context(language):
    """Default bend schematic (3 mm sheet, R 76 mm, 90 deg) above the form."""
    lang = 'en' if language == 'en' else 'cz'
    return {'bending_diagram': render_material_bending_diagram(76.0, 3.0, 90.0, lang=lang)}


def _sine_bar_contact_diameter(angle, big_cylinder):
    """Smaller roller diameter for the contact (touch) method."""
    sin_half = math.sin(math.radians(angle) / 2.0)
    return big_cylinder * (1.0 - sin_half) / (1.0 + sin_half)


def _sine_bar_context(language):
    """Default sine-bar schematic: 15 deg, big roller 20 mm, contact method
    (the rollers touch, so L = (d1 + d2)/2).  Values are computed exactly so
    the angle drawn from the geometry equals the 15 deg entered."""
    lang = 'en' if language == 'en' else 'cz'
    angle, d1 = 15.0, 20.0
    d2_contact = _sine_bar_contact_diameter(angle, d1)
    d2_link = 2 * 40.0 * math.sin(math.radians(angle) / 2.0) + d1
    return {
        'sine_bar_link_diagram': render_sine_bar_diagram(
            angle, d1, d2_link, 40.0, lang=lang, method='link'),
        'sine_bar_contact_diagram': render_sine_bar_diagram(
            angle, d1, d2_contact, (d1 + d2_contact) / 2.0,
            lang=lang, method='contact'),
    }


def _pulleys_context(language):
    """Belt-drive schematic shown above both calculation tabs."""
    lang = 'en' if language == 'en' else 'cz'
    return {
        'pulleys_drive_diagram': render_pulleys_diagram('drive'),
        'pulleys_find_diagram': render_pulleys_diagram('find'),
        'pulleys_compound_diagram': render_pulleys_diagram('compound', lang),
    }


def _shaft_surfaces_context(language):
    """Explanatory pictures for the eccentric-cut sub-tab."""
    lang = 'en' if language == 'en' else 'cz'
    return {
        'eccentric_explain_svg': render_eccentric_explain(lang),
        'shim_explain_svg': render_shim_explain(lang),
    }


def _tapping_drills_context(language):
    """Thread catalogue/table plus the illustrative schematic (M6 x 1, 75 %)."""
    lang = 'cz' if language == 'cs' else 'en'
    context = get_tapping_drill_page_data()
    context['tapping_drill_diagram'] = render_tapping_drill_diagram(lang=lang)
    return context


# (cs_path, en_path, cs_template, en_template, context factory)
# context factory receives the language code and returns template kwargs.
PAGES = [
    ('/', '/en', 'index.html', 'index_en.html', None),
    ('/deleni', '/en/dividing-head', 'deleni.html', 'deleni_en.html', None),
    ('/differential', '/en/differential-thread', 'differential.html', 'differential_en.html',
     _differential_context),
    ('/division-plate', '/en/division-plate', 'division_plate.html', 'division_plate_en.html',
     _division_plate_context),
    ('/find-thread', '/en/find-thread', 'find_thread.html', 'find_thread_en.html',
     _thread_finder_context),
    ('/knurling', '/en/knurling', 'knurling.html', 'knurling_en.html', None),
    ('/shaft-surfaces', '/en/shaft-surfaces', 'shaft_surfaces.html', 'shaft_surfaces_en.html',
     _shaft_surfaces_context),
    ('/material-bending', '/en/material-bending', 'material_bending.html', 'material_bending_en.html',
     _material_bending_context),
    ('/reamers', '/en/reamers', 'reamers.html', 'reamers_en.html', _reamers_context),
    ('/hardness', '/en/hardness', 'hardness.html', 'hardness_en.html',
     lambda lang: {'metal_materials': METAL_REFERENCE_MATERIALS}),
    ('/pulleys', '/en/pulleys', 'pulleys.html', 'pulleys_en.html', _pulleys_context),
    ('/sine-bar', '/en/sine-bar', 'sine_bar.html', 'sine_bar_en.html', _sine_bar_context),
    ('/tapping-drills', '/en/tapping-drills', 'tapping_drills.html', 'tapping_drills_en.html',
     _tapping_drills_context),
    ('/cutting-conditions', '/en/cutting-conditions', 'cutting_conditions.html',
     'cutting_conditions.html', _cutting_context),
    ('/tapers', '/en/tapers', 'tapers.html', 'tapers.html', _taper_context),
    ('/triangles', '/en/triangles', 'triangles.html', 'triangles_en.html', _triangle_context),
    ('/redeni', '/en/solution-dilution', 'redeni.html', 'redeni_en.html',
     lambda lang: _redeni_context()),
]


def _page_view(cs_template, en_template, context_factory):
    """Build a view function serving both language variants of a page."""
    def view(language):
        template = cs_template if language == 'cs' else en_template
        context = context_factory(language) if context_factory else {}
        return render_template(template, **context)
    view.__name__ = f"page_{cs_template.replace('.html', '')}"
    return view


for _cs_path, _en_path, _cs_template, _en_template, _context in PAGES:
    _endpoint = _cs_template.replace('.html', '').replace('/', '_')
    _view = _page_view(_cs_template, _en_template, _context)
    bp.add_url_rule(_cs_path, endpoint=f"{_endpoint}_cs",
                    view_func=lambda lang='cs', v=_view: v(lang))
    bp.add_url_rule(_en_path, endpoint=f"{_endpoint}_en",
                    view_func=lambda lang='en', v=_view: v(lang))
