# 3D CAD Enclosure Model

This directory contains the parametric **CadQuery** (Python / OpenCASCADE kernel) model and dimensional specification for the **Beacon Guard (SmartGuard)** wearable pendant enclosure.

| Isometric View | Exploded Internal Layout |
| :---: | :---: |
| ![Isometric CAD View](../docs/images/fig07_cad_isometric.png) | ![Exploded CAD View](../docs/images/fig08_cad_exploded.png) |

## Orthographic Dimensions

![Dimensioned Orthographic Views](../docs/images/fig09_cad_orthographic_dims.png)

## Design Highlights

- **Two-part clamshell (`54 × 72 × 24 mm`)**: Back case and front lid split at a parting plane `13 mm` from the back face, fastened with four corner screws (`Ø6 mm` bosses with `Ø2.2 mm` pilot holes in the back case; `Ø3.2 mm` clearance holes in the lid).
- **Wearable ergonomics**: `11 mm` vertical corner radius and `3 mm` outer edge fillets with a top lanyard bail (`14 × 8 × 8 mm`, `Ø4.4 mm` hole) for necklace carry.
- **Acoustic & UI cutouts**:
  - `Ø21 mm` front aperture housing the `Ø16 mm` push-button cap with accent ring (`26 mm` total depth including cap).
  - `3 × 3` matrix of `Ø1.2 mm` microphone grille holes positioned in the upper right over the VR3 microphone.
  - `Ø2 mm` status LED window centered above the push button.
  - `9.5 × 3.6 mm` USB-C slot on the bottom edge of the back case for charging and programming.
- **Internal stack**: ESP32 (`NodeMCU-32S`) and Li-Po cell sit side by side on the back case floor, the VR3 module stacks above them, and the NEO-6M GPS sits directly beneath the front lid for sky visibility.

## Usage

Install CadQuery (in a dedicated Python environment):

```bash
pip install cadquery
```

Export STEP and STL files for 3D printing:

```bash
python enclosure.py --export-step --export-stl --outdir ./build
```

For full parameter definitions, see [dimensions.md](dimensions.md).
