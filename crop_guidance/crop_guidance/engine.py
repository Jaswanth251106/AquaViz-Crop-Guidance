"""Rule-based crop guidance from groundwater depth and month."""

import math
import re
from datetime import date
from numbers import Real

from . import rules

_MONTH_NAMES = (
    "january february march april may june july august september october november december"
).split()
_MONTHS = {name: number for number, name in enumerate(_MONTH_NAMES, 1)}
_MONTHS |= {name[:3]: number for name, number in _MONTHS.items()}
_MONTHS["sept"] = 9

_NEED_ORDER = {"Low": 0, "Medium": 1, "High": 2}


class InputError(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors))
        self.errors = errors


def _parse_month(month):
    """Return 1-12, or None if the value is not a month."""
    if isinstance(month, str):
        text = month.strip().lower()
        if text in _MONTHS:
            return _MONTHS[text]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            try:
                return date.fromisoformat(text).month
            except ValueError:
                return None
        if not re.fullmatch(r"\d{1,2}(\.0+)?", text):
            return None
        month = float(text)
    if isinstance(month, Real) and not isinstance(month, bool) and month in range(1, 13):
        return int(month)
    return None


def _parse_gwl(gwl, errors, notes):
    """Return depth in metres, or None after recording why not."""
    if gwl is None:
        errors.append("gwl is required: groundwater level in metres below ground.")
        return None
    if isinstance(gwl, str):
        try:
            gwl = float(gwl.strip())
        except ValueError:
            pass  # still a str, rejected below
    if isinstance(gwl, bool) or not isinstance(gwl, Real):
        errors.append(f"gwl must be a number of metres, got {gwl!r}.")
        return None
    try:
        value = float(gwl)
    except OverflowError:
        value = math.inf
    if not math.isfinite(value):
        errors.append("gwl must be a finite number.")
        return None
    depth = abs(value)
    if depth > rules.MAX_PLAUSIBLE_DEPTH_M:
        errors.append(
            f"gwl of {value:g} m is deeper than {rules.MAX_PLAUSIBLE_DEPTH_M} m; it is probably an "
            "elevation above sea level. Give the depth of water below ground."
        )
        return None
    if value < 0:
        notes.append(f"Negative gwl {value:g} was read as a depth of {depth:g} m below ground.")
    return depth


def _crop_item(crop, band, depth_text, level, allowed):
    name, need = crop["crop"], crop["water_need"]
    if need not in allowed:
        verdict = "which is more than this water level and season can support"
    elif need == "Medium":
        verdict = "which is easily met" if level >= 3 else "which is workable with careful irrigation"
    else:
        verdict = "which this water level and season can support"
    fao = crop["fao_range_mm"]
    return {
        "crop": name,
        "water_need": need,
        "water_need_detail": (
            f"{fao[0]}-{fao[1]} mm over the growing period (FAO)" if fao
            else f"{need.lower()}-water crop (agronomic guidance)"
        ),
        "reason": (
            f"{name} has a {need.lower()} water need, {verdict}. {crop['why']} "
            f"Groundwater is {depth_text} m below ground ({band['name']} band)."
        ),
    }


def recommend_crops(gwl, month) -> dict:
    """Recommend crops for a groundwater depth (m below ground) and a month.

    Raises InputError listing every problem with the inputs.
    """
    errors, notes = [], []
    month_number = _parse_month(month)
    if month_number is None:
        errors.append(f"month must be 1-12, a month name or a YYYY-MM-DD date, got {month!r}.")
    depth = _parse_gwl(gwl, errors, notes)
    if errors:
        raise InputError(errors)

    season = rules.SEASON_BY_MONTH[month_number]
    band = next(b for b in rules.DEPTH_BANDS if b["max_m"] is None or depth < b["max_m"])
    level = min(4, max(0, band["level"] + rules.SEASON_ADJUSTMENT[season]))
    effective_band = next(b["name"] for b in rules.DEPTH_BANDS if b["level"] == level)
    allowed = rules.ALLOWED_NEEDS[level]
    depth_text = str(depth).removesuffix(".0")

    recommended, not_recommended = [], []
    for crop in rules.CROPS:
        if crop["season"] == season:
            target = recommended if crop["water_need"] in allowed else not_recommended
            target.append(_crop_item(crop, band, depth_text, level, allowed))
    recommended.sort(key=lambda item: _NEED_ORDER[item["water_need"]])

    if level > band["level"]:
        season_effect = f"{season} raises the water level one step, from {band['name']} to {effective_band}."
    elif level < band["level"]:
        season_effect = f"{season} lowers the water level one step, from {band['name']} to {effective_band}."
    else:
        season_effect = f"{season} leaves the water level at {effective_band}."

    advisories = []
    if level <= 1:
        advisories.append("Water is deep: use drip or sprinkler irrigation, or consider rain-fed crops.")
    if season == "Zaid" and level <= 2:
        advisories.append("Irrigate early in the morning or in the evening, and mulch to reduce evaporation.")
    if band["level"] <= 1:
        advisories.append("Avoid drilling new deep borewells.")
    if month_number in rules.TRANSITION_HINT:
        advisories.append(rules.TRANSITION_HINT[month_number])

    return {
        "status": "OK",
        "input": {"gwl_m_below_ground": depth, "month": month_number},
        "season": {"name": season, **rules.SEASON_INFO[season]},
        "water_availability": {
            "band": band["name"],
            "meaning": band["meaning"],
            "season_effect": season_effect,
            "effective_band": effective_band,
            "allowed_water_needs": sorted(allowed, key=_NEED_ORDER.get),
        },
        "recommended_crops": recommended,
        "not_recommended_crops": not_recommended,
        "advisories": advisories,
        "notes": notes,
        "rules_version": rules.RULES_VERSION,
        "disclaimer": rules.DISCLAIMER,
    }
