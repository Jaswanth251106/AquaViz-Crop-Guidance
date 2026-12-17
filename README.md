# AquaViz Crop Guidance

Suggests crops from two inputs: **groundwater depth** and **month**. It is a
small rule-based Python library with a FastAPI HTTP interface, built for the
AquaViz farmer dashboard. It uses no machine learning, makes no network requests
and stores nothing.

`version 1.0.2` · `Python 3.10+` · `MIT License`

> [!WARNING]
> **Not yet reviewed by an agriculture expert.** The results are general
> guidance. Do not present them to farmers as confirmed advice. The open
> questions are in [EXPERT_REVIEW.md](crop_guidance/EXPERT_REVIEW.md).

## Contents

- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [API reference](#api-reference)
- [Before you go live](#before-you-go-live)
- [Development](#development)
- [Documentation](#documentation)

## How it works

1. The month selects the **season**: Kharif (June to October), Rabi (November to
   February) or Zaid (March to May).
2. The depth of water below ground selects a **depth band**.
3. The season moves the level one step: better in Kharif, unchanged in Rabi,
   worse in Zaid (never above High or below Very low).
4. The resulting level decides which **water needs** can be suggested.

| Depth below ground (m) | Band     | Crops suggested at this level |
|------------------------|----------|-------------------------------|
| 0 to under 5           | High     | High, Medium and Low need     |
| 5 to under 10          | Moderate | Medium and Low need           |
| 10 to under 20         | Limited  | Medium and Low need           |
| 20 to under 40         | Low      | Low need only                 |
| 40 to 200              | Very low | Low need only                 |

Depths over 200 m are refused as probable data errors.

### Crops covered

| Season | High need               | Medium need                              | Low need                               |
|--------|-------------------------|------------------------------------------|----------------------------------------|
| Kharif | Rice, Sugarcane, Cotton | Maize, Soybean, Groundnut                | Jowar, Bajra, Ragi, Moong, Urad, Tur   |
| Rabi   | Potato, Onion           | Wheat, Sunflower                         | Chickpea, Mustard, Lentil, Barley, Pea |
| Zaid   | Summer paddy            | Watermelon, Muskmelon, Cucumber, Tomato  | Moong, Fodder sorghum                  |

Summer paddy is never recommended, by design: it is returned as a "not advised"
warning.

Water figures (mm per growing period) come from the FAO Irrigation Water
Management Training Manual No. 3, Table 5. Ragi, Tur, Chickpea, Mustard, Lentil
and Cucumber have no FAO figure and are labelled as not yet confirmed. The
High/Medium/Low ratings are this project's own, not FAO's.

## Installation

```sh
pip install "git+https://github.com/Jaswanth251106/AquaViz-Crop-Guidance.git@v1.0.2"
```

Install from the Git URL only: the name `crop_guidance` is not registered on
PyPI. For exact dependency versions, clone the repository and add
`-c constraints.txt` to your `pip install` command.

## Usage

### As a Python function

```python
from crop_guidance import InputError, recommend_crops

try:
    result = recommend_crops(18, "December")
    print([crop["crop"] for crop in result["recommended_crops"]])
    # ['Chickpea', 'Mustard', 'Lentil', 'Barley', 'Pea', 'Wheat', 'Sunflower']
except InputError as error:
    print(error.errors)  # one message per problem
```

### Inside your FastAPI app

```python
from fastapi import FastAPI
from crop_guidance.api import install_error_handlers, router

app = FastAPI()
app.include_router(router)  # or include_router(router, prefix="/api")
install_error_handlers(app)
```

### As a standalone service

```sh
git clone https://github.com/Jaswanth251106/AquaViz-Crop-Guidance.git
cd AquaViz-Crop-Guidance/crop_guidance
pip install -r requirements.txt
python -m uvicorn app:app --port 8100
```

Interactive API documentation is then at `http://127.0.0.1:8100/docs`.

## API reference

| Method | Route                | Purpose |
|--------|----------------------|---------|
| POST   | `/crop-advice`       | Advice from a JSON body: `{"gwl": 18, "month": 12}` |
| GET    | `/crop-advice`       | The same from a query string: `?gwl=18&month=12` |
| GET    | `/crop-advice/rules` | All rule tables |
| GET    | `/health`            | Status and rules version (standalone service only) |

### Inputs

| Field   | Accepts |
|---------|---------|
| `gwl`   | Depth of water in metres below ground, as a number or plain decimal string. A negative value is read as depth. |
| `month` | 1 to 12, a month name or abbreviation, or a `YYYY-MM-DD` date. |

### Response

| Field | Contents |
|-------|----------|
| `season` | Name, months and a short note |
| `water_availability` | Depth band, its meaning, the season's effect and allowed water needs |
| `recommended_crops` | Crop, water need, water figure and a plain-language reason |
| `not_recommended_crops` | The season's other crops, in the same shape |
| `advisories` | Irrigation, borewell and sowing tips that apply |
| `notes` | Warnings about the input, such as a depth of 0 |
| `disclaimer` | **Always show this with the results** |

The response also carries `status`, `input` and `rules_version`.

Invalid input returns HTTP 422 with every problem listed:

```json
{ "status": "INVALID_INPUT", "errors": ["..."] }
```

Request bodies over 4096 bytes are refused the same way. A full example response
is in [INTEGRATION.md](INTEGRATION.md#request-and-response).

## Before you go live

**Your data.** The module cannot tell where a reading came from, so the backend
must:

- send only depth-below-ground readings (India-WRIS/NWDP datatype codes
  GGZ/HGZ), never elevation readings (MS4/MSL);
- never send 0 or a placeholder for a missing reading;
- show the date of the reading next to the results.

**Your deployment.** The package has no authentication or rate limiting, and the
standalone service allows requests from all origins. Restrict the origins, put it
behind a reverse proxy with size and rate limits, and add authentication if it is
not meant to be public. See
[Production settings](INTEGRATION.md#production-settings).

## Development

From the repository root:

```sh
pip install -r crop_guidance/requirements.txt
python -m unittest discover -s crop_guidance/tests -t crop_guidance
```

```text
crop_guidance/
├── app.py              standalone service
├── crop_guidance/
│   ├── rules.py        rule data only
│   ├── engine.py       input checks and decision logic
│   └── api.py          HTTP routes
└── tests/
```

Change rule values only after expert review, and update `RULES_VERSION` when you
do.

## Documentation

| Document | For |
|----------|-----|
| [INTEGRATION.md](INTEGRATION.md) | Backend developers: inputs, responses, errors, production settings |
| [EXPERT_REVIEW.md](crop_guidance/EXPERT_REVIEW.md) | Agriculture experts: checklist of every rule |
| [Rules README](crop_guidance/README.md) | How the rules are applied |
| [AUDIT_REPORT.md](AUDIT_REPORT.md) | Security and correctness audit of v1.0.0 and the fixes in v1.0.1 |

## License

[MIT](LICENSE) © 2026 AquaViz team
