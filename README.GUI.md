# Web GUI Architecture

This document describes how the HTML/JavaScript front end, Flask and the
calculation modules cooperate. The application is a single Flask process that
serves both the pages and the JSON API — there is no separate frontend server
and no separate calculation service.

## 1. Three layers and their responsibilities

| Layer | Where | Responsibility |
| --- | --- | --- |
| GUI | `src/templates/*.html`, `src/static/` | Render forms, tables and results; language variants; user interaction; call the API via `fetch`. Some simple or older tools compute part of the results directly in JavaScript. |
| Glue layer | `src/app/` package (`flask_app.py` is the compatibility entrypoint) | Flask blueprints per feature domain. Page routes are registered from the `PAGES` table in `src/app/pages.py`; API routes live in `src/app/api/<domain>.py`. Reads form/JSON payloads, converts and validates inputs (`safe_float`/`safe_int` in `app/common.py`), calls calculations, returns HTML or JSON. |
| Calculation backend | modules in `src/*.py`, `DaPTools` library | Calculation logic and domain data. Modules know nothing about web forms or HTTP: they accept plain values and return results. |

Flask is the intermediary between GUI and calculations: templates never call
Python modules directly and calculation modules never render HTML.

## 2. Request flow

1. The browser opens a page, e.g. `/tapers`.
2. Flask picks the view function by URL and calls `render_template(...)`;
   Jinja fills in texts and reference data.
3. The user enters values. JavaScript may do a basic check and sends them as
   JSON via HTTP `POST` to `/api/...`.
4. The API route reads the request with
   `request.get_json(silent=True) or {}`, converts numeric values through
   `safe_float`/`safe_int` (invalid values raise `ValueError`) and calls the
   backend function or class.
5. The route wraps the result via `jsonify(...)`. JavaScript renders it into
   the current page without a reload.

Tools differ: for some, Flask injects values and tables already at page
render; others handle interaction purely in JavaScript; a few older tools keep
part of the logic in the browser. Always check the specific template and route.

Error handling is unified: `ValueError`/`TypeError`/`ZeroDivisionError` from
parsing or calculation map to HTTP 400 with
`{"success": false, "error": "..."}` (helper `api_error_response` in
`src/app/common.py`). Any other exception is logged server-side with a traceback and
masked by a generic HTTP 500 message.

Performance-relevant data is cached per process (`functools.lru_cache`): the
parsed thread database (`FINDTHRD.DAT`, shared by the find-thread and
tapping-drill features), the tapping drill tables and the Morse/ISO taper
angles. When adding a new tool, follow the same pattern for expensive static
inputs instead of recomputing them on every request.

## 3. Example: taper calculation

- `src/templates/tapers.html` contains the form and JavaScript. It posts inputs
  to `/api/tapers/calculate`.
- `calculate_taper_api()` in `src/app/api/metrology.py` takes the JSON, converts the
  dimensions and calls the calculation function.
- `calculate_taper()` in `src/tapers.py` performs the computation without
  knowing about Flask or HTML.
- Flask returns the result as JSON; JavaScript fills the angles, tailstock
  offset and inspection dimensions into the page.

Ratio↔angle conversion uses the analogous paths
`/api/tapers/ratio-to-angle` and `/api/tapers/angle-to-ratio`. The Morse and ISO
tables are passed by the backend at template render time, so displaying them
needs no extra JavaScript request.

## 4. Example: calling DaPTools

Flask can also call functions from the external library:

```python
from daptools.redeni import dilution, mixing
```

Template `src/templates/redeni.html` posts to `/api/redeni/dilution` or
`/api/redeni/mixing`. The route converts inputs, calls the corresponding
`daptools.redeni` function and builds the response. The module itself contains
only calculations and domain validation.

DaPTools is installed into this project from a wheel in `wheels/`. The
Dockerfile installs the wheel during the image build, pinned via
`ARG DAPTOOLS_VERSION` — no version globs. `make update-daptools` builds the
wheel in the sibling project `../DaPTools`, copies it into `wheels/` (removing
older ones) and rebuilds the image; if the version changed, bump
`ARG DAPTOOLS_VERSION` in the Dockerfile accordingly.

## 5. Routes and code layout

- **Pages:** registered from the `PAGES` table in `src/app/pages.py`, which
  maps each calculator to its Czech/English URL pair, templates and context
  factory — one handler serves both language variants. Czech and English pages
  usually have distinct URLs and either two templates or one template receiving
  localized labels, e.g. `/tapers` vs. `/en/tapers`, `/cutting-conditions` vs.
  `/en/cutting-conditions`.
- **Calculation API:** routes `/api/...` in `src/app/api/` grouped by domain
  (`division.py`, `threads.py`, `machining.py`, `metrology.py`, `mechanics.py`,
  `mixtures.py`). Tools with heavier logic have their own calculation modules
  (`tapers.py`, `cutting_conditions.py`, `hardness_conversion.py`); some older
  calculations still live directly in the API blueprint.
- **Static assets and data:** `/static/data/<file>` serves files from `data/`
  (geometry images etc.); JavaScript lives in `src/static/`.
- **Templates:** Jinja templates in `src/templates/`. Files ending in
  `_en.html` are English variants where separate templates are used.

Legacy caveat: a few historical routes may still return HTTP 200 with
`"success": false` in the payload for calculation-level failures. When adding
a feature, follow the convention of the closest relative endpoint and test it
explicitly.

## 6. Adding a new tool

1. Put the calculation into a standalone module `src/<tool>.py` whenever it can
   be separated from HTTP and rendering. Functions accept plain values, return
   data, and raise `ValueError` on invalid input.
2. Add the page row to the `PAGES` table in `src/app/pages.py` (Czech/English
   URL pair, templates, optional context factory) and an API route in the
   matching `src/app/api/<domain>.py` blueprint that reads the request,
   converts inputs (`safe_float`/`safe_int`), calls the calculation and
   converts the result to JSON inside a `try` block ending with
   `except Exception as e: return api_error_response(e)`. For a brand-new
   domain create a new blueprint and register it in `src/app/__init__.py`.
3. Add a template in `src/templates/`. Use the API route for computing in the
   browser; independent formatting may stay in JavaScript, but do not split
   calculation logic into two implementations.
4. Add the tool to both the Czech and the English home page, with localized
   labels.
5. Test the calculation module separately and verify the page, API responses,
   invalid inputs and language variants through `app.test_client()`.

Ground rule: browser-side validation improves usability but does not replace
server-side validation. The API must validate incoming data even if the form
already checks it.

## 7. Example: changing a label in the taper calculator

To change the user-facing label "Délka kužele l (mm)", edit the localization
dictionary in `src/tapers.py`:

```python
TAPER_LABELS = {
    "cs": {
        "taper_length": "Délka kužele l (mm)",
        # other Czech labels
    },
    "en": {
        "taper_length": "Taper length l (mm)",
        # other English labels
    },
}
```

Template `src/templates/tapers.html` renders it via `{{ labels.taper_length }}`
at the input field. Usually it suffices to adjust the text in the correct
language in `TAPER_LABELS`; neither the template nor the calculation code needs
to change. The cutting-conditions page labels live analogously in
`CUTTING_LABELS` in `src/cutting_conditions.py`.

If the label is composed directly in HTML or JavaScript, edit the respective
place in `tapers.html`. If the meaning or the calculation itself changes, adapt
the backend in `tapers.py` and the Flask route accordingly. Verify both language
variants and run `tests/testTapers.py` afterwards.

## 8. Running and testing

- Production web GUI in Docker: `docker compose up -d --build`; the app runs
  under Gunicorn on port 5000. `make web` no longer exists — use Compose.
- Development server: `docker compose -f docker-compose.dev.yml up strojarina-dev`
  (repository bind-mounted, `FLASK_DEBUG=1`), or locally
  `FLASK_DEBUG=1 python src/flask_app.py`.
- Debug mode is controlled exclusively by the `FLASK_DEBUG` environment
  variable — never hard-code it.
- Tests live in `tests/` (106 tests). Prefer the Flask test client over a
  running server when testing routes.
- In a container:
  `docker compose -f docker-compose.dev.yml run --rm strojarina-tests`
  installs pytest on the fly and runs the suite. The production image contains
  neither pytest nor Poetry — dev tooling belongs to the dev compose file only.

API calls from a terminal:

```bash
curl -X POST http://localhost:5000/api/tapers/calculate \
  -H 'Content-Type: application/json' \
  -d '{"large_diameter":30,"small_diameter":20,"taper_length":100,"work_length":200}'

curl -X POST http://localhost:5000/api/redeni/dilution \
  -H 'Content-Type: application/json' \
  -d '{"v_start":1,"c_poc":74,"c_cil":40}'
```
