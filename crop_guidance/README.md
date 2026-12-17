# Crop guidance rules

Rule data for the AquaViz farmer dashboard, in `crop_guidance/rules.py`
(version `crop-guidance-rules-1.0.0`). No machine learning, historical data or
network requests. The file holds data only; `crop_guidance/engine.py` applies it:
`recommend_crops(gwl, month)`. Test from the repository root with
`python -m unittest discover -s crop_guidance/tests -t crop_guidance`.
Expert review checklist: `EXPERT_REVIEW.md`.

## How the rules apply

1. **Season** from the month: Kharif (Jun-Oct), Rabi (Nov-Feb), Zaid (Mar-May).
   October, February and May also carry a hint that the next season's sowing begins.
2. **Depth band** from groundwater depth in metres below ground
   (lower bound included, upper bound excluded):

   | Band     | Depth (m) | Level |
   |----------|-----------|-------|
   | High     | under 5   | 4     |
   | Moderate | 5 to 10   | 3     |
   | Limited  | 10 to 20  | 2     |
   | Low      | 20 to 40  | 1     |
   | Very low | 40 and up | 0     |

   Depths above 200 m (`MAX_PLAUSIBLE_DEPTH_M`) are treated as implausible.
3. **Effective level** = band level + season adjustment (Kharif +1, Rabi 0,
   Zaid -1). The engine keeps the result within 0-4.
4. **Allowed water need**: level 4 allows High, Medium and Low crops; levels 3
   and 2 allow Medium and Low; levels 1 and 0 allow Low only.
5. `CROPS` for the season are filtered by allowed need. Show `DISCLAIMER` with
   every result.

## Sources and limits

Water ranges are from the FAO Irrigation Water Management Training Manual No. 3,
Table 5 (mm per growing period). `water_need` is the rule's own High/Medium/Low
rating, not an FAO figure.

No FAO range, so these need expert confirmation: Ragi, Tur, Chickpea, Mustard,
Lentil, Cucumber.

## HTTP API

Run from this folder:

```sh
pip install -r requirements.txt
python -m uvicorn app:app --port 8100
```

| Route | Purpose |
|-------|---------|
| `POST /crop-advice` | Body `{"gwl": 18, "month": "Dec"}` |
| `GET /crop-advice?gwl=18&month=12` | Same advice from a query string |
| `GET /crop-advice/rules` | All rule tables |
| `GET /health` | Status and rules version (standalone app only) |

Bad input returns HTTP 422: `{"status": "INVALID_INPUT", "errors": [...]}`.

To mount the router in another FastAPI app, with this folder on the Python path:

```python
from crop_guidance.api import router

app.include_router(router)  # add prefix="/api" to serve it under /api
```

The standalone app allows CORS from all origins; a host app keeps its own CORS
settings.
