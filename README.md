# STL Models

A collection of 3D printable STL models.

## Minisforum UM773 Lite Vertical Stand

![Stand](minisforum-um773-lite-stand.stl)

A vertical cradle stand designed for the Minisforum UM773 Lite mini PC (127×128×47mm chassis — also fits UM690, UM780, UM790 and other models sharing the same form factor).

### Design Features

- **Cradle-style** — PC sits vertically in a slot (48.5mm wide, 1.5mm tolerance)
- **Ventilation slots** — 3 vent openings on each side wall with structural posts for airflow
- **Raised ribs** on the base — lifts PC 3mm for bottom airflow
- **Front & back lips** — prevents the PC sliding out
- **Wide stable base** — 76.5×138mm footprint for stability
- **No supports needed** — prints flat, base down

### Dimensions

| Parameter | Value |
|-----------|-------|
| PC slot width | 48.5mm |
| Base size | 76.5 × 138.0 × 5.0mm |
| Cradle height | 40mm |
| Grip depth | 60mm |
| Total height | 45mm |
| Wall thickness | 4mm |

### Print Settings

- **Layer height:** 0.2mm
- **Nozzle:** 0.4mm or 0.6mm
- **Infill:** 20%
- **Supports:** None required
- **Material:** PLA (or PETG for extra rigidity)
- **Orientation:** Flat, base down

### Compatibility

Designed for the Minisforum UM773 Lite but should fit any Minisforum mini PC with the 127×128×47mm chassis:
- UM773 / UM773 Lite
- UM690 / UM690S
- UM780 / UM790
- Other UM-series with identical dimensions

### Source

The model was generated programmatically using Python and `numpy-stl`. The source script is included as [`minisforum-um773-stand.py`](minisforum-um773-stand.py) for easy modification.
