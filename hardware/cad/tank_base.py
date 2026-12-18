"""Shared helpers and the running gear (sprockets, idlers, track links, trailer wheel).
Units: mm. Used by tank_v4.py and build_release.py. Older experimental parts in this file are not part of the release.
"""
import math, os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection

OUT = os.path.join(os.path.dirname(__file__), "stl_xbox")
os.makedirs(OUT, exist_ok=True)
SEG = 96

# ---------------- key parameters ----------------
# Hinged PETG link track: rigid links joined by 1.75 mm filament pins.
LINK_P   = 10.0          # pin-to-pin pitch
N_TEETH  = 10            # sprocket teeth (one per link)
R_PITCH  = LINK_P / (2 * math.sin(math.pi / N_TEETH))   # pin circle radius = 16.18
LINK_T   = 4.4           # link thickness (= knuckle diameter, so links print flat without supports)
KNUCKLE_R = LINK_T / 2
PIN_TIGHT = 1.00         # radius: v2 holes (chosen)
PIN_LOOSE = 1.20         # radius: 2.4 mm hole -> pin turns freely
C        = 60.0          # axle distance -> 2*C/LINK_P + N_TEETH = 22 links per track
N_LINKS  = int(round(2 * C / LINK_P + N_TEETH))
TRACK_W  = 12.0
GROUSER_H = 1.2
GROUSER_W = 1.8
WIN_X    = (3.5, 6.5)    # tooth window in each link (along x)
WIN_Y    = 2.2           # half width of the window
FLOOR    = 2.0
WALL     = 2.0
AXLE_Z   = 8.3           # axle height above chassis bottom (=> ~7 mm ground clearance)
MOTOR_W, MOTOR_H = 12.2, 10.3   # N20 gearbox cross-section + clearance
INNER_W  = 52.0          # two N20 motors back to back (~26 mm each)
OUT_W    = INNER_W + 2 * WALL
X0, X1   = -10.0, C + 10.0      # chassis extent along x (rear motor axle at x=0)
WALL_H   = 26.0
LID_T    = 2.0
BLADE_SCREW_X = 64.0
BLADE_FRONT_X = 82.0
SKIRT_SCREW_X = (25.0, 48.0)
HITCH_X  = -20.0
TRAILER_WHEEL_R = 18.0
TRAILER_AXLE_Z = -11.3 + TRAILER_WHEEL_R + 1.0   # chassis coordinates (ground = -11.3), +1 for the tread         # trailer pin position (behind the tracks)
LID_TOP  = 26.0 + 2.0    # top of the lid in chassis coordinates     # blade face just in front of the tracks     # floor bosses for the bulldozer blade
SERVO_X  = 30.0          # servo body centre on the lid (shaft sits at +x end)

def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_y(r, y0, y1, x, z, seg=SEG):
    """cylinder along Y"""
    return Manifold.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])

def cyl_x(r, x0, x1, y, z, seg=SEG):
    """cylinder along X"""
    return Manifold.cylinder(x1 - x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])

def cyl_z(r, z0, z1, x, y, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])

def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=False)
    tm.export(os.path.join(OUT, name))
    ext = tm.bounds[1] - tm.bounds[0]
    print(f"{name:30s} manifold-genus={m.genus():3d} watertight={tm.is_watertight}  size={ext.round(1)}  vol={m.volume()/1000:.1f} cm3")
    return tm

# ---------------- CHASSIS ----------------
def chassis():
    yo = OUT_W / 2
    shell = box(X0, -yo, 0, X1, yo, WALL_H)
    cavity = box(X0 + WALL, -yo + WALL, FLOOR, X1 - WALL, yo - WALL, WALL_H + 1)
    body = shell - cavity
    # motor cradle: solid block at rear holding both N20 gearboxes
    cradle = box(-MOTOR_W / 2 - 2, -INNER_W / 2, FLOOR, MOTOR_W / 2 + 2, INNER_W / 2, AXLE_Z + MOTOR_H / 2 - 1)
    pocket = box(-MOTOR_W / 2, -INNER_W / 2 - 1, AXLE_Z - MOTOR_H / 2, MOTOR_W / 2, INNER_W / 2 + 1, WALL_H)
    body = body + (cradle - pocket)
    # shaft holes through side walls (rear)
    body = body - cyl_y(2.4, -yo - 1, yo + 1, 0, AXLE_Z)
    # idler axle slot (front) – M3 screw, 2.5 mm of tension adjustment
    for dx in np.linspace(-1.25, 1.25, 6):
        body = body - cyl_y(1.65, -yo - 1, yo + 1, C + dx, AXLE_Z, 32)
    # idler nut bosses inside (thicker wall)
    for s in (-1, 1):
        y_in = s * (INNER_W / 2)
        b = box(C - 5, min(y_in, y_in - s * 3), FLOOR, C + 5, max(y_in, y_in - s * 3), AXLE_Z + 5)
        b = b - cyl_y(1.65, -yo - 1, yo + 1, C, AXLE_Z, 32)
        for dx in np.linspace(-1.25, 1.25, 6):
            b = b - cyl_y(1.65, -yo - 1, yo + 1, C + dx, AXLE_Z, 32)
        body = body + b
    # CAMERA window in the front wall: XIAO ESP32S3 Sense stands upright behind it, lens forward
    body = body - box(X1 - WALL - 1, -6.0, 12.0, X1 + 1, 6.0, 23.5)
    body = body + box(X1, -8.0, 23.5, X1 + 3.0, 8.0, 25.0)          # small rain hood
    # DISTANCE SENSOR housing (VL53L0X 'GY-530' board, 25 x 10.7 mm) in front of the wall, below the camera.
    # Board slides in from the top, sensor chip facing forward through the aperture.
    hous = box(X1 - 0.5, -14.5, 0, X1 + 5.5, 14.5, 11.5)
    hous = hous - box(X1 + 0.8, -13.0, 1.0, X1 + 4.2, 13.0, 12.5)        # board slot (3.4 mm thick)
    hous = hous - box(X1 + 4.0, -7.0, 1.5, X1 + 6.0, 7.0, 10.0)          # front aperture
    body = body + hous
    body = body - box(X1 - WALL - 1, 10.0, 3.0, X1 + 1.0, 13.0, 9.0)     # wire pass-through into the chassis
    # TRAILER HITCH: tongue at the bottom of the rear wall, vertical 3.2 mm pin hole
    tongue = box(HITCH_X - 4, -5, 0, X0 + 0.5, 5, 4) + cyl_z(5, 0, 4, HITCH_X, 0, 48)
    tongue = tongue - cyl_z(1.65, -1, 5, HITCH_X, 0, 32)
    body = body + tongue
    # HEADLIGHT windows (WS2812 mini boards glued behind them)
    for y in (-18.0, 18.0):
        body = body - cyl_x(2.6, X1 - WALL - 1, X1 + 1, y, 17.0)
    # two screw bosses in the floor for the clip-on BULLDOZER blade (M2 from below)
    for y in (-18.0, 18.0):
        body = body + cyl_z(3.0, FLOOR - 0.01, FLOOR + 5, BLADE_SCREW_X, y)
        body = body - cyl_z(0.85, -1, FLOOR + 4.5, BLADE_SCREW_X, y, 24)
    # guide rails that hold the upright camera board (17.8 wide, ~15 deep)
    body = body + box(X1 - WALL - 16, 9.2, FLOOR, X1 - WALL, 11.0, FLOOR + 6)
    body = body + box(X1 - WALL - 16, -11.0, FLOOR, X1 - WALL, -9.2, FLOOR + 6)
    # floor window for the downward IR edge sensor (TCRT5000)
    body = body - box(X1 - 30, -6, -1, X1 - 23, 6, FLOOR + 1)
    # lid screw bosses (M2 self-tapping, pilot 1.7)
    for (x, y) in [(X0 + WALL + 3, -yo + WALL + 3), (X0 + WALL + 3, yo - WALL - 3),
                   (X1 - WALL - 3, -yo + WALL + 3), (X1 - WALL - 3, yo - WALL - 3)]:
        post = cyl_z(3.2, FLOOR, WALL_H, x, y) - cyl_z(0.85, FLOOR + 3, WALL_H + 1, x, y, 24)
        body = body + post
    # lid recess (splash lip): 1.2 mm step inside the top rim
    return body

def lid():
    yo = OUT_W / 2
    plate = box(X0, -yo, 0, X1, yo, LID_T)
    lip = box(X0 + WALL + 0.3, -yo + WALL + 0.3, -2.5, X1 - WALL - 0.3, yo - WALL - 0.3, 0)
    lip = lip - box(X0 + WALL + 1.5, -yo + WALL + 1.5, -3, X1 - WALL - 1.5, yo - WALL - 1.5, 0.1)
    m = plate + lip
    # cut lip where bosses are
    for (x, y) in [(X0 + WALL + 3, -yo + WALL + 3), (X0 + WALL + 3, yo - WALL - 3),
                   (X1 - WALL - 3, -yo + WALL + 3), (X1 - WALL - 3, yo - WALL - 3)]:
        m = m - cyl_z(4.0, -3, 0, x, y)
        m = m - cyl_z(1.1, -1, LID_T + 1, x, y, 24)          # M2 clearance
        m = m - cyl_z(2.1, LID_T - 1.0, LID_T + 1, x, y, 24)  # head counterbore
    # pilot holes for the side skirts (M2 self-tapping from the top, into lid + lip)
    for x in SKIRT_SCREW_X:
        for y in (-25.0, 25.0):
            m = m - cyl_z(0.85, -3, LID_T + 1, x, y, 24)
    # (no servo slot: the kicker arm was dropped, the lid stays closed here)
    # USB-C access to the upright camera board (charge + flash from the top)
    m = m - box(X1 - WALL - 17, -6.5, -3, X1 - WALL - 9, 6.5, LID_T + 1)
    # power switch slot (SS12D00 lever)
    m = m - box(X1 - 30, 14, -1, X1 - 22, 18, LID_T + 1)
    # two LED "eye" windows at the front (WS2812 shines through)
    for y in (-10, 10):
        m = m - cyl_z(2.6, -1, LID_T + 1, X1 - 7, y, 48)
    # buzzer sound holes (rear left)
    for i in range(3):
        for j in range(3):
            m = m - cyl_z(0.8, -1, LID_T + 1, 0 + i * 3, 13 + j * 3, 16)
    return m

# ---------------- SPROCKET / IDLER ----------------
def wheel(drive=True):
    """Toothed wheel for the link track: one tooth per link pokes into the link's window.
    Same part for the idler, only the bore differs."""
    L = TRACK_W + 0.6                                  # space between the flanges
    r_inner_mid = R_PITCH * math.cos(math.pi / N_TEETH) - KNUCKLE_R   # link inner face at mid-link
    core_r = r_inner_mid - 0.4
    w = cyl_z(core_r, 0, L, 0, 0)
    for i in range(N_TEETH):
        a = 360 / N_TEETH * (i + 0.5)                  # teeth sit mid-link, pins at i*36 deg
        tooth = box(core_r - 0.5, -1.0, L / 2 - 1.7, r_inner_mid + 3.0, 1.0, L / 2 + 1.7)
        # taper the tip so it finds the window
        tip = box(r_inner_mid + 1.5, -2, L / 2 - 3, r_inner_mid + 4, 2, L / 2 + 3).rotate([0, 0, 0])
        tooth = tooth - (tip - box(r_inner_mid + 1.5, -0.6, L / 2 - 3, r_inner_mid + 4, 0.6, L / 2 + 3))
        w = w + tooth.rotate([0, 0, a])
    fl = r_inner_mid + 1.6
    w = w + cyl_z(fl, -1.2, 0.3, 0, 0) + cyl_z(fl, L - 0.3, L + 1.2, 0, 0)
    if drive:
        w = w + cyl_z(5, -3.2, -0.5, 0, 0)
        d = cyl_z(1.42, -5, L + 2, 0, 0, 48) - box(1.15, -3, -6, 3, 3, L + 3)   # N20 D-shaft, press fit (v5: was 1.50/1.25, too loose)
        w = w - d
    else:
        w = w + cyl_z(4.5, -3.2, -0.5, 0, 0)
        w = w - cyl_z(1.75, -5, L + 2, 0, 0, 48)       # spins on the M3 screw
    for i in range(5):
        a = math.radians(72 * i)
        w = w - cyl_z(2.0, -2, L + 2, 7.0 * math.cos(a), 7.0 * math.sin(a), 32)
    return w.translate([0, 0, 3.2])

# ---------------- TRACK LINK (PETG) ----------------
def track_link():
    """One rigid link, printed flat (inner face down). Pin axes run along y at x=0 and x=LINK_P.
    x=0 end: centre knuckle (pin turns freely). x=LINK_P end: two outer knuckles (pin press-fit)."""
    P, hw, r = LINK_P, TRACK_W / 2, KNUCKLE_R
    link = box(0, -hw, -r, P, hw, r)
    gap = 0.3
    # clearance for the NEXT link's centre knuckle at x=P and the PREVIOUS link's outer knuckles at x=0
    link = link - cyl_y(r + 0.35, -3.0 - gap, 3.0 + gap, P, 0)
    for s in (-1, 1):
        y0, y1 = sorted((s * (3.0), s * (hw + 1)))
        link = link - cyl_y(r + 0.35, y0, y1, 0, 0)
    # knuckles
    link = link + cyl_y(r, -3.0, 3.0, 0, 0, 48)
    link = link + cyl_y(r, -hw, -3.0 - gap, P, 0, 48) + cyl_y(r, 3.0 + gap, hw, P, 0, 48)
    # pin holes
    link = link - cyl_y(PIN_LOOSE, -hw - 1, hw + 1, 0, 0, 32)
    link = link - cyl_y(PIN_TIGHT, -hw - 1, hw + 1, P, 0, 32)
    # tooth window
    link = link - box(WIN_X[0], -WIN_Y, -r - 1, WIN_X[1], WIN_Y, r + 1)
    # grouser rib on the outer (+z) face, split around the window
    for (y0, y1) in ((-hw, -WIN_Y - 0.6), (WIN_Y + 0.6, hw)):
        link = link + box(P / 2 - GROUSER_W / 2, y0, r - 0.01, P / 2 + GROUSER_W / 2, y1, r + GROUSER_H)
    return link.translate([0, 0, r])        # inner face on the bed

def track_plate():
    """All links for ONE track laid out on a print bed."""
    one = track_link()
    plate = None
    cols = 6
    for i in range(N_LINKS):
        m = one.translate([(i % cols) * 17.0, (i // cols) * 16.0, 0])
        plate = m if plate is None else plate + m
    return plate

# ---------------- REMOTE ----------------
RW, RL, RH = 50.0, 78.0, 18.0   # width (y), length (x), height
def remote_bottom():
    outer = box(0, 0, 0, RL, RW, RH)
    # rounded corners
    m = outer
    inner = box(2, 2, 2, RL - 2, RW - 2, RH + 1)
    m = m - inner
    # USB-C slot (back short side) and power switch slot (right side)
    m = m - box(-1, RW / 2 - 6, 4, 3, RW / 2 + 6, 11)   # USB-C (left end)
    m = m - box(RL - 30, RW - 3, 9, RL - 22, RW + 1, 13)
    # screw posts
    for (x, y) in [(4.5, 4.5), (4.5, RW - 4.5), (RL - 4.5, 4.5), (RL - 4.5, RW - 4.5)]:
        m = m + (cyl_z(3, 1.5, RH - 2, x, y, 40) - cyl_z(0.85, 4, RH, x, y, 24))
    # lanyard hole through the right end wall
    pass
    return m

# Landscape gamepad layout: D-pad left, big horn button right, USB-C on the left end.
DPAD = {"UP": (22, 37), "DOWN": (22, 13), "LEFT": (10, 25), "RIGHT": (34, 25)}
KICK = (54, 30)
HORN = (68, 14)
def remote_top():
    plate = box(0, 0, 0, RL, RW, 2)
    for (x, y) in DPAD.values():
        plate = plate - cyl_z(4.4, -1, 3, x, y, 48)
    plate = plate - cyl_z(6.4, -1, 3, KICK[0], KICK[1], 64)
    plate = plate - cyl_z(4.4, -1, 3, HORN[0], HORN[1], 48)
    plate = plate - cyl_z(1.6, -1, 3, 70, 42, 24)        # status LED window
    # embossed arrows pointing outward from the D-pad centre
    for (x, y) in DPAD.values():
        dx, dy = x - 22, y - 25
        a = math.degrees(math.atan2(dy, dx))
        tri = CrossSection([[(0, -2), (3, 0), (0, 2)]]).rotate(a).translate([x + 0.62 * dx, y + 0.62 * dy])
        plate = plate + Manifold.extrude(tri, 0.8).translate([0, 0, 2])
    for (x, y) in [(4.5, 4.5), (4.5, RW - 4.5), (RL - 4.5, 4.5), (RL - 4.5, RW - 4.5)]:
        plate = plate - cyl_z(1.1, -1, 3, x, y, 24)
        plate = plate - cyl_z(2.1, 1.0, 3, x, y, 24)
    lip = box(2.3, 2.3, -2, RL - 2.3, RW - 2.3, 0) - box(3.5, 3.5, -3, RL - 3.5, RW - 3.5, 0.1)
    for (x, y) in [(4.5, 4.5), (4.5, RW - 4.5), (RL - 4.5, 4.5), (RL - 4.5, RW - 4.5)]:
        lip = lip - cyl_z(4, -3, 0.1, x, y)
    return plate + lip

def kicker_arm():
    """Sweeping soccer arm: clamps onto the single-arm SG90 horn (screwed + glued),
    reaches past the front of the tank and drops a paddle close to the ground."""
    L, T, W = 52.0, 3.5, 8.0
    bar = box(0, -W / 2, 0, L, W / 2, T)
    bar = bar + cyl_z(W / 2 + 1.5, 0, T, 0, 0, 48)
    # recess for the stock single-arm horn (approx 4 mm round end, 20 mm long, 1.4 mm deep)
    horn = (cyl_z(3.6, -1, 1.6, 0, 0, 48) + box(0, -2.4, -1, 17, 2.4, 1.6) + cyl_z(2.4, -1, 1.6, 17, 0, 32))
    bar = bar - horn
    bar = bar - cyl_z(1.2, -1, T + 1, 0, 0, 24)          # horn screw
    for x in (7, 11, 15):
        bar = bar - cyl_z(0.6, -1, T + 1, x, 0, 16)       # optional wire-tie / pin holes
    # paddle hangs down at the far end, high enough to clear the tracks' front and the distance sensor
    paddle = box(L - 4, -14, -22, L, 14, T)
    paddle = paddle - box(L - 5, -10, -19, L + 1, 10, -5)   # big window: camera looks through it
    return (bar + paddle).translate([0, 0, 26])

def bulldozer_blade():
    """Clip-on bulldozer blade: screws under the chassis floor with 2x M2 (swap it for the kicker arm).
    Low in the middle so the distance sensor and camera can see over it; tall 'wings' at the sides."""
    yo = 46.0
    plate = box(BLADE_SCREW_X - 6, -22, -3, X1 + 2, 22, 0)                   # under the floor
    for y in (-18.0, 18.0):
        plate = plate - cyl_z(1.15, -4, 1, BLADE_SCREW_X, y, 24)
        plate = plate - cyl_z(2.2, -4, -1.6, BLADE_SCREW_X, y, 32)          # screw head recess
    arms = box(X1 + 1, -22, -3, BLADE_FRONT_X, -17, 0) + box(X1 + 1, 17, -3, BLADE_FRONT_X, 22, 0)
    blade = box(BLADE_FRONT_X, -yo, -9, BLADE_FRONT_X + 3, yo, 0)            # low centre
    for s_ in (-1, 1):
        y0, y1 = sorted((s_ * 16.0, s_ * yo))
        blade = blade + box(BLADE_FRONT_X, y0, -9, BLADE_FRONT_X + 3, y1, 14)   # tall side wings
    lip = box(BLADE_FRONT_X + 2, -yo, -9, BLADE_FRONT_X + 5, yo, -7.5)        # scoop lip at the bottom
    gusset = box(BLADE_FRONT_X - 4, -22, -3, BLADE_FRONT_X, -17, 6) + box(BLADE_FRONT_X - 4, 17, -3, BLADE_FRONT_X, 22, 6)
    part = plate + arms + blade + lip + gusset
    return part

def bulldozer_blade_print():
    """Same part, laid on its front face for printing without supports."""
    p = bulldozer_blade().rotate([0, 90, 0])
    b = p.bounding_box()
    return p.translate([-b[0], -b[1], -b[2]])

STUD_R = 2.525
def lego_studs(nx, ny, x0, y0, z, r=None):
    """LEGO-compatible studs (8 mm pitch, 4.86 mm dia) so a minifigure can ride along."""
    m = None
    for i in range(nx):
        for j in range(ny):
            st = cyl_z(r or STUD_R, z - 0.01, z + 1.8, x0 + 8 * i, y0 + 8 * j, 32)
            m = st if m is None else m + st
    return m

def cargo_bed():
    """Tray on the rear part of the lid. Held by the two rear lid screws (use M2 x 10 there).
    Stays behind the servo, so the kicker arm never touches it."""
    yo = OUT_W / 2
    x0, x1, H, T = X0, 16.0, 12.0, 1.6
    tray = box(x0, -yo, 0, x1, yo, 2) + (box(x0, -yo, 0, x1, yo, H) - box(x0 + T, -yo + T, 2, x1 - T, yo - T, H + 1))
    tray = tray - box(x1 - T - 1, -8, 6, x1 + 1, 8, H + 1)            # low front gate: figure can look out
    for y in (-(yo - WALL - 3), yo - WALL - 3):
        tray = tray - cyl_z(1.1, -1, 3, X0 + WALL + 3, y, 24)
        tray = tray - cyl_z(2.1, 1.2, 3, X0 + WALL + 3, y, 24)
    for i in range(3):                                               # sound holes above the buzzer
        for j in range(3):
            tray = tray - cyl_z(0.8, -1, 3, 0 + i * 3, 13 + j * 3, 16)
    tray = tray + lego_studs(2, 4, -1, -18, 2)                        # driver seat for a minifigure
    return tray

def trailer_body():
    """Small two-wheel trailer. Drawbar rests on the hitch tongue, joined with a 3 mm pin / M3 screw.
    Axle: M3 x 60 screw through the two side bosses, wheels outside, nut."""
    zb = 4.3                                   # drawbar / floor bottom (chassis coordinates)
    fx0, fx1, w, H = HITCH_X - 76, HITCH_X - 26, 22.0, 14.0
    bar = box(fx1 - 1, -4, zb, HITCH_X + 5, 4, zb + 3) + cyl_z(5, zb, zb + 3, HITCH_X, 0, 48)
    bar = bar - cyl_z(1.75, zb - 1, zb + 4, HITCH_X, 0, 32)
    tray = box(fx0, -w, zb, fx1, w, zb + 2) + (box(fx0, -w, zb, fx1, w, zb + H) - box(fx0 + 1.6, -w + 1.6, zb + 2, fx1 - 1.6, w - 1.6, zb + H + 1))
    ax_x, ax_z = fx0 + 14, TRAILER_AXLE_Z
    for s_ in (-1, 1):
        y0, y1 = sorted((s_ * (w - 1.6), s_ * w))
        boss = box(ax_x - 5, min(y0, y1) - (1.0 if s_ < 0 else 0), zb, ax_x + 5, max(y0, y1) + (1.0 if s_ > 0 else 0), ax_z + 4)
        tray = tray + boss
    tray = tray - cyl_y(1.65, -w - 3, w + 3, ax_x, ax_z, 32)
    tray = tray + lego_studs(4, 4, fx0 + 22, -12, zb + 2)               # studs for LEGO loads
    return tray + bar

def trailer_wheel():
    r = TRAILER_WHEEL_R
    w = cyl_z(r, 0, 6, 0, 0, 96) - cyl_z(r - 4, 1.5, 7, 0, 0, 96)
    w = w + cyl_z(4.5, 0, 6, 0, 0, 48)
    for i in range(6):                                               # spokes
        w = w + box(0, -1.2, 0, r - 3, 1.2, 4).rotate([0, 0, 60 * i])
    for i in range(24):                                              # tread
        w = w + box(r - 0.5, -0.9, 0, r + 1.0, 0.9, 6).rotate([0, 0, 15 * i])
    w = w - cyl_z(1.75, -1, 7, 0, 0, 32)                               # spins on the M3 axle
    return w

def snow_plow():
    """V-shaped snow plow: same 2-screw mount as the bulldozer blade. Low in the middle for camera + sensor."""
    tip_x, half, H = 91.0, 46.0, 14.0
    dx = 8.0
    L = math.hypot(dx, half)
    ang = math.degrees(math.atan2(half, -dx))
    panel = box(0, -1.5, -9, L + 1, 1.5, H)
    plow = panel.rotate([0, 0, ang]).translate([tip_x, 0, 0]) + panel.rotate([0, 0, -ang]).translate([tip_x, 0, 0])
    plow = plow - box(70, -16, 0, 100, 16, H + 1)                      # low centre
    plow = plow - box(70, -60, -20, 100, 60, -9)                       # flat bottom
    plate = box(BLADE_SCREW_X - 6, -22, -3, X1 + 2, 22, 0)
    for y in (-18.0, 18.0):
        plate = plate - cyl_z(1.15, -4, 1, BLADE_SCREW_X, y, 24)
        plate = plate - cyl_z(2.2, -4, -1.6, BLADE_SCREW_X, y, 32)
    arms = box(X1 + 1, -22, -3, 88, -17, 0) + box(X1 + 1, 17, -3, 88, 22, 0)
    return plow + plate + arms

def light_lens():
    """Clip-in lens for the eye and headlight holes (5.2 mm). Print in clear/natural PETG,
    flat face on the bed (= smooth outer face). Plug presses into the hole, a drop of glue holds it."""
    face = cyl_z(3.6, 0, 1.2, 0, 0, 64)
    face = face - (cyl_z(4, -0.1, 0.5, 0, 0, 64) - cyl_z(3.1, -0.2, 0.6, 0, 0, 64)).translate([0, 0, 0])  # soft edge
    face = face + cyl_z(3.3, 0, 0.5, 0, 0, 64)
    plug = cyl_z(2.45, 1.2 - 0.01, 3.2, 0, 0, 48)
    return face + plug

def lenses_plate():
    m = None
    for i in range(4):
        l = light_lens().translate([i * 10.0, 0, 0])
        m = l if m is None else m + l
    return m

def headlight_bezel():
    """Car-style rim around a headlight lens, with a little visor on top. Glue onto the front wall."""
    ring = cyl_z(5.6, 0, 2.4, 0, 0, 64) - cyl_z(3.75, -1, 3.4, 0, 0, 64)
    visor = (cyl_z(6.6, 0, 3.6, 0, 0, 64) - cyl_z(3.75, -1, 4.6, 0, 0, 64)) - box(-8, -8, -1, 8, 0.5, 5)
    return ring + visor

def eye_ring():
    return cyl_z(5.2, 0, 1.6, 0, 0, 64) - cyl_z(3.75, -1, 2.6, 0, 0, 64)

def angry_brow(side=1):
    """Optional eyebrow, glued behind an eye ring, slanting toward the middle."""
    b = box(-5, -1.2, 0, 5, 1.2, 1.6).rotate([0, 0, side * 22])
    return b

def front_face():
    """Car-style front panel: rounded grille plate with headlight rims and a grille, glued onto the front wall.
    Leaves the camera window and the hood free. Printed flat (outer face up)."""
    T = 1.6
    zb, zt, hw = 12.0, 25.6, 27.0
    # rounded rectangle in the (y, z) plane, built flat in x-y here, then stood up
    w, h, r = 2 * hw, zt - zb, 3.0
    plate = box(-hw + r, 0, 0, hw - r, h, T) + box(-hw, r, 0, hw, h - r, T)
    for (cy, cz) in ((-hw + r, r), (hw - r, r), (-hw + r, h - r), (hw - r, h - r)):
        plate = plate + cyl_z(r, 0, T, cy, cz, 32)
    # camera window + hood clearance (plate local: x = y_robot, y = z_robot - zb)
    plate = plate - box(-8.5, 0 - 1, -1, 8.5, h + 1, T + 1)
    # headlights: hole + raised rim with a visor
    for y in (-18.0, 18.0):
        cz = 17.0 - zb
        plate = plate - cyl_z(3.75, -1, T + 1, y, cz, 48)
        rim = cyl_z(5.6, T - 0.01, T + 1.6, y, cz, 64) - cyl_z(3.75, 0, T + 3, y, cz, 48)
        visor = (cyl_z(6.6, T - 0.01, T + 2.8, y, cz, 64) - cyl_z(3.75, 0, T + 4, y, cz, 48)) - box(y - 8, cz - 8, 0, y + 8, cz + 0.5, T + 5)
        plate = plate + rim + visor
    # grille bars between camera and headlights
    for s_ in (-1, 1):
        for i in range(3):
            yy = s_ * (10.0 + i * 1.6)
            plate = plate + box(yy - 0.45, 3.0, T - 0.01, yy + 0.45, h - 3.0, T + 0.8)
    return plate

def eye_pupils():
    """Cartoon pupils: tiny black dots to glue on the eye lenses, slightly off-centre (looking ahead)."""
    return cyl_z(1.3, 0, 0.6, 0, 0, 32) + cyl_z(1.3, 0, 0.6, 5, 0, 32) + cyl_z(1.3, 0, 0.6, 10, 0, 32) + cyl_z(1.3, 0, 0.6, 15, 0, 32)

def light_trim_plate():
    """Coloured trim: 2 spare headlight bezels."""
    parts = [headlight_bezel().translate([0, 0, 0]), headlight_bezel().translate([16, 0, 0]),
             ]
    m = parts[0]
    for p in parts[1:]:
        m = m + p
    return m

def side_skirt(side=1):
    """Armour skirt over one track: flange screwed onto the lid edge (2x M2), raised fender over the
    track, vertical side plate with rivet details. Print in silver/metal-look PETG.
    Built for the right side (y>0); side=-1 mirrors it."""
    zl = LID_TOP                       # lid top in chassis coordinates
    x0, x1 = -18.0, 72.0
    yin, yout, T = 28.3, 47.8, 1.6
    zf = zl + 1.6                      # fender bottom (1.6 mm above the lid -> clears the track top)
    flange = box(17.0, 21.5, zl, 55.0, yin + 0.5, zl + T)
    step = box(17.0, yin - 0.5, zl, 55.0, yin + 1.0, zf + T)
    fender = box(x0, yin, zf, x1, yout, zf + T)
    plate = box(x0, yout - T, 13.0, x1, yout, zf + T)
    m = flange + step + fender + plate
    # chamfered front and rear lower corners
    for (xc, sgn) in ((x1, 1), (x0, -1)):
        cut = box(-10, yout - 5, -10, 10, yout + 5, 10).rotate([0, 0, 0]).rotate([0, sgn * 45, 0]).translate([xc, 0, 13.0])
        m = m - cut
    for x in SKIRT_SCREW_X:
        m = m - cyl_z(1.1, zl - 1, zl + T + 1, x, 25.0, 24)
        m = m - cyl_z(2.0, zl + T - 0.6, zl + T + 1, x, 25.0, 24)       # screw head recess
    # rivets: two rows on the outer face
    for i in range(11):
        x = x0 + 6 + i * 8.0
        if x > x1 - 5: break
        for z in (16.0, zf - 1.5):
            m = m + cyl_y(0.9, yout - 0.01, yout + 0.6, x, z, 16)
    # panel line
    m = m - box(x0 + 30, yout - 0.4, 14.0, x0 + 30.8, yout + 1, zf + 0.5)
    if side < 0:
        m = m.mirror([0, 1, 0])
    return m

def side_skirt_print(side=1):
    """Laid on its outer face for printing (rivets up would need support otherwise)."""
    p = side_skirt(side)
    p = p.rotate([90 * side, 0, 0])
    b = p.bounding_box()
    return p.translate([-b[0], -b[1], -b[2]])

def button_cap(r_top):
    # stem fits 12x12 tactile switch actuator (3.6 mm round) – socket 3.8 mm
    cap = cyl_z(r_top, 0, 5, 0, 0, 64) + cyl_z(r_top + 1.4, 0, 1.2, 0, 0, 64)
    cap = cap - cyl_z(1.95, -1, 3, 0, 0, 32)
    return cap

if __name__ == "__main__":
    save(chassis(), "chassis_PETG.stl")
    save(lid(), "lid_PETG.stl")
    for drv, nm in ((True, "drive_sprocket_PETG_x2.stl"), (False, "idler_wheel_PETG_x2.stl")):
        w = wheel(drv).rotate([180, 0, 0])               # wide flange on the bed, hub up: no supports
        b = w.bounding_box()
        save(w.translate([0, 0, -b[2]]), nm)
    save(track_link(), "track_link_PETG_single.stl")
    save(track_plate(), "track_links_PETG_one_track_print2.stl")
    save(bulldozer_blade_print(), "bulldozer_blade_PETG.stl")
    save(snow_plow(), "snow_plow_PETG_supports.stl")
    save(cargo_bed(), "cargo_bed_PETG.stl")
    save(trailer_body().translate([0, 0, -4.3]), "trailer_body_PETG.stl")
    save(trailer_wheel(), "trailer_wheel_PETG_x2.stl")
    save(lenses_plate(), "light_lenses_CLEAR_PETG_x4.stl")
    save(light_trim_plate(), "spare_headlight_bezels_PETG.stl")
    save(front_face(), "front_face_grille_PETG.stl")
    for side, nm in ((1, "RIGHT"), (-1, "LEFT")):
        sk = side_skirt(side).rotate([180, 0, 0])          # upside down: fender top on the bed
        b = sk.bounding_box()
        save(sk.translate([-b[0], -b[1], -b[2]]), f"side_skirt_{nm}_metal_PETG.stl")
    print(f"R_pitch={R_PITCH:.2f} C={C} links/track={N_LINKS}")
