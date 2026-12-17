# Integrating crop guidance

Suggests crops from two inputs: groundwater depth and month. It is rule-based,
makes no network requests and stores nothing.

**The results are general guidance and are still waiting for review by an
agriculture expert** (see `crop_guidance/EXPERT_REVIEW.md`). Do not present them
to farmers as confirmed advice.

## Install

Python 3.10 or newer.

```sh
pip install "git+https://github.com/Jaswanth251106/AquaViz-Crop-Guidance.git@v1.0.0"
```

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

## Inputs

| Field | Accepts |
|-------|---------|
| `gwl` | Metres below ground: a number or numeric string, as received from NWDP. A negative value is read as depth (`-18` is 18 m) and reported in `notes`. More than 200 m is refused. |
| `month` | 1-12 (number or string), a month name or abbreviation, or a `YYYY-MM-DD` date. |

Check before sending NWDP values:

- `gwl` must be depth below ground, not elevation above sea level. Only values
  over 200 are caught, so a smaller elevation would be read as a depth.
- Do not send 0 or a placeholder for a missing reading: 0 means water at the
  surface. Skip the call, or send no value and show the error.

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
    "season_effect": "Rabi leaves the water level at Limited.",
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
      "water_need_detail": "low-water crop (agronomic guidance)",
      "reason": "Chickpea has a low water need, which this water level and season can support. Grows largely on stored soil moisture. Groundwater is 18 m below ground (Limited band)."
    }
  ],
  "not_recommended_crops": [
    {
      "crop": "Potato",
      "water_need": "High",
      "water_need_detail": "500-700 mm over the growing period (FAO)",
      "reason": "Potato has a high water need, which is more than this water level and season can support. Needs frequent irrigation. Groundwater is 18 m below ground (Limited band)."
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

A body that is not a JSON object returns the same shape.

## Required when displaying results

**Always show the `disclaimer` field with the results.**
