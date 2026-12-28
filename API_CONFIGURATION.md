# Strojarina API Reference & Integration Guide

All calculations are available as JSON endpoints under `/api/...`. The API is
unauthenticated and intended for LAN/private use.

## Running the server

```bash
# Production (gunicorn, 2 workers / 4 threads, non-root)
docker compose up -d --build
# → http://localhost:5000

# Development server
docker compose -f docker-compose.dev.yml up strojarina-dev
# or locally: FLASK_DEBUG=1 .venv/bin/python src/flask_app.py
```

## Request format

All endpoints expect `POST` with JSON body and `Content-Type: application/json`
unless noted otherwise. Missing or non-JSON bodies are treated as empty objects,
so required fields produce a 400 rather than a crash.

## Endpoints

### Triangles
- **POST** `/api/triangles/right` - right triangle analysis (`a`, `b`, optional `precision`,
  optional `lang` = `cz` | `en`, default `cz`). Response includes `diagram`: the triangle
  as an inline SVG using the sides A, B, C and the angles α, β, γ notation, with the
  values of this very calculation and the entered values highlighted.
- **POST** `/api/triangles/common` - general triangle analysis (`a`, `b`, `c`, optional
  `precision`, optional `lang`). Same `diagram` field.

### Division head / rotary table
- **POST** `/api/deleni` - holes needed for a desired division
- **POST** `/api/pocty` - achievable divisions for a given hole count
- **POST** `/api/division-plate` - division plate small-disk calculations
  (`divisions`, `diameter`, optional `lang` = `cz` | `en`, default `cz`). Response
  includes `diagram`: the rosette as an inline SVG for exactly these N and R, with
  r, 2r and R + r of this calculation printed in the formula band.
- **GET** `/api/options` - available presets (also used as the healthcheck endpoint)

### Threads
- **POST** `/api/differential` response includes `diagram` (optional `lang` in the
  request): the differential-thread schematic as an inline SVG with the calculated
  p₁, p₂ and effective pitch, in mm or converted inches for TPI.
- **POST** `/api/find-thread` - search the thread database (`value`, `units`, `criterion`)
- **POST** `/api/tapping-drills` - tapping drill size (`thread_strength`, `thread_diameter`, `thread_pitch`, or `thread_id`)
- **POST** `/api/differential` - differential threading combinations. If the requested pitch is
  directly available, returns `success: false` together with `threads`: the catalogue threads
  from `FINDTHRD.DAT` that have that pitch (each `name`, `diameter_mm`, `diameter_in`,
  `pitch_mm`, `pitch_tpi`, sorted by major diameter), so the page can list them.

### Machining calculations
- **POST** `/api/knurling` - knurl count and ideal diameter
- **POST** `/api/shaft-surfaces` - flat/square surfaces on shafts
- **POST** `/api/shaft-polygon` - regular polygon on a shaft (`polygon` = `triangle` |
  `square` | `hexagon` | `octagon` | `dodecagon`, or `sides`; `mode` = `max` |
  `edge` | `stock` | `ecc`; `diameter` for `max`/`edge`/`ecc`; `edge_length` for
  `edge`/`stock`/`ecc`; `eccentricity` for `ecc`).
  `stock` returns the smallest stock diameter that yields the edge with sharp
  corners, D = a / sin(π/n). `ecc` computes the eccentric cut on a three-jaw
  dividing head: polygon axis offset by `eccentricity`, per-face depths
  h_k = R − r − e·cos(2πk/n), `eccentricity_max` = R − Rc and the chuck shim
  1.5·e. Returns `edge_length`, `depth`
  (per face), `across_flats` (null for an odd number of sides), `max_edge` and an
  inline SVG `diagram` (optional `lang`: `cz` | `en`).
- **POST** `/api/material-bending` - sheet metal bending
- **POST** `/api/pulleys` - pulley ratios, speeds and open-belt length
- **POST** `/api/sine-bar` - sine bar gauge block heights
- **POST** `/api/tapers/calculate` - taper angle, tailstock offset, inspection dimensions
- **POST** `/api/tapers/ratio-to-angle` - taper ratio → half angle
- **POST** `/api/tapers/angle-to-ratio` - half angle → taper ratio
- **GET** `/api/cutting-conditions/recommendations` - material/tool recommendations
- **POST** `/api/cutting-conditions/calculate` - cutting speed / spindle speed / feed
- **POST** `/api/reamers/calculate` - reamer allowance for a metric H-hole (`diameter`,
  `grade` = H6|H7|H8|H9, default H7): ISO 286 tolerance, `pre_drill`, allowance range,
  total stock removed
- **POST** `/api/hardness/convert` - hardness scale conversion (HB ↔ HRC ↔ HV ...)
- **POST** `/api/redeni/dilution` - dilution of a solution (DaPTools)
- **POST** `/api/redeni/mixing` - mixing to reach a target concentration (DaPTools)

## Responses and error handling

Successful responses return HTTP 200 with tool-specific JSON (most include a
`"success": true` flag). Input problems are uniform across all `/api` endpoints:

| HTTP | Meaning | Body |
|---|---|---|
| 200 | success | tool-specific JSON |
| 400 | invalid/missing input, unparsable body, division by zero | `{"success": false, "error": "<reason>"}` |
| 500 | unexpected server error | `{"success": false, "error": "Internal calculation error. Check server logs for details."}` |

Internal exception details never reach the client; unexpected errors are logged
server-side (full traceback) and masked with the generic 500 message above.
Examples that produce 400:

```bash
curl -s -X POST http://localhost:5000/api/deleni \
  -H 'Content-Type: application/json' -d '{"deleni": "abc"}'
# → {"success": false, "error": "Invalid integer value for deleni: abc"}

curl -s -X POST http://localhost:5000/api/knurling \
  -H 'Content-Type: application/json' -d '{"pitch": 0, "diameter": 10}'
# → 400, division by zero caught
```

A few legacy endpoints signal calculation-level failures (e.g. "no combination
found") with HTTP 200 and `"success": false` in the payload — check the
`success` flag, not only the status code.

### Performance notes

- The thread database (`FINDTHRD.DAT`) is parsed once per process and shared
  by `/api/find-thread`, `/api/tapping-drills` and the tapping-drill page.
- Static reference tables (taper angles, drill tables) are computed once per
  process.

## Client examples

### Python
```python
import requests

response = requests.post(
    "http://localhost:5000/api/triangles/right",
    headers={"Content-Type": "application/json"},
    json={"a": 3, "b": 4, "precision": "1sec"},
)
result = response.json()
```

A larger runnable example is `src/apiExample.py` (requires `pip install requests`).

### JavaScript
```javascript
const response = await fetch('http://localhost:5000/api/triangles/right', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({a: 3, b: 4, precision: '1sec'}),
});
const result = await response.json();
```

### cURL
```bash
curl -X POST http://localhost:5000/api/tapers/calculate \
  -H 'Content-Type: application/json' \
  -d '{"large_diameter":30,"small_diameter":20,"taper_length":100,"work_length":200}'

curl -X POST http://localhost:5000/api/redeni/dilution \
  -H 'Content-Type: application/json' \
  -d '{"v_start":1,"c_poc":74,"c_cil":40}'
```

### Java (java.net.http.HttpClient)
```java
ObjectMapper mapper = new ObjectMapper();               // Jackson
HttpClient client = HttpClient.newHttpClient();

ObjectNode data = mapper.createObjectNode();
data.put("a", 3);
data.put("b", 4);
data.put("precision", "1sec");

HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("http://localhost:5000/api/triangles/right"))
    .header("Content-Type", "application/json")
    .POST(HttpRequest.BodyPublishers.ofString(mapper.writeValueAsString(data)))
    .build();

HttpResponse<String> response = client.send(request,
    HttpResponse.BodyHandlers.ofString());

JsonNode result = mapper.readTree(response.body());
if (result.get("success").asBoolean()) {
    System.out.println("Hypotenuse: " + result.get("triangle").get("c").asDouble());
}
```

Handle HTTP 400/500 explicitly (`response.statusCode()`); retry is safe — all
endpoints are stateless.

## Security considerations

- **No authentication, no rate limiting.** The API assumes a trusted LAN.
  Do not expose it directly to the internet; use a reverse proxy with TLS and
  access control if you need remote access.
- CORS headers are enabled for web applications.
- The container runs as an unprivileged user (`app`, uid 1000) with
  `no-new-privileges` set.
