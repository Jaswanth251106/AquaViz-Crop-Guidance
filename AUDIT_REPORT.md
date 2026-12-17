# AquaViz Crop Guidance: audit report (Phase 1)

Audited: commit `5f4584f` (tag `v1.0.0`), 2026-12-17. Audit only: no source file was changed. All runs used fresh virtual environments and clones outside the repository.

## Verdict: READY WITH CONDITIONS

The decision logic does what `rules.py` says (25 of 25 hand-derived cases match), all 23 tests pass on Python 3.10 to 3.13 with 100% line and branch coverage, every FAO figure matches Table 5, and no secrets or known-vulnerable dependencies were found. It is not ready to show farmers as it stands: the API has no body or string size limit and echoes rejected input back in full (a 100 MB request produced a 100 MB response), some output text claims more than the rules support, the backend's data obligations are not named precisely, the rules have had no agriculture expert review, and there is no LICENSE. The test suite is also weaker than its coverage suggests: 13 of 17 deliberate mistakes passed it. No Critical issue was found. Conditions: complete fixes 1 to 5 below before go-live.

## Results

Line numbers refer to `v1.0.0`. `engine.py`, `rules.py` and `api.py` are in `crop_guidance/crop_guidance/`.

| # | Item | Result | Severity | Evidence | Recommended fix |
|---|------|--------|----------|----------|-----------------|
| 1 | Git state and tag | PASS | – | `git status`: clean. `git rev-parse HEAD main origin/main v1.0.0` and `git ls-remote origin`: all `5f4584f`. The tag is lightweight (`git cat-file -t v1.0.0` prints `commit`). Committing this report puts local `main` one commit ahead. | Optional: annotated tags from now on. |
| 2 | Secrets and personal data | WARN | Low | `git log -p --all` pattern scan and `detect-secrets 1.5.0` (files and history patch): no secrets. Two unreachable local blobs are earlier drafts of the README and `app.py`, no secrets. All 5 commits carry an institutional student email as author and committer, and the repository is public (anonymous GitHub API request: 200). `gitleaks` was not installed. | Use a GitHub noreply address for future commits. Rewriting history is probably not worth it. |
| 3 | `.gitignore` | FAIL | Low | `.gitignore:1-6` covers `venv/`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `build/`, `*.egg-info/`. Missing `.env`, `dist/`, `.coverage`, `.ruff_cache/`. No large or generated file is tracked (14 files, 884 lines). | Add the four patterns. |
| 4 | LICENSE and docs | FAIL | Medium | `ls LICENSE*`: no such file. `crop_guidance/README.md:60-64` mounts `router` without `install_error_handlers`; run that way, a list body returns `{"detail":[...]}`, not the `INVALID_INPUT` promised at `README.md:58`. Both JSON examples in `INTEGRATION.md` match real output exactly. The README test command works. `EXPERT_REVIEW.md` crop tables agree with `rules.py`. | Add a LICENSE (owner's choice). Add the `install_error_handlers` line to the README. |
| 5 | Hand-derived cases | PASS | – | 25 cases derived from `rules.py` before running: all seasons, all bands, edges 4.99/5, 9.99/10, 19.99/20, 39.99/40, 199.99/200, negatives, numeric strings, Kharif +1 and Zaid -1 with both clamps. Season, band, effective band and recommended set compared. 0 mismatches. | None. |
| 6 | Rule structure | WARN | Medium | 12 months map to one season each; bands are contiguous; 28 crop/season pairs, no duplicates, all have season, water_need, why; no empty result for any depth and month. But **Summer paddy (`rules.py:74`) is never recommended**: High need requires level 4, and Zaid's maximum is 3. | Ask the expert whether this is intended. No value change without approval. |
| 7 | Reason texts | FAIL | High | (a) `engine.py:91` labels the six crops with no FAO range "(agronomic guidance)"; no source exists, and `rules.py:5-6` says they need expert confirmation. (b) `engine.py:84`: at 150 m in Kharif, "Jowar ... which this water level and season can support". (c) `engine.py:82`: "easily met", with soil and rainfall unknown. (d) `engine.py:132`: when clamped, prints "Kharif leaves the water level at High" and "Zaid leaves the water level at Very low", though both seasons have an adjustment. (e) "raises the water level" (`engine.py:128`) reads as if groundwater physically rose. (f) Repetition: "has a medium water need ... Moderate water use in summer." The printed depth and need word were correct in every sample; tiny values print as `1e-07 m`. | Reword (needs your approval). Change (a) to "not yet confirmed". |
| 8 | Edge inputs | WARN | Medium | See "Edge inputs" below. Accepts `"1e2"` as 100 m, `"1_8"` as 18 m and non-ASCII digits. Rejects `Decimal('18')`, the type many database drivers return for NUMERIC columns. | Accept `Decimal`; restrict strings to plain ASCII decimals. |
| 9 | Test suite | WARN | Low | `requirements.txt` env: 23 run, 0 failed, 1 warning (`StarletteDeprecationWarning`, `httpx` to `httpx2`). `pip install .` env: the suite cannot run as installed, because `httpx` is not declared (16 run, 1 import error); after adding `httpx`, 23 pass with the same warning. | Add a `test` extra to `pyproject.toml`; plan the move to `httpx2`. |
| 10 | Coverage | PASS | – | `coverage run --branch`: `engine.py` 100 statements/46 branches, `api.py` 37/2, `rules.py` 10/0, all 100%. No untested branch. | None. |
| 11 | Mutation testing | FAIL | Medium | 17 mutations in a scratch copy (since deleted): 4 caught, **13 survived** (list below). | Add assertions for season per month, crop need per crop, advisories, wording, the 200 m boundary and the disclaimer text. |
| 12 | HTTP API | FAIL | Medium | Valid requests, `/health`, `/crop-advice/rules`, every bad value from item 8, malformed JSON, list, empty, `null`, wrong or missing Content-Type: 200 or 422 `INVALID_INPUT` as expected. No 500, traceback or path. But a 5000-digit integer, invalid UTF-8 and JSON nested 5000 deep return **400** `{"detail":"There was an error parsing the body"}`, which `INTEGRATION.md:112-129` does not document. | Return `INVALID_INPUT` for these on the crop routes, or document the 400. |
| 13 | Host app integration | PASS | – | Host app with its own routes, with and without `install_error_handlers`: validation errors, malformed JSON, `HTTPException(418)` and 404 are byte-identical. Crop routes under `/api` use `INVALID_INPUT`. | None (README gap is item 4). |
| 14 | Response stability | PASS | – | 100 identical GETs and one POST gave byte-identical bodies. Field names match `INTEGRATION.md:67-109`. `disclaimer` is set on every success (`engine.py`, final return). 422 responses carry none, as documented. | None. |
| 15 | Dependencies | WARN | Low | `pip-audit` on both environments: no known vulnerabilities (the local package itself is not on PyPI, so it is skipped). `pyproject.toml:10` and `requirements.txt` use `>=` only, with no upper bound or lock file. Minimum versions (fastapi 0.139.0, pydantic 2.12.5, uvicorn 0.51.0, httpx 0.28.1) pass all tests. Resolved today: fastapi 0.168.1, starlette 1.10.0, pydantic 2.14.4. | Add a lock or constraints file for deployment. |
| 16 | Static analysis | PASS | Low | `bandit -r crop_guidance`: 0 issues of any severity (431 lines). `ruff check`: 4 style findings (import order x2, `__all__` order, list literal). Extended ruleset: 36, mostly long lines in `rules.py`. No correctness or security finding. | Optional `ruff check --fix`. |
| 17 | Input safety | FAIL | High | No body size or string length limit. `engine.py:56` and `:108` echo the raw value with `!r`: 1 MB, 20 MB and 100 MB requests each returned a response of the same size (100 MB in 1.7 s); a 60 kB GET query is also echoed. No `eval`, `exec`, `pickle`, `subprocess`, file or network access in request paths. The regexes (`engine.py:32`, `:37`) are linear; no ReDoS. | Truncate echoed values (about 50 characters), cap field length, and set a body limit (a few kB) at the proxy or in the app. |
| 18 | CORS, auth, rate limit | WARN | Medium | `app.py:10`: `allow_origins=["*"]`, all methods and headers; preflight from a foreign origin: 200, `*`. No authentication or rate limit. The data is not sensitive and no cookies are used, so the risk is abuse of server resources, which item 17 amplifies. | Production: list the dashboard origins only, put it behind a reverse proxy with a body limit (for example 16 kB) and a per-IP rate limit (for example 60 per minute), and require auth if it is not meant to be public. Not changed here. |
| 19 | Logging | PASS | Low | The package logs nothing. Uvicorn's access log records method, path and query (`gwl`, `month`: not personal data). No internals reach clients. Rejected input is not logged, so data problems are only visible to the caller. | Optional: log rejected inputs, truncated. |
| 20 | Supply chain | WARN | Medium | No `setup.py`; build is plain `setuptools>=61`, so installing runs no custom code. The wheel holds only the four package modules. `crop_guidance`, `crop-guidance`, `aquaviz` and `aquaviz-crop-guidance` all return 404 on PyPI: **unclaimed**, so someone else could publish `crop_guidance` and a plain `pip install crop_guidance` would fetch it. `pyproject.toml` has no license, authors, readme or URLs. The documented git-tag install was run and works. | Tell integrators to install only by git URL; consider a more specific name; add metadata. |
| 21 | Quality | WARN | Low | Data and logic are well separated. Level thresholds and clamp limits are literals in `engine.py:82`, `:115`, `:135-139`; advisory texts live in `engine.py`, so `/crop-advice/rules` does not expose them. Most functions have no type hints and several no docstring. No dead code or meaningful duplication. | Move advisory thresholds and texts to `rules.py` when next edited. |
| 22 | Performance | PASS | – | 10,000 `recommend_crops()` calls: 0.085 s. 1,000 sequential HTTP POSTs: 1.55 s. Nothing slow for normal input. | None. |
| 23 | Python versions | PASS | – | 23/23 on 3.10.22, 3.11.18, 3.12.16, 3.13.14. 3.9.25 is refused by `requires-python = ">=3.10"`. | None. |
| 24 | FAO figures | PASS | Low | Table 5 fetched from fao.org: every figure in `rules.py` matches. Proxies: Groundnut = Peanut; Jowar, Bajra, Fodder sorghum = Sorghum/Millet; Moong, Urad = Bean; Watermelon, Muskmelon = Melon; Summer paddy = Rice. No range: Ragi, Tur, Chickpea, Mustard, Lentil, Cucumber. Ragi is a millet and could arguably use the Sorghum/Millet row that Bajra uses. `EXPERT_REVIEW.md:39-42` does not list the Melon and Summer paddy proxies. | List all proxies; ask the expert about Ragi. |
| 25 | Expert review and claims | WARN | Medium | `EXPERT_REVIEW.md:26` asks about rice up to 10 m. Not asked: Summer paddy never suggested; sugarcane and cotton also allowed up to 10 m in Kharif; the thresholds that trigger each advisory; Melon, paddy and Ragi proxies; treating negative values as depth and 0 as surface water. `INTEGRATION.md:6-8` says review is pending, but `README.md` and the `disclaimer` field do not. Review form is blank. | Add the questions; state "not yet expert-reviewed" in the README. |
| 26 | Data contract | WARN | High | `INTEGRATION.md:53-58` says depth not elevation, only values over 200 are caught, and do not send 0 for missing. It does not name the fields to use or avoid (no mention of GGZ, HGZ, MS4 or MSL anywhere), and `:50` says "as received from NWDP", which invites pass-through. The README says neither. `0` is accepted with no note (High band, the most permissive). | Name the correct and forbidden fields after checking them against NWDP; require the backend to drop 0 and missing readings; consider a `notes` entry when `gwl` is 0. |

## Edge inputs

| Input | Behaviour | Correct? |
|-------|-----------|----------|
| `0`, `0.0`, `-0.0` | Depth 0, High band | Yes by the rules; see item 26 |
| `199.99`, `200` / `200.01`, `-200.01` | Accepted / rejected as likely elevation | Yes |
| `"x"*100000` / `"1"*100000` | Rejected, echoed in full / "must be finite" | Rejection yes, echo no |
| Arabic-Indic or full-width digits | Accepted as 18 m or December | Questionable |
| Superscript digits, `"0x12"`, `"18,5"`, `"18m"` | Rejected | Yes |
| `"1e2"`, `"1_8"`, `"+18"` | 100 m, 18 m, 18 m | `1e2` and `1_8` questionable |
| `" 18 "`, `"18\n"` | Accepted | Yes |
| Booleans, lists, dicts, `None`, NaN, Infinity, `10**400` | Rejected with a message | Yes |
| `Decimal`, `bytes` | Rejected | `Decimal` should be accepted |
| Month `0`, `13`, `"13"`, `"012"`, `1.5`, `"sept."` | Rejected | Yes |
| Month `"Sept"`, `" DEC "`, `12.0`, `"12.0"`, `"2026-12-15"` | Accepted | Yes |
| `"2026-02-30"`, `"2026-13-01"`, `"20261215"`, a datetime string, a `date` object | Rejected | Acceptable; `date` objects and datetimes could be supported |
| Month `10**5000` (direct call only) | Raw `ValueError`, not `InputError` | No (very minor) |

## Surviving mutations (item 11)

October moved to Rabi; February moved to Zaid; Sugarcane need High to Low; Wheat FAO range divided by 10; max depth `>` to `>=`; drip advisory threshold changed; borewell advisory threshold changed; Zaid irrigation advisory removed; "easily met" threshold changed; "raises" wording changed; transition hints removed; band name removed from the reason; disclaimer replaced with `"x"`.

Caught: band edge `<` to `<=`; Zaid adjustment removed; High added to level 3; Medium added to level 1.

## Commands used

`git status`, `git rev-parse`, `git ls-remote`, `git log -p --all`, `git fsck --unreachable`; `uv venv` and `uv pip install` (`-r requirements.txt`, `pip install .`, minimum pins, git tag URL); `python -m unittest discover -s crop_guidance/tests -t crop_guidance`; `coverage run --branch`; `ruff check`; `bandit -r`; `pip-audit --path`; `detect-secrets scan`; `uvicorn app:app` probed with `httpx`; scratch scripts for the hand-derived cases, edge inputs, host app, mutations and timing. The scratch scripts are not committed.

Not checked: `gitleaks`; a concurrent load test; Linux or macOS (Windows only); NWDP field definitions against the live portal; agronomic correctness beyond FAO Table 5.

## Fix list, most important first

### Fix before go-live

1. Limit request size and field length, and truncate echoed values (items 17, 18).
2. Replace "(agronomic guidance)" for crops with no FAO range with wording that says it is unconfirmed (item 7a). Needs wording approval.
3. Tighten the data contract: name correct and forbidden NWDP fields, remove "as received", require dropping 0 and missing values, add a `notes` entry for 0 (item 26).
4. Complete `EXPERT_REVIEW.md` (Summer paddy, sugarcane and cotton, advisory thresholds, proxies, 0 and negatives), say "not yet expert-reviewed" in the README, and get the review done (items 6, 24, 25).
5. Add a LICENSE; you choose which (item 4).
6. Fix the overclaiming and misleading reason and season texts (item 7b-f). Needs wording approval.
7. Return `INVALID_INPUT` instead of the undocumented 400, or document it (item 12).
8. Add `install_error_handlers` to the README mount example (item 4).
9. Document production settings: restricted CORS origins, proxy body and rate limits, authentication (item 18).
10. Add tests that catch the 13 surviving mutations (item 11).

### Can wait

11. Accept `Decimal`; reject `1e2`, `1_8` and non-ASCII digits; raise `InputError` for huge integers (item 8).
12. Add `.env`, `dist/`, `.coverage`, `.ruff_cache/` to `.gitignore` (item 3).
13. Add a `test` extra and a constraints file; plan for `httpx2` (items 9, 15).
14. Add package metadata and consider a more specific package name (item 20).
15. Style: ruff findings, type hints, docstrings, move advisory data to `rules.py` (items 16, 21).
16. Use a noreply commit email from now on (item 2).
