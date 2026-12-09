# Industrial Diesel & Gas Generator Engineering Reference (`kW/kVA`, BSFC Fuel Burn & ISO 8528-1 Derating)

🌐 **Language / Язык:** **English** | [🇷🇺 Русский (`README.ru.md`)](./README.ru.md)

Open engineering formulas, auditable sizing scripts, global 50/60 Hz grid tables, and an EPC load-list CSV template maintained by the engineering team at **Chongqing Zhongsheng Power Generation Equipment Co., Ltd. ([CNV POWER](https://www.cnvpower.com/))**, with local West Africa operations via **POLKINS GENERATOR SET NIGERIA LIMITED** (Ogere, Ogun State, Nigeria).

> **Interactive Online Calculators & Technical Databases**
> - [100–2500 kVA Diesel Generator Fuel Consumption Chart & Calculator](https://www.cnvpower.com/guides/diesel-generator-fuel-consumption-chart/)
> - [ISO 8528-1 Altitude & High-Temperature Derating Calculator](https://www.cnvpower.com/guides/generator-altitude-temperature-derating/)
> - [9-Brand Verified Diesel Generator Catalog (448 Configurations)](https://www.cnvpower.com/products/diesel-catalog/)
> - [2026 Yuchai 50/60 Hz Engine Specs (88 Models) & 1,494 Genuine Parts Lookup](https://www.cnvpower.com/yuchai-technical-center/)
> - [Quality Control, ISO 8528 FAT Load-Bank Testing & Export Compliance](https://www.cnvpower.com/quality-certifications.html)

---

## 1. Fundamental Electrical Rating Equations (ISO 8528-1)

Always distinguish **real electrical power (`kW`)**, **apparent power (`kVA`)**, and **engine flywheel mechanical power (`kWm`)**:

```text
Electrical Power (kW)  = Apparent Power (kVA) × Power Factor (PF)
Apparent Power (kVA)   = Electrical Power (kW) / Power Factor (PF)
```

- For standard three-phase industrial generator sets rated at **`PF = 0.8`**:
  - `500 kVA × 0.8 = 400 kW`
  - `625 kVA × 0.8 = 500 kW`
  - `1,250 kVA × 0.8 = 1,000 kW`
- **Duty rating boundaries (`ISO 8528-1`)**:
  - **PRP (Prime Power)**: Unlimited annual hours under variable load (typically ≤ 70% average over 24 h), with 10% overload capability for 1 hour in every 12 hours.
  - **COP (Continuous Power)**: Constant baseload operation for unlimited annual hours at 100% rated output (no overload allowance).
  - **ESP (Emergency Standby Power)**: Utility-failure backup only (limited annual operating hours; no overload allowance).

---

## 2. Auditable Diesel Fuel Consumption Physics (`BSFC → L/h`)

Instead of relying on unverified rules of thumb, calculate hourly diesel burn directly from the engine manufacturer's Brake Specific Fuel Consumption (**BSFC**, `g/kW·h`), diesel density (`ρ ≈ 0.84 kg/L` at 15 °C), and net generator efficiency (`η ≈ 0.90–0.94`):

```text
Electrical Load (kW)       = Rated Prime kW × Load Factor
Required Engine Power (kWm)= Electrical Load (kW) / Alternator & Fan Efficiency (η)
Hourly Fuel Burn (L/h)     = (Required Engine Power × BSFC) / (1000 × Diesel Density)
```

### Low-Load Wet-Stacking Guardrail
Running a turbocharged industrial diesel generator continuously below **30–40% load** lowers cylinder combustion temperatures, increases specific fuel consumption, and accelerates unburned fuel / carbon buildup (**wet stacking**). For sites with wide day/night load swings (hotels, estates, factories, mines), consider [multi-unit N+1 generator paralleling](https://www.cnvpower.com/solutions/generator-paralleling-system.html) with load-dependent start/stop.

See full model-backed BSFC tables across 13 power bands (100–2500 kVA):
👉 **[Diesel Generator Fuel Consumption Chart (100–2500 kVA)](https://www.cnvpower.com/guides/diesel-generator-fuel-consumption-chart/)**

---

## 3. ISO 8528-1 Site Altitude & Ambient Temperature Derating

Standard generator nameplate ratings assume **ISO 8528-1 reference conditions**:
- Barometric pressure: `100 kPa` (~`100 m` elevation; many turbocharged industrial ratings hold flat up to `1,000 m`)
- Ambient inlet air temperature: `25 °C` (many industrial engine ratings publish full output up to `40 °C`)
- Relative humidity: `30%`

Above the engine's non-derating threshold (`h₀`, `T₀`), apply manufacturer-specified derating slopes (typical screening basis prior to engine-specific datasheet confirmation):

```text
Altitude Loss (%)   = max(0, (Site_Altitude_m - 1000) / 500) × Altitude_Slope_Pct_Per_500m
Temp Loss (%)       = max(0, (Site_Ambient_C  - 40)   / 5)   × Temp_Slope_Pct_Per_5C
Site Derate Factor  = 1 - (Altitude Loss + Temp Loss) / 100
Available Site kW   = Nameplate Rated kW × Site Derate Factor
Required Nameplate  = Target Site Load kW / Site Derate Factor
```

Run an instant check online:
👉 **[Altitude & High-Temperature Derating Calculator](https://www.cnvpower.com/guides/generator-altitude-temperature-derating/)**

---

## 4. Repository Contents & Quickstart CLI

| File | Description |
|---|---|
| `tools/generator_sizing_calc.py` | Zero-dependency Python 3 CLI & library for kVA/kW conversion, BSFC→L/h fuel burn, and altitude/ambient derating |
| `templates/industrial-generator-load-list.csv` | Structured B2B/EPC load schedule template (running kW, PF, DOL/Soft-Starter/VFD starting surge, duty) |
| `data/global-voltage-frequency-reference.json` | Machine-readable 50 Hz / 60 Hz LV & MV industrial grid reference across major export regions |
| `README.ru.md` | Полная русскоязычная версия инженерного справочника: расчет расхода топлива ДГУ (BSFC), северное контейнерное исполнение для России и СНГ, газопоршневые станции (ГПУ) |
| `LICENSE` | MIT Open-Source License |

### Quickstart (Python 3.8+, Zero External Dependencies)

```bash
# 1. Estimate 500 kVA (400 kW) prime diesel fuel burn at 75% load (BSFC 205 g/kW·h)
python tools/generator_sizing_calc.py fuel --rated-kw 400 --load-pct 75 --bsfc 205 --hours-per-day 12

# 2. Calculate site derating for an 800 kW nameplate unit at 1,500 m elevation and 45 °C ambient
python tools/generator_sizing_calc.py derate --rated-kw 800 --altitude-m 1500 --ambient-c 45

# 3. Convert 625 kVA at 0.8 PF to electrical kW
python tools/generator_sizing_calc.py convert --value 625 --unit kva --pf 0.8

# 4. Run built-in self-tests
python tools/generator_sizing_calc.py test
```

---

## 5. Maintained By

- **China Manufacturing Headquarters**: **Chongqing Zhongsheng Power Generation Equipment Co., Ltd.** ([www.cnvpower.com](https://www.cnvpower.com/)) — R&D, assembly, ISO 8528 25–110% load-bank FAT testing, OEM/ODM customization, and global export supply (`1285224493@qq.com`).
- **Nigeria Local Operations**: **POLKINS GENERATOR SET NIGERIA LIMITED** ([Nigeria Service Hub](https://www.cnvpower.com/nigeria-generator-service.html)) — Off Lagos–Ibadan Expressway, beside AA RANO Trailer Park, before the NNPC Filling Station, Ogere, Ikenne Local Government Area, Ogun State, Nigeria. Local assembly, sales, genuine spare parts, commissioning and after-sales O&M (*West Africa headquarters production base planned to enter operation in 2027*; `polkinspower@gmail.com`).

> **Engineering Notice**: Formulas and screening slopes in this repository are educational engineering references. Final generator sizing, motor-starting voltage dip analysis, acoustic guarantees, and destination compliance must always be confirmed against model-specific factory datasheets and written quotations.
