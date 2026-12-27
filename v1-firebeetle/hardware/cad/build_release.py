"""Exports every printable part of the release into ../stl.

    pip install manifold3d trimesh numpy
    python build_release.py
"""
import os
import tank_base as P
import tank_v4 as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "stl")
os.makedirs(OUT, exist_ok=True)
P.OUT = OUT


def flat(m):
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


def plate(part, n, dx, cols=4, dy=None):
    dy = dy or dx
    m = None
    for i in range(n):
        p = part.translate([(i % cols) * dx, (i // cols) * dy, 0])
        m = p if m is None else m + p
    return m


def eye_lens(plug_r):
    """Clear lens: 7.2 mm face, plug presses into a 5.2 mm hole."""
    c = P.cyl_z
    face = c(3.6, 0, 1.2, 0, 0, 64) - (c(4, -0.1, 0.5, 0, 0, 64) - c(3.1, -0.2, 0.6, 0, 0, 64))
    face = face + c(3.3, 0, 0.5, 0, 0, 64)
    return face + c(plug_r, 1.19, 3.2, 0, 0, 48)


if __name__ == "__main__":
    save = P.save
    # --- body (black) ---
    save(V.chassis(), "01_chassis.stl")
    save(flat(V.lid().rotate([180, 0, 0])), "02_lid.stl")      # top face on the bed
    save(V.deck(), "03_electronics_deck.stl")
    save(V.front_face(), "04_front_face_decor.stl")
    # --- running gear (black) ---
    for drv, nm in ((True, "05_drive_sprocket_x2.stl"), (False, "06_idler_wheel_x2.stl")):
        save(flat(P.wheel(drv).rotate([180, 0, 0])), nm)
    save(plate(P.track_link(), 28, 17.0, cols=7, dy=16.0), "07_track_links_28x_print_twice.stl")
    # --- extras for the kid ---
    save(V.cargo_bed(), "08_cargo_bed_LEGO.stl")
    save(V.snow_plow_v2(zb=-9.3), "09_snow_plow.stl")
    save(flat(V.trailer_body()), "10_trailer.stl")
    save(P.trailer_wheel(), "11_trailer_wheel_x2.stl")
    # --- clear PETG ---
    save(plate(eye_lens(2.45), 2, 10.0), "12_lenses_front_x2_PETG.stl")
    save(plate(eye_lens(2.59), 2, 10.0), "13_lenses_lid_x2_PETG.stl")
    print("links per track:", V.N_LINKS)
