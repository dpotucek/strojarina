# Strojarina - Machining Tools & Calculations

Comprehensive toolset for machining calculations with a modern bilingual (CZ/EN) web
interface: division head calculations, thread analysis, differential threading,
taper conversion, cutting conditions, and more.

## Features

### Web GUI Tools (Bilingual CZ/EN)
- **Dělicí hlava** - Division head and rotary table calculations
- **Diferenciální závit** - Differential threading calculations
- **Dělicí kotouček** - Division plate disk calculations
- **Hledání závitů** - Thread database search (metric & imperial)
- **Rýhování** - Knurling calculations for textured surfaces
- **Plochy na hřídeli** - Shaft surface calculations
- **Ohýbání materiálu** - Material bending calculations
- **Řemenice** - Pulley calculations and ratios
- **Sinusová lišta** - Sine bar angle calculations
- **Řezné podmínky** - Cutting speed, spindle speed and feed recommendations for turning, milling, drilling and reaming
- **Kužely** - Taper ratio/angle conversion, lathe setup, inspection dimensions and Morse/ISO taper references
- **Závitníkové vrtáky** - Tapping drill size calculations
- **Trojúhelníky** - Advanced triangle calculations with precision control, circles, medians, centroids

### REST API
All calculations are also exposed as JSON endpoints under `/api/...`
(see [API_CONFIGURATION.md](API_CONFIGURATION.md)). Every endpoint validates its
input server-side: malformed or missing values return HTTP 400 with
`{"success": false, "error": "..."}`; unexpected failures are logged server-side
and return a generic HTTP 500 message.

## Quick Start

### Production (Docker Compose)

```bash
docker compose up -d --build
# → open http://localhost:5000
```

The production image runs [Gunicorn](https://gunicorn.org/) (2 workers, 4 threads)
behind a non-root `app` user and includes a healthcheck on `/api/options`.
On a NAS or another host, update with:

```bash
docker compose pull && docker compose up -d
```

### Continuous Integration & Delivery

Every push to `main` and every PR runs GitHub Actions
([`.github/workflows/ci.yml`](.github/workflows/ci.yml)):

1. **Lint** — `ruff check src/ tests/` (rule set defined in `ruff.toml`)
2. **Tests** — `python -m pytest tests -v` on Python 3.12 (131 tests)
3. **Image** — on `main`, the container image is built and pushed to GHCR:
   `ghcr.io/dpotucek/strojarina:latest` (plus a `sha-<commit>` tag).
   PRs build the image and smoke-test it (boot + `/api/options`), but do not push.

To consume the published image instead of building locally, point
`docker-compose.yml` at `ghcr.io/dpotucek/strojarina:latest` and remove the
`build:` section. First-time pulls need a `docker login ghcr.io` with a
GitHub token that has `read:packages` scope if the package is private.
Local image builds use the overlay:
`docker compose -f docker-compose.yml -f docker-compose.build.yml build`.

### Automatic deployment to the NAS

The full loop is push-to-deploy:

1. `git push` triggers CI → tests pass → image pushed to GHCR.
2. On the NAS, [Watchtower](https://github.com/nickfedor/watchtower)
   (`docker-compose.watchtower.yml`) polls GHCR every 10 minutes and
   recreates the container when a new image appears. So a change reaches
   production within ~10 minutes of the push, with zero manual steps.

One-time NAS setup (package `ghcr.io/dpotucek/strojarina` must be **public**):

```bash
mkdir -p ~/strojarina && cd ~/strojarina
# copy docker-compose.yml and docker-compose.watchtower.yml there, then:
docker compose up -d
docker compose -f docker-compose.watchtower.yml up -d
```

Notes: only containers labelled `com.watchtower.enable=true` are managed.
The upstream `containrrr/watchtower` image is archived and incompatible with
Docker 29+, hence the maintained `nickfedor/watchtower` fork (drop-in
compatible — same env vars and labels). To trigger an update immediately,
instead of waiting for the poll: `docker exec watchtower /watchtower --run-once`.
Rollback: `docker compose down && docker compose up -d` after pinning a
`sha-<commit>` tag instead of `latest`.

### Development & Tests (Docker Compose)

```bash
# Interactive dev container with the repository bind-mounted
docker compose -f docker-compose.dev.yml up strojarina-dev

# Run the test suite in a container
docker compose -f docker-compose.dev.yml run --rm strojarina-tests
```

### Local (virtualenv)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt -r requirements-docker.txt
.venv/bin/python -m pytest tests -q          # 106 tests
FLASK_DEBUG=1 .venv/bin/python src/flask_app.py   # dev server on :5000
```

Debug mode is controlled solely by the `FLASK_DEBUG` environment variable;
it is never hard-coded.

## Dependencies

- **Python 3.9+** (production image: Python 3.12-slim)
- **Flask 2.3.3** and **Gunicorn 23.0.0** - pinned in [`requirements-docker.txt`](requirements-docker.txt),
  which is the master source for the container build
- **[DaPTools](https://pypi.org/project/daptools/)** (unpinned, always newest release) - personal Python utility
  library ([source](../DaPTools)), installed from PyPI and pinned alongside the other
  dependencies in [`requirements-docker.txt`](requirements-docker.txt)
- **requests** - optional, for the API client examples in `src/apiExample.py`

### DaPTools dependency tracking

DaPTools is published to [PyPI](https://pypi.org/project/daptools/) from its own
repository (tag push `vX.Y.Z` → GitHub Actions → Trusted Publishing). Strojarina
always runs the **newest released version** — the dependency is unpinned:

```txt
daptools  # always the newest PyPI release
```

How a new DaPTools release reaches the running app:

1. **On any strojarina push to main** — CI resolves the current newest version
   from PyPI and the image is built with it.
2. **Weekly (Monday 04:30 UTC)** — a scheduled CI rebuild picks up new DaPTools
   releases even when strojarina itself has no commits. Scheduled builds are
   additionally tagged `scheduled-<date>` in GHCR for traceability.

Safety net: the full test suite (106 tests) gates every image build. A broken
DaPTools release fails CI and never reaches the NAS; Watchtower only deploys
images that passed. If a release has to be held back urgently, temporarily
pin `daptools==X.Y.Z` in `requirements-docker.txt` and `requirements-dev.txt`.

## Project Structure

```
strojarina/
├── src/                      # Application source code
│   ├── app/                  # Flask blueprints: pages table + API per domain
│   ├── flask_app.py          # compatibility entrypoint (create_app)
│   ├── deleni.py             # Division head calculations
│   ├── differentialThread.py # Differential threading
│   ├── DivisionPlatePlain.py # Division plate calculations
│   ├── findThread.py         # Thread database search
│   ├── pulleys.py            # Pulley and belt length calculations
│   ├── tapers.py             # Taper conversions and references
│   ├── triangles.py          # Triangle calculations with advanced geometry
│   ├── apiExample.py         # API client examples
│   └── templates/, static/   # Web GUI assets
├── tests/                    # 106 unit tests (pytest or unittest)
├── data/                     # Thread database files (e.g. FINDTHRD.DAT)
├── docker-compose.yml        # Production deployment
├── docker-compose.dev.yml    # Dev + test containers
├── Dockerfile                # Production image (non-root, gunicorn)
├── requirements-docker.txt   # Pinned production dependencies
├── Makefile                  # dev-install / tests / lint shortcuts
└── pyproject.toml            # Optional Poetry config (local dev only)
```

## Runtime Behaviour Notes

- The thread database (`FINDTHRD.DAT`) is parsed once per process and shared by
  `/api/find-thread`, `/api/tapping-drills` and the tapping-drill page
  (module-level singleton via `functools.lru_cache`). Static table data
  (Morse/ISO taper angles, tapping drill tables) is likewise computed once.
- Web pages exist in Czech (`/tool`) and English (`/en/tool`) variants.
- The command-line entry points listed in `pyproject.toml` (`deleni`,
  `find-thread`, `pulleys`, ...) remain usable when running the modules
  directly from `src/`.

## Testing

**129 unit tests** across the calculation modules. They use only the Python
standard library plus the application modules, so they run anywhere:

```bash
.venv/bin/python -m pytest tests -q        # pytest (recommended)
python3 tests/testTriangles.py             # each file is also runnable via unittest
```

Test modules: `testDeleni.py` (4), `testDifferentialThread.py` (6),
`testDivisionPlatePlain.py` (1), `testFindThread.py` (7), `testKnurling.py` (2),
`testPlochyNaHrideli.py` (5), `testPulleys.py` (2), `testShaftSurfacesWeb.py` (5), `testSineBar.py` (2), `testTriangleDiagram.py` (8), `testTrianglesWeb.py` (6),
`testDifferentialThreadWeb.py` (5), `testDivisionPlateWeb.py` (4),
`testStrojarinaRuzna.py` (3), `testTappingDrills.py` (6), `testTriangles.py` (40)
and others added since.

In a container:

```bash
docker compose -f docker-compose.dev.yml run --rm strojarina-tests
```

## Documentation

- [API_CONFIGURATION.md](API_CONFIGURATION.md) - REST API reference and integration guide
- [README.GUI.md](README.GUI.md) - web GUI architecture and how to add a new tool

## Contributing Conventions

- Calculation logic lives in `src/<tool>.py` modules, independent of Flask/HTTP;
  they accept plain values and raise `ValueError` on invalid input.
- Flask routes convert/validate request payloads (via `safe_float`/`safe_int`)
  and map `ValueError`/`TypeError`/`ZeroDivisionError` to HTTP 400.
- Unexpected exceptions are logged server-side and masked with a generic HTTP 500
  response — internal details never reach the client.
- Tests must pass locally without Docker: `python -m pytest tests`.
