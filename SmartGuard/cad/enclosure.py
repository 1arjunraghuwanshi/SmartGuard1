"""Parametric 3D CAD model of the Beacon Guard (SmartGuard) wearable enclosure.

Implements the two-part pendant enclosure (back case + front lid), push-button
cap, accent ring, lanyard bail, microphone grille, LED window, USB-C slot,
screw bosses, and internal module layout envelope blocks using CadQuery.

Usage:
    python enclosure.py --export-step --export-stl --outdir ./build
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class EnclosureConfig:
    """Dimensional specification of the Beacon Guard enclosure (units: mm)."""

    # Outer shell
    width: float = 54.0
    height: float = 72.0
    depth: float = 24.0
    wall_thickness: float = 2.5
    corner_radius: float = 11.0
    edge_fillet: float = 3.0
    parting_z: float = 13.0  # Measured from back face (z=0)

    # Push button & trim ring (below center on front lid)
    button_y_offset: float = -8.0
    button_aperture_dia: float = 21.0
    button_cap_dia: float = 16.0
    button_cap_protrusion: float = 2.0  # Total depth = 24 + 2 = 26 mm
    button_ring_od: float = 20.6
    button_ring_id: float = 17.6

    # Status LED window (above push button)
    led_y_offset: float = 8.0
    led_dia: float = 2.0

    # Microphone grille (3x3 array, upper right of front lid)
    mic_center_x: float = 14.0
    mic_center_y: float = 18.0
    mic_hole_dia: float = 1.2
    mic_pitch: float = 2.8
    mic_grid_count: int = 3

    # USB-C slot (bottom edge of back case)
    usbc_width: float = 9.5
    usbc_height: float = 3.6
    usbc_z_center: float = 6.5

    # Lanyard bail (top edge of back case)
    bail_width: float = 14.0
    bail_height: float = 8.0
    bail_depth: float = 8.0
    bail_hole_dia: float = 4.4

    # Corner screw bosses & lid clearance holes
    boss_inset_x: float = 19.0
    boss_inset_y: float = 28.0
    boss_od: float = 6.0
    boss_pilot_dia: float = 2.2
    lid_hole_dia: float = 3.2


def build_enclosure(cfg: EnclosureConfig = EnclosureConfig()):
    """Build back case, front lid, button cap, trim ring, and internal layout."""
    import cadquery as cq

    def rounded_rect_prism(w: float, h: float, d: float, r: float) -> cq.Workplane:
        return (
            cq.Workplane("XY")
            .rect(w, h)
            .extrude(d)
            .edges("|Z")
            .fillet(r)
        )

    outer = rounded_rect_prism(cfg.width, cfg.height, cfg.depth, cfg.corner_radius)
    outer = outer.edges(">Z or <Z").fillet(cfg.edge_fillet)

    inner_w = cfg.width - 2 * cfg.wall_thickness
    inner_h = cfg.height - 2 * cfg.wall_thickness
    inner_d = cfg.depth - 2 * cfg.wall_thickness
    inner_r = max(1.0, cfg.corner_radius - cfg.wall_thickness)

    cavity = (
        rounded_rect_prism(inner_w, inner_h, inner_d, inner_r)
        .translate((0, 0, cfg.wall_thickness))
    )
    shell = outer.cut(cavity)

    # Split at parting plane z = cfg.parting_z
    back_cutter = (
        cq.Workplane("XY")
        .workplane(offset=cfg.parting_z)
        .rect(cfg.width + 20, cfg.height + 20)
        .extrude(cfg.depth)
    )
    front_cutter = (
        cq.Workplane("XY")
        .rect(cfg.width + 20, cfg.height + 20)
        .extrude(cfg.parting_z)
    )

    back_case = shell.cut(back_cutter)
    front_lid = shell.cut(front_cutter)

    # Add lanyard bail on top edge (+Y) centered on back case
    bail = (
        cq.Workplane("XY")
        .rect(cfg.bail_width, cfg.bail_height)
        .extrude(cfg.bail_depth)
        .translate((0, cfg.height / 2 + cfg.bail_height / 2 - 1.0, cfg.parting_z / 2 - cfg.bail_depth / 2))
    )
    bail_hole = (
        cq.Workplane("XZ")
        .circle(cfg.bail_hole_dia / 2)
        .extrude(cfg.bail_height + 4)
        .translate((0, cfg.height / 2 + cfg.bail_height / 2, cfg.parting_z / 2))
    )
    bail_side_hole = (
        cq.Workplane("YZ")
        .circle(cfg.bail_hole_dia / 2)
        .extrude(cfg.bail_width + 4)
        .translate((-cfg.bail_width / 2 - 2, cfg.height / 2 + cfg.bail_height / 2, cfg.parting_z / 2))
    )
    back_case = back_case.union(bail).cut(bail_hole).cut(bail_side_hole)

    # Add USB-C slot on bottom edge (-Y) of back case
    usbc_slot = (
        cq.Workplane("XZ")
        .rect(cfg.usbc_width, cfg.usbc_height)
        .extrude(cfg.wall_thickness * 3)
        .translate((0, -cfg.height / 2 + cfg.wall_thickness, cfg.usbc_z_center))
    )
    back_case = back_case.cut(usbc_slot)

    # Screw coordinates
    boss_pts = [
        (-cfg.boss_inset_x, -cfg.boss_inset_y),
        (cfg.boss_inset_x, -cfg.boss_inset_y),
        (-cfg.boss_inset_x, cfg.boss_inset_y),
        (cfg.boss_inset_x, cfg.boss_inset_y),
    ]
    boss_height = cfg.parting_z - cfg.wall_thickness
    for bx, by in boss_pts:
        boss = (
            cq.Workplane("XY")
            .workplane(offset=cfg.wall_thickness)
            .center(bx, by)
            .circle(cfg.boss_od / 2)
            .extrude(boss_height)
        )
        pilot = (
            cq.Workplane("XY")
            .workplane(offset=cfg.wall_thickness + 1.0)
            .center(bx, by)
            .circle(cfg.boss_pilot_dia / 2)
            .extrude(boss_height)
        )
        back_case = back_case.union(boss).cut(pilot)

        lid_hole = (
            cq.Workplane("XY")
            .workplane(offset=cfg.parting_z)
            .center(bx, by)
            .circle(cfg.lid_hole_dia / 2)
            .extrude(cfg.depth - cfg.parting_z + 2.0)
        )
        front_lid = front_lid.cut(lid_hole)

    # Front lid cutouts: button aperture, status LED, 3x3 mic grille
    btn_cutout = (
        cq.Workplane("XY")
        .workplane(offset=cfg.parting_z)
        .center(0, cfg.button_y_offset)
        .circle(cfg.button_aperture_dia / 2)
        .extrude(cfg.depth - cfg.parting_z + 2.0)
    )
    led_cutout = (
        cq.Workplane("XY")
        .workplane(offset=cfg.parting_z)
        .center(0, cfg.led_y_offset)
        .circle(cfg.led_dia / 2)
        .extrude(cfg.depth - cfg.parting_z + 2.0)
    )
    front_lid = front_lid.cut(btn_cutout).cut(led_cutout)

    half = (cfg.mic_grid_count - 1) / 2.0
    for ix in range(cfg.mic_grid_count):
        for iy in range(cfg.mic_grid_count):
            mx = cfg.mic_center_x + (ix - half) * cfg.mic_pitch
            my = cfg.mic_center_y + (iy - half) * cfg.mic_pitch
            mic_hole = (
                cq.Workplane("XY")
                .workplane(offset=cfg.parting_z)
                .center(mx, my)
                .circle(cfg.mic_hole_dia / 2)
                .extrude(cfg.depth - cfg.parting_z + 2.0)
            )
            front_lid = front_lid.cut(mic_hole)

    # Push-button cap and trim ring
    cap_base_z = cfg.depth - cfg.wall_thickness - 2.0
    cap_height = cfg.wall_thickness + 2.0 + cfg.button_cap_protrusion
    button_cap = (
        cq.Workplane("XY")
        .workplane(offset=cap_base_z)
        .center(0, cfg.button_y_offset)
        .circle(cfg.button_cap_dia / 2)
        .extrude(cap_height)
        .edges(">Z")
        .fillet(1.0)
    )
    trim_ring = (
        cq.Workplane("XY")
        .workplane(offset=cfg.depth - cfg.wall_thickness)
        .center(0, cfg.button_y_offset)
        .circle(cfg.button_ring_od / 2)
        .circle(cfg.button_ring_id / 2)
        .extrude(cfg.wall_thickness + 0.8)
    )

    # Simplified internal component envelope blocks (Section 3.9.2 / Figure 8)
    esp32_block = cq.Workplane("XY").box(26.0, 50.0, 7.0).translate((-10.0, 0.0, 6.5))
    lipo_block = cq.Workplane("XY").box(18.0, 42.0, 6.0).translate((13.0, 0.0, 6.0))
    vr3_block = cq.Workplane("XY").box(31.0, 50.0, 5.0).translate((0.0, 2.0, 13.0))
    gps_block = cq.Workplane("XY").box(25.0, 25.0, 4.0).translate((0.0, 14.0, 18.5))

    return {
        "back_case": back_case,
        "front_lid": front_lid,
        "button_cap": button_cap,
        "trim_ring": trim_ring,
        "internal_esp32": esp32_block,
        "internal_lipo": lipo_block,
        "internal_vr3": vr3_block,
        "internal_gps": gps_block,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Beacon Guard CAD parts.")
    parser.add_argument("--outdir", type=Path, default=Path("build"), help="Output directory")
    parser.add_argument("--export-step", action="store_true", help="Export STEP files")
    parser.add_argument("--export-stl", action="store_true", help="Export STL files")
    args = parser.parse_args()

    if not args.export_step and not args.export_stl:
        args.export_step = True
        args.export_stl = True

    import cadquery as cq

    parts = build_enclosure()
    args.outdir.mkdir(parents=True, exist_ok=True)

    printable_names = ("back_case", "front_lid", "button_cap", "trim_ring")
    for name in printable_names:
        solid = parts[name]
        if args.export_step:
            cq.exporters.export(solid, str(args.outdir / f"{name}.step"))
        if args.export_stl:
            cq.exporters.export(solid, str(args.outdir / f"{name}.stl"))

    assembly = cq.Assembly()
    for name, solid in parts.items():
        assembly.add(solid, name=name)
    if args.export_step:
        assembly.save(str(args.outdir / "beacon_guard_assembly.step"))


if __name__ == "__main__":
    main()
