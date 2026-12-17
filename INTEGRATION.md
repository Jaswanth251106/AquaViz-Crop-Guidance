# Integrating crop guidance

Suggests crops from two inputs: groundwater depth and month. It is rule-based,
makes no network requests and stores nothing.

**The results are general guidance and are still waiting for review by an
agriculture expert** (see `crop_guidance/EXPERT_REVIEW.md`). Do not present them
to farmers as confirmed advice.

## Install

Python 3.10 or newer.

```sh
pip install "git+https://github.com/Jaswanth251106/AquaViz-Crop-Guidance.git@v1.0.2"
```

Install by this Git URL only: the name `crop_guidance` is not registered on PyPI.
For repeatable deployments add `-c constraints.txt` (exact versions, from this
repository).

## Use it

### A. Call the function

```python
from crop_guidance import InputError, recommend_crops

try:
    result = recommend_crops(18, 12)
except InputError as error:
    print(error.errors)  # list of strings, one per problem
```

### B. Mount the routes in your FastAPI app

```python
from crop_guidance.api import install_error_handlers, router

app.include_router(router)  # or include_router(router, prefix="/api")
install_error_handlers(app)
```

This adds `POST /crop-advice`, `GET /crop-advice` and `GET /crop-advice/rules`.
`install_error_handlers` changes the error format of these routes only. If your
app has its own `RequestValidationError` handler, register it **before** calling
`install_error_handlers`; registering it afterwards replaces ours.
CORS and authentication are your app's job.

## Production settings

The package does not authenticate or rate limit. The standalone `app.py` allows
CORS from every origin and is meant for local use. In production:

- List only your dashboard's origins, for example
  `allow_origins=["https://dashboard.example.org"]`.
- Put the service behind a reverse proxy with a request size limit (for example
  nginx `client_max_body_size 16k;`) and a per-IP rate limit (for example
  `limit_req` at 60 requests a minute).
- Require authentication if the service is not meant to be public.

The crop routes themselves refuse bodies over 4096 bytes and values over 64
characters.

## Inputs

| Field | Accepts |
|-------|---------|
| `gwl` | Depth of water in metres below ground: a number (including `Decimal`) or a plain decimal string such as `"18.5"`. Exponents (`"1e2"`), `_` and non-English digits are refused. A negative value is read as depth (`-18` is 18 m) and reported in `notes`. More than 200 m is refused. |
| `month` | 1-12 (number or string), a month name or abbreviation, or a `YYYY-MM-DD` date. |

### What the backend must do

This module cannot check where a number came from. The backend is responsible:

- Send `gwl` **only** from depth-below-ground readings (India-WRIS / NWDP
  datatype codes **GGZ** or **HGZ**).
- **Never** send elevation readings (datatype codes **MS4** or **MSL**). Only
  values over 200 are caught, so a smaller elevation would be read as a depth.
- **Never** send 0 or a placeholder (`-999`, `NA`) for a missing reading. Skip
  the call, or send no value and show the error. A depth of exactly 0 means water
  at ground level; the response then carries a note asking to verify the reading.
- Show the **date of the reading** next to the results. The module does not
  receive the date, and an old reading may no longer be true.

## Request and response

`POST /crop-advice` with `{"gwl": 18, "month": 12}`, or
`GET /crop-advice?gwl=18&month=12`.

HTTP 200. Both crop lists are cut to one entry here:

```json
{
  "status": "OK",
  "input": {
    "gwl_m_below_ground": 18.0,
    "month": 12
  },
  "season": {
    "name": "Rabi",
    "months": "November to February",
    "note": "Cool, dry winter season; crops rely on stored moisture and irrigation."
  },
  "water_availability": {
    "band": "Limited",
    "meaning": "Water is fairly deep; avoid wasteful irrigation.",
    "season_effect": "It is Rabi, so crops are suggested for your water level as it is: Limited.",
    "effective_band": "Limited",
    "allowed_water_needs": [
      "Low",
      "Medium"
    ]
  },
  "recommended_crops": [
    {
      "crop": "Chickpea",
      "water_need": "Low",
      "water_need_detail": "Low water need, not yet confirmed by an expert",
      "reason": "Chickpea has a low water need and is suggested for this water level and season. Grows largely on stored soil moisture. Groundwater is 18 m below ground (Limited band)."
    }
  ],
  "not_recommended_crops": [
    {
      "crop": "Potato",
      "water_need": "High",
      "water_need_detail": "500-700 mm over the growing period (FAO)",
      "reason": "Potato has a high water need and is not advised for this water level and season. Needs frequent irrigation. Groundwater is 18 m below ground (Limited band)."
    }
  ],
  "advisories": [],
  "notes": [],
  "rules_version": "crop-guidance-rules-1.0.0",
  "disclaimer": "General guidance from groundwater depth and season only. Check local soil, rainfall, market prices and advice from the agriculture department or Krishi Vigyan Kendra before sowing."
}
```

## Errors

HTTP 422. Every problem found in the inputs is listed. Show or log the strings;
do not match on their wording.

`POST /crop-advice` with `{"gwl": 900, "month": 13}`:

```json
{
  "status": "INVALID_INPUT",
  "errors": [
    "month must be 1-12, a month name or a YYYY-MM-DD date, got 13.",
    "gwl of 900 m is deeper than 200 m; it is probably an elevation above sea level. Give the depth of water below ground."
  ]
}
```

A body that is not a JSON object, cannot be read as JSON, or is larger than 4096
bytes returns the same shape and status. Long rejected values are shortened in
the message.

## Notes and special cases

- Show the `notes` list: it flags negative and zero depths.
- Summer paddy is never recommended in Zaid. This is intentional: it appears in
  `not_recommended_crops` as a "not advised" warning.

## Required when displaying results

**Always show the `disclaimer` field with the results.**
