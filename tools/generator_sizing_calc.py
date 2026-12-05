#!/usr/bin/env python3
"""
CNV POWER — Open Industrial Generator Sizing, BSFC Fuel Burn & ISO 8528-1 Derating Calculator
Maintained by: Chongqing Zhongsheng Generator Equipment Co., Ltd. (https://www.cnvpower.com/)
License: MIT

Zero-dependency Python 3 CLI and importable module for auditable engineering checks.
"""

import argparse
import json
import sys


def convert_power(value: float, unit: str, pf: float = 0.8) -> dict:
    """Convert between electrical kW and apparent kVA at a specified power factor."""
    if value <= 0:
        raise ValueError("Power value must be positive.")
    if not (0.1 <= pf <= 1.0):
        raise ValueError("Power factor (pf) must be between 0.1 and 1.0.")
    u = unit.strip().lower()
    if u == "kva":
        kva = value
        kw = value * pf
    elif u == "kw":
        kw = value
        kva = value / pf
    else:
        raise ValueError("Unit must be 'kw' or 'kva'.")
    return {
        "input_value": value,
        "input_unit": u.upper(),
        "power_factor": pf,
        "electrical_kw": round(kw, 2),
        "apparent_kva": round(kva, 2),
    }


def estimate_fuel(
    rated_kw: float,
    load_pct: float = 75.0,
    bsfc_g_per_kwh: float = 205.0,
    alternator_eff: float = 0.92,
    diesel_density_kg_per_l: float = 0.84,
    hours_per_day: float = 8.0,
    days_per_month: int = 26,
) -> dict:
    """Estimate hourly, daily and monthly diesel fuel consumption from verified BSFC."""
    if rated_kw <= 0:
        raise ValueError("rated_kw must be positive.")
    if not (10.0 <= load_pct <= 110.0):
        raise ValueError("load_pct must be between 10 and 110.")
    if not (170.0 <= bsfc_g_per_kwh <= 320.0):
        raise ValueError("bsfc_g_per_kwh must be within realistic diesel range (170–320 g/kWh).")
    if not (0.80 <= alternator_eff <= 0.97):
        raise ValueError("alternator_eff must be between 0.80 and 0.97.")
    if not (0.80 <= diesel_density_kg_per_l <= 0.88):
        raise ValueError("diesel_density_kg_per_l must be between 0.80 and 0.88 kg/L.")

    elec_load_kw = rated_kw * (load_pct / 100.0)
    mech_power_kw = elec_load_kw / alternator_eff
    liters_per_hour = (mech_power_kw * bsfc_g_per_kwh) / (1000.0 * diesel_density_kg_per_l)
    liters_per_day = liters_per_hour * hours_per_day
    liters_per_month = liters_per_day * days_per_month

    warning = None
    if load_pct < 40.0:
        warning = (
            "LOW-LOAD WARNING (<40%): Extended operation below 30–40% load risks wet stacking, "
            "carbon buildup and elevated specific fuel burn. Evaluate smaller unit or N+1 paralleling."
        )

    return {
        "rated_prime_kw": round(rated_kw, 2),
        "rated_prime_kva_at_0_8_pf": round(rated_kw / 0.8, 2),
        "load_pct": load_pct,
        "electrical_load_kw": round(elec_load_kw, 2),
        "required_engine_mech_kw": round(mech_power_kw, 2),
        "bsfc_g_per_kwh": bsfc_g_per_kwh,
        "diesel_density_kg_per_l": diesel_density_kg_per_l,
        "liters_per_hour": round(liters_per_hour, 2),
        "liters_per_day": round(liters_per_day, 1),
        "liters_per_month": round(liters_per_month, 1),
        "warning": warning,
        "reference_url": "https://www.cnvpower.com/guides/diesel-generator-fuel-consumption-chart/",
    }


def calculate_derating(
    rated_kw: float,
    altitude_m: float = 0.0,
    ambient_c: float = 40.0,
    alt_threshold_m: float = 1000.0,
    alt_slope_pct_per_500m: float = 4.0,
    temp_threshold_c: float = 40.0,
    temp_slope_pct_per_5c: float = 2.0,
    pf: float = 0.8,
) -> dict:
    """Calculate screening site derating for elevation and high ambient temperature."""
    if rated_kw <= 0:
        raise ValueError("rated_kw must be positive.")
    if not (0.0 <= altitude_m <= 5500.0):
        raise ValueError("altitude_m must be between 0 and 5500 m.")
    if not (-40.0 <= ambient_c <= 65.0):
        raise ValueError("ambient_c must be between -40 and 65 °C.")
    if not (0.1 <= pf <= 1.0):
        raise ValueError("pf must be between 0.1 and 1.0.")

    alt_loss_pct = max(0.0, (altitude_m - alt_threshold_m) / 500.0) * alt_slope_pct_per_500m
    temp_loss_pct = max(0.0, (ambient_c - temp_threshold_c) / 5.0) * temp_slope_pct_per_5c
    total_loss_pct = min(60.0, alt_loss_pct + temp_loss_pct)
    site_factor = max(0.40, 1.0 - total_loss_pct / 100.0)
    site_kw = rated_kw * site_factor
    required_nameplate_kw = rated_kw / site_factor

    return {
        "nameplate_rated_kw": round(rated_kw, 2),
        "altitude_m": altitude_m,
        "ambient_c": ambient_c,
        "altitude_loss_pct": round(alt_loss_pct, 2),
        "temp_loss_pct": round(temp_loss_pct, 2),
        "total_loss_pct": round(total_loss_pct, 2),
        "site_derating_factor": round(site_factor, 4),
        "available_site_kw": round(site_kw, 2),
        "available_site_kva": round(site_kw / pf, 2),
        "required_nameplate_kw_to_deliver_target": round(required_nameplate_kw, 2),
        "required_nameplate_kva_to_deliver_target": round(required_nameplate_kw / pf, 2),
        "reference_url": "https://www.cnvpower.com/guides/generator-altitude-temperature-derating/",
    }


def run_self_tests() -> None:
    c = convert_power(500, "kva", 0.8)
    assert c["electrical_kw"] == 400.0 and c["apparent_kva"] == 500.0

    f = estimate_fuel(rated_kw=400, load_pct=75, bsfc_g_per_kwh=205, hours_per_day=10, days_per_month=25)
    assert f["electrical_load_kw"] == 300.0
    assert 75.0 < f["liters_per_hour"] < 85.0
    assert f["warning"] is None

    low = estimate_fuel(rated_kw=400, load_pct=25)
    assert low["warning"] is not None

    d = calculate_derating(rated_kw=800, altitude_m=1500, ambient_c=45)
    assert d["altitude_loss_pct"] == 4.0
    assert d["temp_loss_pct"] == 2.0
    assert d["total_loss_pct"] == 6.0
    assert abs(d["available_site_kw"] - 752.0) < 0.01

    print(json.dumps({"tests": "PASS", "checked": ["convert_power", "estimate_fuel", "wet_stacking_warning", "calculate_derating"]}, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(description="CNV POWER Open Generator Engineering Calculator")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_conv = sub.add_parser("convert", help="Convert kW <-> kVA")
    p_conv.add_argument("--value", type=float, required=True)
    p_conv.add_argument("--unit", choices=["kw", "kva", "kW", "kVA"], required=True)
    p_conv.add_argument("--pf", type=float, default=0.8)

    p_fuel = sub.add_parser("fuel", help="Estimate diesel fuel burn from BSFC")
    p_fuel.add_argument("--rated-kw", type=float, required=True)
    p_fuel.add_argument("--load-pct", type=float, default=75.0)
    p_fuel.add_argument("--bsfc", type=float, default=205.0)
    p_fuel.add_argument("--eff", type=float, default=0.92)
    p_fuel.add_argument("--density", type=float, default=0.84)
    p_fuel.add_argument("--hours-per-day", type=float, default=8.0)
    p_fuel.add_argument("--days-per-month", type=int, default=26)

    p_der = sub.add_parser("derate", help="Calculate ISO 8528-1 site altitude & ambient derating")
    p_der.add_argument("--rated-kw", type=float, required=True)
    p_der.add_argument("--altitude-m", type=float, default=0.0)
    p_der.add_argument("--ambient-c", type=float, default=40.0)
    p_der.add_argument("--alt-slope", type=float, default=4.0)
    p_der.add_argument("--temp-slope", type=float, default=2.0)
    p_der.add_argument("--pf", type=float, default=0.8)

    sub.add_parser("test", help="Run built-in unit self-tests")

    args = parser.parse_args()
    if args.cmd == "convert":
        print(json.dumps(convert_power(args.value, args.unit, args.pf), indent=2))
    elif args.cmd == "fuel":
        print(json.dumps(estimate_fuel(args.rated_kw, args.load_pct, args.bsfc, args.eff, args.density, args.hours_per_day, args.days_per_month), indent=2))
    elif args.cmd == "derate":
        print(json.dumps(calculate_derating(args.rated_kw, args.altitude_m, args.ambient_c, 1000.0, args.alt_slope, 40.0, args.temp_slope, args.pf), indent=2))
    elif args.cmd == "test":
        run_self_tests()
    return 0


if __name__ == "__main__":
    sys.exit(main())
