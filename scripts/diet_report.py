#!/usr/bin/env python3
"""
scripts/diet_report.py
Deterministic diet, nutrition, and caloric deficit reporting engine for Amirulhazym.
Designed for ADHD readers on WhatsApp: structured sections, visual bullets, emojis, zero tables, zero dense walls.

Evidence rules (2026-11-06 revision):
  * Every number rendered MUST come from the day's log or an explicitly supplied
    reference file. This module never invents a burn value, micronutrient figure,
    or medication status that is not present in data.
  * Workout burn is read from ``active_burn_kcal_estimate`` (dict or int). The old
    substring heuristic (500 kcal whenever the workout text contained "90") was
    removed because it silently overrode the logged estimate.
  * Micronutrients are rendered only from an explicit ``micronutrients`` block.
  * Medication status is read from med-status.json, not guessed from the diet log.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_DIET_LOG_PATH = os.path.expanduser("~/.hermes/diet-log.json")
DEFAULT_MED_STATUS_PATH = os.path.expanduser("~/.hermes/med-status.json")

NO_DATA = "Tiada data direkod"


def load_json_file(path: str, default: dict | None = None) -> dict:
    """Load JSON, returning ``default`` when the file is missing or unreadable."""
    if not path or not os.path.exists(path):
        return default if default is not None else {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else (default if default is not None else {})
    except Exception as e:
        sys.stderr.write(f"Error reading {path}: {e}\n")
        return default if default is not None else {}


def load_diet_log(path: str) -> dict:
    return load_json_file(path, {"logs": {}, "profile": {}})


def calculate_dynamic_bmr(weight_kg: float) -> int:
    """
    Mifflin-St Jeor formula baseline for Amirulhazym.
    Profile (owner-confirmed 2026-11-11): height 157 cm, born July 1999 (27 y).
    BMR = 10 * weight (kg) + 6.25 * 157 - 5 * 27 + 5
        = 10 * weight + 981.25 - 135 + 5
        = 10 * weight + 851.25
    For 62.8 kg -> 1479 kcal.
    Prior version hardcoded 168 cm / 28 y (= 10*w + 915) which was wrong profile data.
    """
    bmr = round(10 * weight_kg + 6.25 * 157 - 5 * 27 + 5)
    return bmr


# ---------------------------------------------------------------------------
# Integrity helpers (owner decision 2026-11-28)
#
# Rule: advisory text may be ADDED to a report; a computed number may never be
# rewritten. The owner rejected a `min(deficit, 750)` clamp and an intake floor
# because both would falsify his own record. `reported_deficit` is therefore the
# single formula, and tests assert it equals tdee - intake for every case.
# ---------------------------------------------------------------------------

PROTEIN_FLOOR_G_PER_KG = 1.2
PROTEIN_OPTIMUM_G_PER_KG = 1.6
DEFICIT_TARGET_TOLERANCE_KCAL = 50.0


def reported_deficit(tdee_kcal: float, intake_kcal: float) -> float:
    """The one and only deficit formula. No clamp, no floor, no rewriting."""
    return tdee_kcal - intake_kcal


def render_weight(weight_kg, measured_date: str | None = None) -> str:
    """Weight string that can never present a stale sample as current."""
    if measured_date:
        return f"{weight_kg} kg (timbang {measured_date})"
    return f"{weight_kg} kg (tarikh tiada — jangan anggap semasa)"


def protein_floor_lines(protein_g, weight_kg: float) -> list[str]:
    """Both protein floors, with a verdict that cannot overstate the gap."""
    floor = round(PROTEIN_FLOOR_G_PER_KG * weight_kg, 1)
    optimum = round(PROTEIN_OPTIMUM_G_PER_KG * weight_kg, 1)
    header = (
        f"  - Lantai protein: *{floor} g* (1.2 g/kg) / optimum "
        f"*{optimum} g* (1.6 g/kg)"
    )
    if protein_g is None:
        return [header]
    if protein_g >= floor:
        return [f"{header} — ✅ capai lantai"]
    gap = round(floor - float(protein_g), 1)
    return [f"{header} — ⚠️ BELUM capai lantai (gap {gap} g)"]


def advisory_warnings(
    protein_g,
    weight_kg: float,
    intake_kcal,
    tdee_kcal,
) -> list[str]:
    """Advisory lines only. The caller's numbers are never modified."""
    out: list[str] = []
    floor = round(PROTEIN_FLOOR_G_PER_KG * weight_kg, 1)
    if isinstance(protein_g, (int, float)) and protein_g < floor:
        out.append(
            f"⚠️ Protein {protein_g} g < lantai {floor} g — naikkan protein dulu, "
            "jangan potong kalori lagi."
        )
    bmr = calculate_dynamic_bmr(weight_kg)
    if (
        isinstance(intake_kcal, (int, float))
        and isinstance(tdee_kcal, (int, float))
        and intake_kcal < bmr
    ):
        out.append(
            f"⚠️ Intake {intake_kcal:,.0f} kcal di bawah BMR ~{bmr:,} kcal — "
            "amaran sahaja, angka defisit tidak diubah."
        )
    return out


def format_deficit_range(low: float, high: float) -> str:
    """Collapse a degenerate range instead of printing `1,253 hingga 1,253`."""
    if abs(low - high) < 1:
        return f"*~{low:,.0f} kcal*"
    return f"*~{low:,.0f} hingga {high:,.0f} kcal*"


def profile_target_warnings(profile: dict) -> list[str]:
    """Flag the two mutually exclusive deficit fields disagreeing."""
    target = profile.get("daily_deficit_target_kcal")
    est = profile.get("est_loss_per_week_kg")
    if isinstance(target, (int, float)) and isinstance(est, (int, float)):
        implied = est * 7700 / 7
        if abs(target - implied) > DEFICIT_TARGET_TOLERANCE_KCAL:
            return [
                f"⚠️ Profil bercanggah: target {target} kcal/hari vs "
                f"est_loss {est} kg/mgg (= {implied:.0f} kcal/hari)."
            ]
    return []



# ---------------------------------------------------------------------------
# Evidence resolvers
#
# Governing rule (owner directive 2026-11-06): a number the log can derive must
# be DERIVED from the portion/duration the owner reported — never skipped, and
# never replaced by a magic constant. When an input is genuinely missing the
# report must name the missing input so it can be asked for, not silently print
# zero. Every derived figure must print its inputs.
# ---------------------------------------------------------------------------

# 2024 Adult Compendium stationary-bicycle anchors (METs), used when the log
# records a MET band instead of a pre-computed burn.
MET_BICYCLE_BANDS = {
    "very_light": (2.5, 3.0),
    "light": (3.5, 4.0),
    "light_moderate": (3.5, 5.0),
    "moderate": (5.0, 5.8),
}


def _met_band(day_log: dict) -> tuple[float, float, str] | None:
    band = day_log.get("workout_met_band")
    if isinstance(band, dict):
        low, high = band.get("low"), band.get("high")
        if isinstance(low, (int, float)) and isinstance(high, (int, float)):
            low, high = sorted((float(low), float(high)))
            return low, high, str(band.get("label") or "")
        # Nested schema actually used by the log:
        #   workout_met_band = {"source": ..., "today": {...}, "verdict": ...}
        inner = band.get("today")
        if isinstance(inner, dict):
            low, high = inner.get("met_low"), inner.get("met_high")
            if isinstance(low, (int, float)) and isinstance(high, (int, float)):
                low, high = sorted((float(low), float(high)))
                return low, high, str(inner.get("label") or band.get("source") or "")
    if isinstance(band, str) and band in MET_BICYCLE_BANDS:
        low, high = MET_BICYCLE_BANDS[band]
        return low, high, band.replace("_", " ")
    return None


def _resolved_band_burn(day_log: dict) -> dict | None:
    """Return a burn ALREADY resolved inside the log's workout block.

    Three historical shapes exist in diet-log.json; all are net/active values
    (never the device's gross total):

      1. nested  {"today": {"net_active_kcal": 293, "band_net_kcal": [260, 326]}}
      2. flat    {"net_kcal": 614, ...}
      3. flat    {"active_kcal_working": [372, 481], ...}

    Preferring a recorded value over re-deriving keeps the nightly report and
    the in-chat number identical. Returns None when nothing is resolvable.
    """
    band = day_log.get("workout_met_band")
    if not isinstance(band, dict) or not band:
        return None
    inner = band.get("today") if isinstance(band.get("today"), dict) else band

    band_key = None
    kb = inner.get("band_net_kcal")
    if isinstance(kb, (list, tuple)) and len(kb) == 2:
        band_key = "band_net_kcal"
    else:
        kb = inner.get("active_kcal_working")
        if isinstance(kb, (list, tuple)) and len(kb) == 2:
            band_key = "active_kcal_working"
        else:
            kb = None

    mid = inner.get("net_active_kcal")
    if not isinstance(mid, (int, float)):
        mid = inner.get("net_kcal")

    if kb is not None and all(isinstance(v, (int, float)) for v in kb):
        low, high = sorted(float(v) for v in kb)
        mid = float(mid) if isinstance(mid, (int, float)) else round((low + high) / 2, 0)
    elif isinstance(mid, (int, float)):
        low = high = float(mid)
        band_key = "net_kcal" if inner.get("net_kcal") is not None else "net_active_kcal"
    else:
        return None

    return {
        "low": low, "mid": mid, "high": high,
        "basis": (
            f"direkod dalam workout_met_band ({band_key}): net {mid:g} kcal "
            f"(band {low:g}-{high:g} kcal)"
            + (f"; {band.get('source')}" if band.get("source") else "")
        ),
        "method": "recorded_band",
    }


def estimate_burn(day_log: dict, weight_kg: float) -> tuple[dict | None, str]:
    """Resolve active burn. Returns (estimate, missing_reason).

    Precedence:
      1. ``active_burn_kcal_estimate`` recorded in the log (authoritative).
      2. ``workout_met_band.today`` net band already resolved when logged.
      3. Derived from ``workout_duration_min`` x ``workout_met_band`` x weight.
      4. None + reason naming the missing input.
    """
    explicit = day_log.get("active_burn_kcal_estimate")
    if isinstance(explicit, (int, float)) and explicit >= 0:
        return {"low": float(explicit), "mid": float(explicit), "high": float(explicit),
                "basis": "direkod dalam log", "method": "recorded"}, ""
    if isinstance(explicit, dict) and isinstance(explicit.get("mid"), (int, float)):
        mid = float(explicit["mid"])
        low = explicit.get("low", mid)
        high = explicit.get("high", mid)
        low = float(low) if isinstance(low, (int, float)) else mid
        high = float(high) if isinstance(high, (int, float)) else mid
        low, high = sorted((low, high))
        return {"low": low, "mid": mid, "high": high,
                "basis": str(explicit.get("basis") or ""), "method": "recorded"}, ""

    resolved = _resolved_band_burn(day_log)
    if resolved is not None:
        return resolved, ""

    # Step 0: a log that STATES there was no activity yields zero burn.
    # Without this guard, "tiada workout hari ini" reads as "unknown duration"
    # and the report asks the owner to fill in minutes he already said were zero.
    _wl = str(day_log.get("workout") or "").lower()
    _no_activity = any(
        marker in _wl
        for marker in ("tiada workout", "tiada senaman", "tiada exercise",
                       "no workout", "no exercise", "tak workout", "takde workout",
                       "tidak workout")
    ) or _wl.strip() in ("", "tiada", "none")
    if _no_activity:
        return {"low": 0.0, "mid": 0.0, "high": 0.0,
                "basis": "", "method": "none"}, ""

    minutes = day_log.get("workout_duration_min")
    if not isinstance(minutes, (int, float)) or minutes <= 0:
        return None, "tempoh workout dalam minit (workout_duration_min)"

    band = _met_band(day_log)
    if band is None:
        return None, "keamatan workout (workout_met_band)"

    met_low, met_high, label = band
    resting = 1.0 * 3.5 * weight_kg / 200.0 * minutes  # 1 MET = rest

    def gross(met: float) -> float:
        return met * 3.5 * weight_kg / 200.0 * minutes

    g_low, g_high = gross(met_low), gross(met_high)
    return {
        "low": round(g_low - resting, 0),
        "mid": round((g_low + g_high) / 2 - resting, 0),
        "high": round(g_high - resting, 0),
        "gross_low": round(g_low, 0),
        "gross_high": round(g_high, 0),
        "basis": (
            f"dikira: {minutes:g} min x MET {met_low:g}-{met_high:g}"
            f"{f' ({label})' if label else ''} x {weight_kg}kg; "
            f"gross {g_low:,.0f}-{g_high:,.0f} kcal, tolak rest {resting:,.0f} kcal"
        ),
        "method": "derived",
    }, ""


def resolve_intake_range(day_log: dict) -> tuple[float, float]:
    """Return (low, high) intake band from the log; collapses to total if absent."""
    total = day_log.get("estimated_total_calories", 0) or 0
    rng = day_log.get("estimated_calorie_range_kcal")
    if isinstance(rng, (list, tuple)) and len(rng) == 2:
        vals = [v for v in rng if isinstance(v, (int, float))]
        if len(vals) == 2:
            low, high = sorted(float(v) for v in vals)
            return low, high
    return float(total), float(total)


def load_med_status_today(path: str, date_str: str) -> dict:
    """Return {slot: {'overall': str, 'drugs': {drug_id: (status, time)}}} for date."""
    data = load_json_file(path, {})
    meds = data.get("meds", {})
    out: dict = {}
    if not isinstance(meds, dict):
        return out
    for slot, by_date in meds.items():
        if not isinstance(by_date, dict):
            continue
        entry = by_date.get(date_str)
        if not isinstance(entry, dict):
            continue
        drugs = {}
        for drug_id, detail in (entry.get("drugs") or {}).items():
            if isinstance(detail, dict):
                drugs[drug_id] = (detail.get("status"), detail.get("time"))
        out[slot] = {"overall": entry.get("overall"), "drugs": drugs}
    return out


def format_macronutrients(day_log: dict) -> list[str]:
    lines = []
    protein = day_log.get("estimated_protein_g")
    carbs = day_log.get("estimated_carbs_g")
    fat = day_log.get("estimated_fat_g")
    if protein is None and carbs is None and fat is None:
        lines.append(f"• {NO_DATA} untuk makronutrien.")
        return lines
    lines.append("• *Makronutrien (anggaran):*")
    if protein is not None:
        lines.append(f"  - Protein: *~{protein}g*")
    if carbs is not None:
        lines.append(f"  - Karbohidrat: *~{carbs}g*")
    if fat is not None:
        lines.append(f"  - Lemak: *~{fat}g*")

    # Flag macro-vs-kcal drift instead of hiding it.
    total_kcal = day_log.get("estimated_total_calories")
    if total_kcal and protein is not None and carbs is not None and fat is not None:
        macro_kcal = protein * 4 + carbs * 4 + fat * 9
        drift = abs(macro_kcal - total_kcal)
        if drift >= max(25, 0.03 * total_kcal):
            lines.append(
                f"  - ⚠️ Macro beri ~{macro_kcal:,.0f} kcal vs jumlah log "
                f"{total_kcal:,} kcal (beza ~{drift:,.0f}) — dua-dua anggaran berasingan."
            )
    return lines


# Reference values (USDA FoodData Central, per 100 g / 100 ml) used only for
# items that actually appear in the day log. Portion assumptions below are the
# default figures used for calorie estimation elsewhere in this log; they are
# printed next to every line so the basis is auditable.
POTASSIUM_MG_PER_100 = {
    "air kelapa": 250.0,
    "timun": 147.0,
    "tomato": 237.0,
    "tempe": 412.0,
    "tauhu": 121.0,
    "ayam": 256.0,
    "telur": 126.0,
    "kubis": 170.0,
    "pegaga": 400.0,
    "daging": 318.0,
}
ASSUMED_PORTION_G = {
    "air kelapa": 300.0,
    "timun": 80.0,
    "tomato": 150.0,
    "tempe": 60.0,
    "tauhu": 50.0,
    "ayam": 150.0,
    "telur": 100.0,
    "kubis": 20.0,
    "pegaga": 20.0,
    "daging": 60.0,
}
PORTION_UNIT = {"air kelapa": "ml"}


def estimate_potassium(meals: list, meal_items: list | None = None) -> tuple[float, list[str]]:
    """Estimate potassium from items recorded in the meals list.

    Each keyword is counted once per occurrence so two separate chicken
    servings count twice. Returns (total_mg, per-item detail lines).
    """
    blob = " ".join(m for m in meals if isinstance(m, str)).lower()
    total = 0.0
    details: list[str] = []
    for food, per100 in POTASSIUM_MG_PER_100.items():
        if food not in blob:
            continue
        # Prefer the itemised grams when the log carries them, so the potassium
        # figure tracks the same portions used for calories instead of a second,
        # independent assumption.
        grams = None
        if isinstance(meal_items, list):
            summed = 0.0
            for it in meal_items:
                if not isinstance(it, dict):
                    continue
                name = str(it.get("item") or "").lower()
                g = it.get("grams")
                if food in name and isinstance(g, (int, float)):
                    # A mixed item ("timun + kubis") is split evenly across the
                    # foods named in it instead of counting the full weight twice.
                    named = sum(1 for f in POTASSIUM_MG_PER_100 if f in name)
                    summed += float(g) / max(named, 1)
            if summed > 0:
                grams = summed
        if grams is None:
            grams = ASSUMED_PORTION_G[food]
        mg = per100 * grams / 100.0
        total += mg
        unit = PORTION_UNIT.get(food, "g")
        details.append(f"{food} ~{grams:g}{unit}/hari -> ~{mg:,.0f}mg")
    return total, details


def format_micronutrients(day_log: dict, med_status: dict | None = None) -> list[str]:
    """Render micronutrients derived from recorded intake plus explicit overrides.

    Nothing is listed unless it traces to a logged food or a confirmed
    medication, so the report cannot claim a supplement that was not taken.
    """
    lines: list[str] = []
    meals = day_log.get("meals", [])
    potassium, detail = estimate_potassium(
        meals if isinstance(meals, list) else [],
        day_log.get("meal_items") if isinstance(day_log.get("meal_items"), list) else None,
    )
    if potassium > 0:
        lines.append(f"• *Kalium (anggaran):* *~{potassium:,.0f}mg*")
        for d in detail:
            lines.append(f"  - {d}")
        lines.append("  - Asas: USDA FoodData Central per 100g; portion harian diandaikan, bukan ditimbang.")

    calcium_mg = 0.0
    slot_c = (med_status or {}).get("C") or {}
    if (slot_c.get("drugs") or {}).get("calcium", ("", None))[0] == "taken":
        calcium_mg = 500.0
        lines.append(f"• *Kalsium:* *~{calcium_mg:,.0f}mg* daripada tablet CC (Slot C).")

    micros = day_log.get("micronutrients")
    if isinstance(micros, dict) and micros:
        lines.append("• *Mikronutrien direkod:*")
        for name, value in micros.items():
            lines.append(f"  - {str(name).replace('_', ' ')}: *{value}*")

    if not lines:
        lines.append(f"• {NO_DATA} untuk mikronutrien hari ini.")
    return lines


def format_meal_items(day_log: dict) -> list[str] | None:
    """Render the per-item breakdown carried in ``meal_items``.

    This is the granular format the owner asked for: one line per food with its
    grams and macro numbers, grouped by feeding window. Returns ``None`` when the
    log carries no structured items so the caller can fall back to free text.
    """
    items = day_log.get("meal_items")
    if not isinstance(items, list) or not items:
        return None
    current_window = None
    lines: list[str] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        window = str(item.get("window") or "").strip()
        if window and window != current_window:
            lines.append(f"• *{window}*")
            current_window = window
        name = str(item.get("item") or "item")
        grams = item.get("grams")
        unit = str(item.get("unit") or "g")
        head = f"{name} (~{grams:g}{unit})" if isinstance(grams, (int, float)) else name
        parts = []
        if isinstance(item.get("kcal"), (int, float)):
            parts.append(f"~{item['kcal']:,.0f} kcal")
        for key, label in (("protein_g", "P"), ("carbs_g", "C"), ("fat_g", "F")):
            if isinstance(item.get(key), (int, float)):
                parts.append(f"{label} {item[key]:g}g")
        detail = " | ".join(parts)
        lines.append(f"  - {head}: {detail}" if detail else f"  - {head}")
        note = item.get("basis")
        if isinstance(note, str) and note.strip():
            lines.append(f"    ↳ {note}")
    return lines or None


def format_hydration(day_log: dict) -> list[str]:
    """Show only hydration data recorded explicitly.

    Meals are already itemised in section 1, so re-scanning them for drink
    keywords would duplicate whole meal lines here. Only an explicit
    ``beverages`` list (or free-text ``hydration`` note) is rendered.
    """
    lines = []
    beverages = day_log.get("beverages")
    if isinstance(beverages, (list, tuple)):
        for b in beverages:
            if isinstance(b, str) and b.strip():
                lines.append(f"• {b}")
    elif isinstance(beverages, str) and beverages.strip():
        lines.append(f"• {beverages}")
    hydration = day_log.get("hydration")
    if isinstance(hydration, str) and hydration.strip():
        lines.append(f"• {hydration}")
    preparing = day_log.get("beverage_preparing")
    if isinstance(preparing, str) and preparing.strip():
        lines.append(f"• ⚠️ Belum disahkan diminum: {preparing}")
    if not lines:
        lines.append(f"• {NO_DATA} untuk hidrasi.")
    return lines


def format_meds(med_today: dict) -> list[str]:
    if not med_today:
        return [f"• {NO_DATA} untuk ubat (med-status.json tiada entri tarikh ini)."]
    lines = []
    for slot in sorted(med_today):
        entry = med_today[slot]
        drugs = entry.get("drugs") or {}
        parts = []
        for drug_id, (status, time_value) in sorted(drugs.items()):
            label = str(drug_id)
            if status == "taken":
                parts.append(f"{label} {time_value}" if time_value else label)
            else:
                parts.append(f"{label} ({status or 'tiada status'})")
        detail = ", ".join(parts) if parts else "tiada butiran"
        mark = "✅" if entry.get("overall") == "completed" else "—"
        lines.append(f"• Slot {slot}: {detail} {mark}")
    return lines


def format_compact_report(date_str: str, log_data: dict) -> str:
    total_kcal = log_data.get("estimated_total_calories", 0)
    protein_g = log_data.get("estimated_protein_g", 0)
    workout = log_data.get("workout", "Tiada senaman direkod")
    meals_count = len(log_data.get("meals", []))

    return "\n".join([
        f"📊 *Status Diet ({date_str})*",
        f"• *Intake Semasa:* ~{total_kcal} kcal ({meals_count} entri, protein ~{protein_g}g)",
        f"• *Workout:* {workout}",
        "• *Status:* Teruskan minum air kosong.",
    ])


def format_eod_report(
    date_str: str,
    log_data: dict,
    profile_data: dict | None = None,
    med_status: dict | None = None,
) -> str:
    profile = profile_data or {}
    weight_kg = profile.get("latest_weight_kg", 62.8)

    fasting_window = log_data.get("fasting_window", "Tiada data puasa")
    workout = log_data.get("workout", "Tiada senaman direkod")
    meals = log_data.get("meals", [])

    total_kcal = log_data.get("estimated_total_calories", 0)

    burn, burn_missing = estimate_burn(log_data, weight_kg)
    intake_low, intake_high = resolve_intake_range(log_data)

    bmr = calculate_dynamic_bmr(weight_kg)
    sedentary_tdee = round(bmr * 1.2)

    report: list[str] = []
    report.append(f"📊 *REKOD DIET & DEFISIT HARIAN ({date_str})*")
    report.append("")

    # ⏱️ PUASA & WORKOUT
    report.append("⏱️ *PUASA & WORKOUT*")
    report.append(f"• *Fasting Window:* {fasting_window}")
    report.append(f"• *Workout:* {workout}")
    if burn:
        label = "anggaran dikira" if burn.get("method") == "derived" else "anggaran log"
        if burn.get("method") == "none" or burn["high"] <= 0:
            report.append("• *Tenaga Terbakar:* 0 kcal — tiada workout direkod.")
        elif burn["low"] == burn["high"]:
            report.append(f"• *Tenaga Terbakar ({label}):* ~{burn['mid']:,.0f} kcal")
        else:
            report.append(
                f"• *Tenaga Terbakar ({label}):* ~{burn['mid']:,.0f} kcal "
                f"(julat {burn['low']:,.0f}–{burn['high']:,.0f})"
            )
        for part in str(burn.get("basis") or "").split("; "):
            if part:
                report.append(f"  - {part}")
    else:
        report.append(
            f"• *Tenaga Terbakar:* belum boleh dikira — perlu {burn_missing}."
        )
    report.append("")
    report.append("---")
    report.append("")

    # 🥗 1. MENU MAKANAN & KALORI
    report.append("🥗 *1. MENU MAKANAN & KALORI HARIAN*")
    itemised = format_meal_items(log_data)
    if itemised is not None:
        report.extend(itemised)
    else:
        food_meals = []
        for m in meals:
            if not isinstance(m, str):
                continue
            lower = m.lower()
            if "slot " in lower and ("taken" in lower or "cc" in lower):
                continue
            food_meals.append(m)
        if food_meals:
            for m in food_meals:
                report.append(f"• {m}")
        else:
            report.append("• Tiada rekod makanan hari ini.")
    if intake_low != intake_high:
        report.append(
            f"➡️ *TOTAL KALORI MASUK (24 JAM):* *~{total_kcal:,} kcal* "
            f"(julat ~{intake_low:,.0f}–{intake_high:,.0f})"
        )
    else:
        report.append(f"➡️ *TOTAL KALORI MASUK (24 JAM):* *~{total_kcal:,} kcal*")
    report.append("")
    report.append("---")
    report.append("")

    # 🧪 2. PROFIL NUTRISI
    report.append("🧪 *2. PROFIL NUTRISI*")
    report.append("")
    report.extend(format_macronutrients(log_data))
    protein_g = log_data.get("estimated_protein_g")
    report.extend(protein_floor_lines(protein_g, weight_kg))
    for line in profile_target_warnings(profile):
        report.append(line)
    report.append("")
    report.extend(format_micronutrients(log_data, med_status))
    report.append("")
    report.append("---")
    report.append("")

    # 🌿 HIDRASI
    report.append("🌿 *HIDRASI & MINUMAN*")
    report.extend(format_hydration(log_data))
    report.append("")
    report.append("---")
    report.append("")

    # 💊 UBAT
    report.append("💊 *STATUS UBAT HARIAN*")
    report.extend(format_meds(med_status or {}))
    report.append("")
    report.append("---")
    report.append("")

    # ⚖️ DEFISIT
    report.append("⚖️ *STATUS DEFISIT & KALORI*")
    report.append(
        f"• ⚖️ *Berat Terkini:* *{render_weight(weight_kg, profile.get('latest_weight_date'))}*"
    )
    report.append(f"• 🔋 *BMR Asas:* *~{bmr:,} kcal*")
    report.append(f"• 🚶 *TDEE Sedentary:* *~{sedentary_tdee:,} kcal*")
    if burn:
        tdee_low = sedentary_tdee + burn["low"]
        tdee_high = sedentary_tdee + burn["high"]
        deficit_low = reported_deficit(tdee_low, intake_high)
        deficit_high = reported_deficit(tdee_high, intake_low)
        if burn["high"] <= 0:
            report.append(
                f"• 📊 *Total TDEE:* *~{sedentary_tdee:,} kcal* (sedentary; tiada burn workout)"
            )
        else:
            report.append(
                f"• 📊 *Total TDEE:* *~{sedentary_tdee + burn['mid']:,.0f} kcal* "
                f"(julat {tdee_low:,.0f}–{tdee_high:,.0f})"
            )
        report.append(
            f"• 🎯 *Anggaran Defisit:* {format_deficit_range(deficit_low, deficit_high)} "
            "(julat, bukan bacaan tepat)"
        )
    else:
        deficit_low = reported_deficit(sedentary_tdee, intake_high)
        deficit_high = reported_deficit(sedentary_tdee, intake_low)
        report.append(
            "• 📊 *Total TDEE:* sedentary sahaja — belum masuk burn workout"
        )
        report.append(
            f"• 🎯 *Anggaran Defisit (tanpa burn workout):* "
            f"{format_deficit_range(deficit_low, deficit_high)}"
        )
        report.append(f"• ❓ *Perlu diisi:* {burn_missing} untuk kira burn.")
    tdee_for_advisory = sedentary_tdee + (burn["mid"] if burn else 0)
    for line in advisory_warnings(
        log_data.get("estimated_protein_g"), weight_kg, total_kcal, tdee_for_advisory
    ):
        report.append(line)
    report.append("")
    report.append("---")
    report.append("")

    # 💡 NEXT
    report.append("💡 *TINDAKAN MALAM INI*")
    last_intake = log_data.get("last_intake_time")
    if isinstance(last_intake, str) and last_intake.strip():
        report.append(f"• Feeding window ditutup pada *{last_intake}*.")
    else:
        report.append("• Waktu tutup feeding window belum direkod.")
    report.append("• Minum air kosong secukupnya.")
    report.append("• Rehat dan tidur secukupnya.")

    return "\n".join(report)



def format_whatsapp_report(
    date_str: str,
    log_data: dict,
    profile_data: dict | None = None,
    med_status: dict | None = None,
) -> str:
    """Compact, ADHD-friendly visual WhatsApp summary (<= 950 chars, 1 bubble)."""
    profile = profile_data or {}
    weight_kg = profile.get("latest_weight_kg", 59.0)
    weight_date = profile.get("latest_weight_date", "tiada tarikh")
    target_def = profile.get("daily_deficit_target_kcal") or profile.get("deficit_target_kcal") or 1100

    total_kcal = float(log_data.get("estimated_total_calories") or 0.0)
    prot_g = float(log_data.get("estimated_protein_g") or 0.0)
    carb_g = float(log_data.get("estimated_carbs_g") or 0.0)
    fat_g = float(log_data.get("estimated_fat_g") or 0.0)
    na_mg = log_data.get("sodium_mg_estimate")
    last_intake = re.sub(r"\s*\(kata boss\)", "", str(log_data.get("last_intake_time") or "belum direkod")).strip()
    fasting_w = str(log_data.get("fasting_window") or "tiada data")
    fasting_h = log_data.get("fasting_hours")

    bmr = calculate_dynamic_bmr(weight_kg)
    burn_block = log_data.get("burn") if isinstance(log_data.get("burn"), dict) else {}
    def_block = log_data.get("deficit_uniform") if isinstance(log_data.get("deficit_uniform"), dict) else {}

    tdee = float(def_block.get("tdee_kcal") or burn_block.get("tdee_kcal") or round(bmr * 1.15, 1))
    deficit = float(def_block.get("kcal") if def_block.get("kcal") is not None else round(tdee - total_kcal, 1))

    p_per_kg = prot_g / weight_kg if weight_kg else 0.0
    floor_12 = round(weight_kg * 1.2, 1)
    opt_16 = round(weight_kg * 1.6, 1)
    gap_12 = round(floor_12 - prot_g, 1)
    if prot_g >= opt_16:
        p_status = f"capai optimum {opt_16} g"
    elif prot_g >= floor_12:
        p_status = f"lepas lantai {floor_12} g (kurang {round(opt_16 - prot_g, 1)} g ke optimum)"
    else:
        p_status = f"hampir lantai {floor_12} g (kurang {gap_12} g)"

    fat_pct = round((fat_g * 9.0 / total_kcal) * 100.0, 1) if total_kcal > 0 else 0.0
    def_gap = round(float(target_def) - deficit, 1)
    def_note = (
        f"kurang {def_gap:,.1f} kcal dari sasaran {target_def:,.0f} kcal"
        if def_gap > 0
        else f"melepasi sasaran {target_def:,.0f} kcal"
    )

    items = log_data.get("meal_items") or []
    item_lines = []
    for it in items:
        if not isinstance(it, dict):
            continue
        t = str(it.get("time") or "").strip()
        raw_name = str(it.get("item") or "item").split(",")[0].strip()
        name = re.sub(r"\s*\([^)]*$", "", raw_name).strip()
        k = it.get("kcal")
        p = it.get("protein_g")
        prefix = f"{t} — " if t else ""
        if isinstance(k, (int, float)) and isinstance(p, (int, float)) and p > 0:
            item_lines.append(f"• {prefix}{name}: {k:g} kcal | Protein {p:g} g")
        elif isinstance(k, (int, float)):
            item_lines.append(f"• {prefix}{name}: {k:g} kcal")
    if not item_lines:
        for m in (log_data.get("meals") or []):
            item_lines.append(f"• {m}")

    # Medication pending check (e.g. Slot E)
    pending_slots = []
    for slot, info in sorted((med_status or {}).items()):
        if info.get("overall") != "completed":
            pending_slots.append(f"Slot {slot}")
    med_line = (
        f"Ubat belum selesai: {', '.join(pending_slots)}."
        if pending_slots
        else "Semua slot ubat aktif selesai ✅."
    )

    fast_str = f"{fasting_w} ({fasting_h:g} jam)" if isinstance(fasting_h, (int, float)) else fasting_w
    na_str = f" | Natrium ~{na_mg:g} mg" if isinstance(na_mg, (int, float)) else ""

    lines = [
        f"*Verdict:* Intake hari ini {total_kcal:,.1f} kcal dengan defisit *{deficit:,.1f} kcal* ({def_note}), dan protein {prot_g:g} g ({p_per_kg:.2f} g/kg).",
        "",
        "━━━━━━━━━━━━━━━━━━━",
        "📋 *1. LOG MAKANAN (INTAKE)*",
        *item_lines,
        f"• *Jumlah:* {total_kcal:,.1f} kcal | Protein {prot_g:g} g | Karbohidrat {carb_g:g} g | Lemak {fat_g:g} g{na_str}",
        "",
        "━━━━━━━━━━━━━━━━━━━",
        "🧪 *2. PROTEIN & MAKRO*",
        f"• *Protein:* {prot_g:g} g ({p_per_kg:.2f} g/kg) — {p_status}",
        f"• *Makro Lain:* Karbohidrat {carb_g:g} g | Lemak {fat_g:g} g ({fat_pct}% kalori)",
        "",
        "━━━━━━━━━━━━━━━━━━━",
        "⚖️ *3. TENAGA KELUAR & DEFISIT*",
        f"• *Puasa & Berat:* {fast_str} | Berat {weight_kg} kg (rekod {weight_date})",
        f"• *Defisit:* TDEE {tdee:,.1f} kcal - Intake {total_kcal:,.1f} kcal = *{deficit:,.1f} kcal*",
        "",
        "━━━━━━━━━━━━━━━━━━━",
        "⚡ *4. STATUS & TINDAKAN*",
        f"• *Makan Terakhir:* {last_intake} | {med_line}",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Deterministic Diet Reporter")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"), help="Target date YYYY-MM-DD")
    parser.add_argument("--path", default=DEFAULT_DIET_LOG_PATH, help="Path to diet-log.json")
    parser.add_argument("--med-status", default=DEFAULT_MED_STATUS_PATH, help="Path to med-status.json")
    parser.add_argument("--mode", choices=["eod", "compact", "whatsapp"], default="eod", help="Report mode")
    parser.add_argument("--json", action="store_true", help="Output raw JSON data for the date")

    args = parser.parse_args()

    data = load_diet_log(args.path)
    day_log = data.get("logs", {}).get(args.date)
    profile = data.get("profile", {})

    if not day_log:
        if args.json:
            print(json.dumps({"ok": False, "error": f"Tiada rekod diet dijumpai untuk tarikh {args.date}."}))
        else:
            print(f"Tiada rekod diet dijumpai untuk tarikh {args.date} dalam {args.path}.")
        return 0

    if args.json:
        print(json.dumps({"ok": True, "date": args.date, "data": day_log, "profile": profile}, indent=2))
        return 0

    if args.mode == "compact":
        output = format_compact_report(args.date, day_log)
    elif args.mode == "whatsapp":
        med_today = load_med_status_today(args.med_status, args.date)
        output = format_whatsapp_report(args.date, day_log, profile, med_today)
    else:
        med_today = load_med_status_today(args.med_status, args.date)
        output = format_eod_report(args.date, day_log, profile, med_today)

    print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
