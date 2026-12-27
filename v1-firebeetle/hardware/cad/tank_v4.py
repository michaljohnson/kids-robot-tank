"""Kids Robot Tank v5 - flat hull for FireBeetle 2 ESP32-S3-U CAM, 2x N20 encoder motors, 1850 mAh LiPo.
Units mm. x = forward (rear drive axle at x=0, front axle at x=C), y = left(-)/right(+), z = up (chassis bottom = 0).
Motors are staggered: LEFT motor drives the REAR-left sprocket, RIGHT motor drives the FRONT-right sprocket.
The other wheel on each side is an idler on an M3 screw.
"""
import math, os
import numpy as np
from manifold3d import Manifold, CrossSection
import tank_base as P
from tank_base import box, cyl_x, cyl_y, cyl_z

P.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl_v2")
os.makedirs(P.OUT, exist_ok=True)
save = P.save

# ---------------- key dimensions ----------------
C        = 90.0                     # axle distance -> 28 links per track
N_LINKS  = int(round(2 * C / P.LINK_P + P.N_TEETH))
FLOOR, WALL = 2.0, 2.0
AXLE_Z   = P.AXLE_Z                 # 8.3
INNER_W  = 64.0
OUT_W    = INNER_W + 2 * WALL       # 68
YO, YI   = OUT_W / 2, INNER_W / 2   # 34, 32
X0, X1   = -14.0, C + 14.0          # -14 .. 104
XI0, XI1 = X0 + WALL, X1 - WALL     # inner faces -12 .. 102
WALL_H   = 36.0                     # flat body: wires are soldered straight to the boards (no plugs on top)
LID_T    = 2.0
LID_TOP  = WALL_H + LID_T
MOTOR_W, MOTOR_H = 12.2, 10.3
CRADLE_L = 26.0                     # gearbox + motor can are held, encoder end stays free
DECK_Z   = 14.0                     # electronics deck bottom (top = 16)
DECK_T   = 2.0
# FireBeetle 2 (60 x 25.4): lies lengthwise, USB-C end against the FRONT wall (charging hole there)
FB_X0, FB_X1 = XI1 - 61.0, XI1 - 1.0          # 41 .. 101
FB_Y0, FB_Y1 = -29.6, -29.6 + 25.2            # -29.6 .. -4.4 (board measured 25 mm)
FB_YC    = (FB_Y0 + FB_Y1) / 2
FB_STAND = 6.0                                # v5: PCB bottom = deck top + 6 = 22 (encoder boards fit underneath)
USB_Z    = DECK_Z + DECK_T + FB_STAND + 1.6 + 1.6   # ~22.2
# Gravity VL53L0X board stands behind the front wall (slides in from the top), right of the FireBeetle
SENS_W   = 20.1                     # slot width for the 20 mm board (v5: user tested 20.6 -> 0.5 mm tighter)
SENS_YC  = 9.4
SENS_Y0, SENS_Y1 = SENS_YC - SENS_W / 2, SENS_YC + SENS_W / 2   # -1.9 .. 20.7
# battery 50 x 33 x 10
BAT_L, BAT_W, BAT_T = 50.0, 33.0, 10.0
BAY_X0 = 11.0
BAY_IN = (BAY_X0, -BAT_W / 2 - 1.2, BAY_X0 + BAT_L + 2.4, BAT_W / 2 + 1.2)  # inner opening
# lid screw posts (wall-hung, they start above the motors)
POSTS = [(13.0, -1), (33.0, -1), (13.0, 1), (75.0, 1)]
POST_R = 3.0
SKIRT_HOOKS_X = (0.0, 45.0, 90.0)       # side skirts hang on the wall top here, the lid clamps them
HOOK_W, HOOK_T = 10.0, 1.0
BLADE_SCREW_X, BLADE_SCREW_Y = 60.0, 23.0     # v5: moved out of the edge-sensor strip
# TCRT5000 module, measured 31 x 14 mm, 10 mm tall incl. the sensor block (v5).
# Lies face-down along y in the strip between battery bay and front motor; sensor end at the left wall,
# header pins (+ a Dupont plug, ~20 mm) point to +y.
TCRT_BX = (66.5, 80.5)              # board x range (14 mm)
TCRT_BY = (-31.0, 0.0)              # board y range (31 mm), sensor end at -31
TCRT_ZB = 7.0                       # board underside (pot up, sensor block down into the floor window - tested on v4)
TCRT_HOLE = (73.5, -6.5)            # module's mounting hole, ~6.5 mm from the pin end -> M3 screw into a boss
TCRT_WIN = (67.5, -31.0, 79.5, -21.5)
HEAD_LIGHTS = [(-26.5, 8.0), (26.5, 8.0)]       # (y, z) on the front wall
CAM_YC, CAM_ZC = 25.0, 28.0          # v5: camera (10 x 10 mm module) beside the distance-sensor plug, not above it
CAM_WIN  = (CAM_YC - 4.65, CAM_ZC - 4.65, CAM_YC + 4.65, CAM_ZC + 4.65)  # 9 x 9 x 6 mm module pushes into this 9.3 mm window, rests on a ledge
HITCH_X  = X0 - 10.0


def hull(*ms):
    return Manifold.batch_hull(list(ms))


def rbox(x0, y0, z0, x1, y1, z1, r):
    pts = [cyl_z(r, z0, z1, x, y, 32) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)]
    return Manifold.batch_hull(pts)


def wall_post(x, side):
    """Lid screw post hanging on a side wall: cylinder from z=20 up, with a 45-degree wedge below it (prints without support)."""
    yc = side * (YI - POST_R)
    top = cyl_z(POST_R, 20.0, WALL_H, x, yc, 40)
    y0, y1 = sorted((side * YI, side * (YI - 0.01)))
    wedge = hull(cyl_z(POST_R, 20.0, 20.01, x, yc, 40),
                 box(x - POST_R, y0, 20.0 - 2 * POST_R - 0.5, x + POST_R, y1, 20.0 - 2 * POST_R))
    return (top + wedge) - cyl_z(0.85, 26.0, WALL_H + 1, x, yc, 24)


def motor_cradle(x, side):
    """Block on the floor that holds one N20 gearbox+can; gearbox face against the side wall."""
    yw = side * YI
    yin = side * (YI - CRADLE_L)
    y0, y1 = sorted((yw, yin))
    blk = box(x - MOTOR_W / 2 - 2, y0, FLOOR, x + MOTOR_W / 2 + 2, y1, AXLE_Z + MOTOR_H / 2 - 1)
    pocket = box(x - MOTOR_W / 2, y0 - 1, AXLE_Z - MOTOR_H / 2, x + MOTOR_W / 2, y1 + 1, WALL_H)
    return blk - pocket


def idler_boss(x, side):
    y0, y1 = sorted((side * YI, side * (YI - 3.0)))
    b = box(x - 5, y0, FLOOR, x + 5, y1, DECK_Z)
    return b


def chassis():
    body = rbox(X0, -YO, 0, X1, YO, WALL_H, 3.5) - rbox(XI0, -YI, FLOOR, XI1, YI, WALL_H + 1, 1.5)
    # motors: left = rear axle, right = front axle
    body = body + motor_cradle(0.0, -1) + motor_cradle(C, 1)
    body = body - cyl_y(2.4, -YO - 1, -YI + 1, 0.0, AXLE_Z)         # left drive shaft
    body = body - cyl_y(2.4, YI - 1, YO + 1, C, AXLE_Z)             # right drive shaft
    # idlers: front-left and rear-right, M3 screw in a 2.5 mm tension slot
    body = body + idler_boss(C, -1) + idler_boss(0.0, 1)
    for (x, side) in ((C, -1), (0.0, 1)):
        for dx in np.linspace(-1.25, 1.25, 6):
            y0, y1 = sorted((side * (YO + 1), side * (YI - 4)))
            body = body - cyl_y(1.65, y0, y1, x + dx, AXLE_Z, 32)
    # deck supports: rails on both side walls + a post on the front motor cradle
    for side in (-1, 1):
        y0, y1 = sorted((side * YI, side * (YI - 3.0)))
        xs = (38.0, 70.0) if side < 0 else (18.0, 70.0)
        body = body + box(xs[0], y0, DECK_Z - 2, xs[1], y1, DECK_Z)
    body = body + box(C - 12.5, 22, FLOOR, C - 8.0, 30, DECK_Z)     # deck support next to the front motor
    # battery bay (walls reach up to the deck, the deck holds the battery down)
    bx0, by0, bx1, by1 = BAY_IN
    bay = box(bx0 - 1.6, by0 - 1.6, FLOOR - 0.01, bx1 + 1.6, by1 + 1.6, DECK_Z) - box(bx0, by0, FLOOR, bx1, by1, DECK_Z + 1)
    bay = bay - box(bx0 + 2, by1 - 0.5, FLOOR + 7, bx0 + 12, by1 + 2.5, DECK_Z + 1)   # wire notch (rear right)
    body = body + bay
    # lid posts
    for (x, s) in POSTS:
        body = body + wall_post(x, s)
    # ---- front wall ----
    # USB-C charging hole for the FireBeetle
    # v5: USB-C shaped opening (stadium 12 x 7 mm): fits the cable plug, no big square hole
    body = body - Manifold.batch_hull([cyl_x(3.5, XI1 - 1, X1 + 1, FB_YC - 2.5, USB_Z, 48),
                                        cyl_x(3.5, XI1 - 1, X1 + 1, FB_YC + 2.5, USB_Z, 48)])
    # camera window + inner frame (camera module ~8.5 mm square, hot-glued into the frame)
    y0, z0, y1, z1 = CAM_WIN
    body = body - box(XI1 - 1, y0, z0, X1 + 1, y1, z1)
    body = body + box(X1, y0 - 2, z1 + 0.5, X1 + 3.0, y1 + 2, z1 + 2.0)       # little rain hood
    zt = CAM_ZC - 4.65                                                       # ledge under the camera module, 45 deg gusset = no supports
    body = body + Manifold.batch_hull([box(XI1 - 0.6, CAM_YC - 5.5, zt - 5.5, XI1, CAM_YC + 5.5, zt),
                                       box(XI1 - 5.0, CAM_YC - 5.5, zt - 0.8, XI1, CAM_YC + 5.5, zt)])
    # distance sensor: two grooved rails behind the wall, board slides in from the top, chip faces forward
    for (ya, yb) in ((SENS_Y0 - 1.4, SENS_Y0 + 0.6), (SENS_Y1 - 0.6, SENS_Y1 + 1.4)):
        body = body + box(XI1 - 5.0, ya, FLOOR, XI1, yb, 21.5)
    body = body - box(XI1 - 3.4, SENS_Y0, FLOOR, XI1 - 1.2, SENS_Y1, 27.0)   # groove 2.2 mm for a 1.6 mm PCB
    body = body - box(XI1 - 1.21, SENS_Y0 + 1.0, FLOOR, XI1 + 0.01, SENS_Y1 - 1.0, 27.0)  # room for the chip
    body = body - box(XI1 - 1, SENS_YC - 6, 7.0, X1 + 1, SENS_YC + 6, 19.0)  # sensor aperture
    # headlights (NeoPixel boards glued behind)
    for (y, z) in HEAD_LIGHTS:
        body = body - cyl_x(2.6, XI1 - 1, X1 + 1, y, z)
    # ---- floor ----
    body = body - box(TCRT_WIN[0], TCRT_WIN[1], -1, TCRT_WIN[2], TCRT_WIN[3], FLOOR + 1)   # edge sensor window
    bx0, bx1 = TCRT_BX; by0, by1 = TCRT_BY
    for x in (bx0 + 0.6, bx1 - 0.6):                                                          # 4 corner posts the board rests on
        for y in (by0 + 1.0, by1 - 1.0):
            body = body + cyl_z(1.1, FLOOR - 0.01, TCRT_ZB, x, y, 16)
    frame = box(bx0 - 1.6, by0 + 2, FLOOR - 0.01, bx1 + 1.6, by1 - 2, TCRT_ZB + 3.0) - box(bx0 - 0.4, by0 - 1, FLOOR - 1, bx1 + 0.4, by1 + 1, TCRT_ZB + 4)
    body = body + frame                                                                       # two side guides, open at both ends
    body = body + (cyl_z(3.0, FLOOR - 0.01, TCRT_ZB, TCRT_HOLE[0], TCRT_HOLE[1], 32)
                   - cyl_z(1.25, FLOOR + 0.6, TCRT_ZB + 1, TCRT_HOLE[0], TCRT_HOLE[1], 24))     # M3 screw boss
    for y in (-BLADE_SCREW_Y, BLADE_SCREW_Y):                                     # blade / plow mount
        body = body + cyl_z(3.0, FLOOR - 0.01, FLOOR + 5, BLADE_SCREW_X, y)
        body = body - cyl_z(0.85, -1, FLOOR + 4.5, BLADE_SCREW_X, y, 24)
    # pockets in the wall top for the side-skirt hooks (lid sits flush on top of the hooks)
    for x in SKIRT_HOOKS_X:
        for side in (-1, 1):
            y0, y1 = sorted((side * (YI - 0.01), side * (YO + 1)))
            body = body - box(x - HOOK_W / 2 - 0.3, y0, WALL_H - HOOK_T, x + HOOK_W / 2 + 0.3, y1, WALL_H + 1)
    # ---- rear: trailer hitch tongue ----
    tongue = box(HITCH_X - 4, -5, 0, X0 + 0.5, 5, 4) + cyl_z(5, 0, 4, HITCH_X, 0, 48)
    body = body + (tongue - cyl_z(1.65, -1, 5, HITCH_X, 0, 32))
    return body


def deck():
    """Electronics deck: sits on the wall rails / battery bay / idler boss at z=14. Printed flat."""
    d = box(XI0 + 0.5, -YI + 0.5, 0, XI1 - 4.5, YI - 0.5, DECK_T)
    d = d + box(XI1 - 4.6, FB_Y0 - 1.0, 0, XI1 - 0.4, FB_Y1 + 0.2, DECK_T)    # under the FireBeetle front
    d = d - box(XI1 - 5.6, SENS_Y0 - 1.6, -1, XI1 + 1, YI, DECK_T + 1)          # keep clear of the sensor rails
    for (x, s) in POSTS:                                                          # notches for the lid posts
        y0, y1 = sorted((s * (YI - 2 * POST_R - 0.8), s * (YI + 1)))
        d = d - box(x - POST_R - 0.8, y0, -1, x + POST_R + 0.8, y1, DECK_T + 1)
    for (x, s) in ((C, -1), (0.0, 1)):                                            # idler M3 nut access
        pass
    # wire slots
    slots = [(-6.0, 12.0, 4.0, 22.0),     # left (rear) motor cable
             (82.0, -3.0, 94.0, 4.0),     # right (front) motor cable + edge sensor
             (28.0, -3.5, 38.0, 4.0),     # battery wires up to the switch
             (66.0, 0.0, 77.0, 21.0)]     # edge sensor (TCRT5000) header + plug, wires up to the FireBeetle
    slots += [(TCRT_BX[0] - 0.5, TCRT_BY[0] + 1.0, TCRT_BX[1] + 0.5, TCRT_BY[1]),   # v5: tall blue trimmer of the edge sensor pokes through
              (-9.0, 3.0, 9.0, 22.0),      # v5: left motor encoder board + cable
              (81.0, -19.5, 98.5, -9.0)]   # v5: right motor encoder board + cable (under the FireBeetle)
    for (a, b, c, e) in slots:
        d = d - box(a, b, -1, c, e, DECK_T + 1)
    # FireBeetle stand-offs at the 4 corners (pilot holes for M2 if the board holes line up, else hot glue)
    # v5: measured board 60 x 25 mm, mounting holes 57 x 22 mm apart -> M2 screws go straight into these
    fx, fy = (FB_X0 + FB_X1) / 2, (FB_Y0 + FB_Y1) / 2
    for x in (fx - 28.5, fx + 28.5):
        for y in (fy - 11.0, fy + 11.0):
            d = d + (cyl_z(2.0, DECK_T - 0.01, DECK_T + FB_STAND, x, y, 32) - cyl_z(0.85, 0.6, DECK_T + FB_STAND + 1, x, y, 16))
    # side stops so the board can't slide sideways
    for (y0, y1) in ((FB_Y0 - 1.6, FB_Y0 - 0.3), (FB_Y1 + 0.3, FB_Y1 + 1.6)):
        for x in (FB_X0 + 6.0, FB_X1 - 10.0):
            d = d + box(x, y0, DECK_T - 0.01, x + 4, y1, DECK_T + FB_STAND + 1.2)
    # motor driver TB6612 (20 x 19.5): four little corner stops
    tx0, ty0, tx1, ty1 = 17.5, 7.0, 37.9, 26.5
    for (x, y) in ((tx0, ty0), (tx1, ty0), (tx0, ty1), (tx1, ty1)):
        d = d + (box(x - 1.8, y - 1.8, DECK_T - 0.01, x + 1.8, y + 1.8, DECK_T + 4.0) - box(tx0, ty0, DECK_T + 2.0, tx1, ty1, DECK_T + 5))
    return d


def lid():
    ch = 1.2                                                   # soft chamfer on the top edge
    plate = Manifold.batch_hull([rbox(X0, -YO, 0, X1, YO, LID_T - ch, 3.5),
                                 rbox(X0 + ch, -YO + ch, LID_T - 0.01, X1 - ch, YO - ch, LID_T, 3.5 - ch)])
    lip = rbox(XI0 + 0.3, -YI + 0.3, -2.5, XI1 - 0.3, YI - 0.3, 0, 1.2) - rbox(XI0 + 1.5, -YI + 1.5, -3, XI1 - 1.5, YI - 1.5, 0.1, 1.0)
    m = plate + lip
    for (x, s) in POSTS:
        yc = s * (YI - POST_R)
        m = m - cyl_z(POST_R + 1.0, -3, 0, x, yc)
        m = m - cyl_z(1.1, -1, LID_T + 1, x, yc, 24)
        m = m - cyl_z(2.1, LID_T - 1.0, LID_T + 1, x, yc, 24)
    m = m - box(46.0, 18.0, -1, 55.0, 22.5, LID_T + 1)           # power switch lever slot (switch hot-glued below)
    for y in (-12.0, 12.0):                                       # LED eyes
        m = m - cyl_z(2.6, -1, LID_T + 1, X1 - 14.0, y, 48)
    for i in range(3):                                            # horn sound holes (buzzer glued under them)
        for j in range(3):
            m = m - cyl_z(0.8, -1, LID_T + 1, 60.0 + i * 3, 14.0 + j * 3, 16)
    return m


def front_face():
    """Decor plate glued onto the front wall. Built in (y, z) then stood up; printed flat, outer face up."""
    T = 1.6
    hw, zb, zt, r = YO - 1.0, 2.0, WALL_H - 1.0, 3.0
    p = box(-hw + r, zb, 0, hw - r, zt, T) + box(-hw, zb + r, 0, hw, zt - r, T)
    for (cy, cz) in ((-hw + r, zb + r), (hw - r, zb + r), (-hw + r, zt - r), (hw - r, zt - r)):
        p = p + cyl_z(r, 0, T, cy, cz, 32)
    p = p - Manifold.batch_hull([cyl_z(4.0, -1, T + 1, FB_YC - 2.5, USB_Z, 48),
                                  cyl_z(4.0, -1, T + 1, FB_YC + 2.5, USB_Z, 48)])         # USB-C (stadium, 1 mm frame)
    y0, z0, y1, z1 = CAM_WIN
    p = p - box(y0 - 0.5, z0 - 0.5, -1, y1 + 0.5, z1 + 0.6, T + 1)                       # camera
    p = p - box(y0 - 2.6, z1 + 0.2, -1, y1 + 2.6, z1 + 2.4, T + 1)                       # rain hood (v5 fix: hood is 2 mm wider than the window)
    p = p - box(SENS_YC - 6.5, 5.5, -1, SENS_YC + 6.5, 18.5, T + 1)                      # sensor
    for (y, z) in HEAD_LIGHTS:
        p = p - cyl_z(3.75, -1, T + 1, y, z, 48)
        rim = cyl_z(5.6, T - 0.01, T + 1.6, y, z, 64) - cyl_z(3.75, 0, T + 3, y, z, 48)
        visor = (cyl_z(6.0, T - 0.01, T + 2.8, y, z, 64) - cyl_z(3.75, 0, T + 4, y, z, 48)) - box(y - 8, z - 8, 0, y + 8, z + 0.5, T + 5)
        p = p + rim + visor
    for k in range(5):                                                                   # grille bars between sensor and camera
        yy = 3.0 + k * 3.0
        p = p + box(yy - 0.6, 20.0, T - 0.01, yy + 0.6, zt - 2.0, T + 0.8)
    return p


def mount_plate():
    plate = box(BLADE_SCREW_X - 6, -22, -3, X1 + 2, 22, 0)
    for y in (-BLADE_SCREW_Y, BLADE_SCREW_Y):
        plate = plate - cyl_z(1.15, -4, 1, BLADE_SCREW_X, y, 24)
        plate = plate - cyl_z(2.2, -4, -1.6, BLADE_SCREW_X, y, 32)
    plate = plate - box(TCRT_WIN[0] - 1, TCRT_WIN[1] - 1, -4, TCRT_WIN[2] + 1, TCRT_WIN[3] + 1, 1)   # edge sensor sees through
    return plate


BLADE_FRONT_X = X1 + 12.0
BLADE_HALF = YO + 20.0


def bulldozer_blade():
    yo = BLADE_HALF
    part = mount_plate()
    part = part + box(X1 + 1, -22, -3, BLADE_FRONT_X, -17, 0) + box(X1 + 1, 17, -3, BLADE_FRONT_X, 22, 0)
    blade = box(BLADE_FRONT_X, -yo, -9, BLADE_FRONT_X + 3, yo, 0)
    for s_ in (-1, 1):
        y0, y1 = sorted((s_ * 16.0, s_ * yo))
        blade = blade + box(BLADE_FRONT_X, y0, -9, BLADE_FRONT_X + 3, y1, 14)
    blade = blade + box(BLADE_FRONT_X + 2, -yo, -9, BLADE_FRONT_X + 5, yo, -7.5)
    for (y, z) in HEAD_LIGHTS:                                                            # headlights shine through
        blade = blade - cyl_x(4.0, BLADE_FRONT_X - 1, BLADE_FRONT_X + 6, y, z, 48)
    gusset = box(BLADE_FRONT_X - 4, -22, -3, BLADE_FRONT_X, -17, 6) + box(BLADE_FRONT_X - 4, 17, -3, BLADE_FRONT_X, 22, 6)
    return part + blade + gusset


def bulldozer_blade_print():
    p = bulldozer_blade().rotate([0, 90, 0])
    b = p.bounding_box()
    return p.translate([-b[0], -b[1], -b[2]])


def snow_plow():
    tip_x, half, H = X1 + 21.0, BLADE_HALF, 14.0
    dx = 8.0
    L = math.hypot(dx, half)
    ang = math.degrees(math.atan2(half, -dx))
    panel = box(0, -1.5, -9, L + 1, 1.5, H)
    plow = panel.rotate([0, 0, ang]).translate([tip_x, 0, 0]) + panel.rotate([0, 0, -ang]).translate([tip_x, 0, 0])
    plow = plow - box(X1, -16, 0, X1 + 40, 16, H + 1)
    plow = plow - box(X1, -80, -20, X1 + 40, 80, -9)
    for (y, z) in HEAD_LIGHTS:
        plow = plow - cyl_x(4.0, X1, X1 + 40, y, z, 48)
    arms = box(X1 + 1, -22, -3, tip_x - 3, -17, 0) + box(X1 + 1, 17, -3, tip_x - 3, 22, 0)
    return plow + mount_plate() + arms


def snow_plow_v2(zb=-5.0, T=3.0):
    """Prints WITHOUT supports: blade and mount plate share one flat bottom (zb).
    Two short standoffs lift the plate screw points up to the chassis floor."""
    tip_x, half, H = X1 + 21.0, BLADE_HALF, 14.0
    dx = 8.0
    L = math.hypot(dx, half)
    ang = math.degrees(math.atan2(half, -dx))
    panel = box(0, -1.5, zb, L + 1, 1.5, H)
    plow = panel.rotate([0, 0, ang]).translate([tip_x, 0, 0]) + panel.rotate([0, 0, -ang]).translate([tip_x, 0, 0])
    plow = plow - box(X1, -16, 0, X1 + 40, 16, H + 1)
    plow = plow - box(X1, -80, -20, X1 + 40, 80, zb)
    for (y, z) in HEAD_LIGHTS:
        plow = plow - cyl_x(4.0, X1, X1 + 40, y, z, 48)
    plate = box(BLADE_SCREW_X - 6, -26.5, zb, X1 + 2, 26.5, zb + T)
    arms = box(X1 + 1, -22, zb, tip_x - 3, -17, zb + T) + box(X1 + 1, 17, zb, tip_x - 3, 22, zb + T)
    m = plow + plate + arms
    for y in (-BLADE_SCREW_Y, BLADE_SCREW_Y):
        m = m + cyl_z(3.5, zb + T - 0.01, 0, BLADE_SCREW_X, y, 32)          # standoff up to the floor
        m = m - cyl_z(1.15, zb - 1, 1, BLADE_SCREW_X, y, 24)
        m = m - cyl_z(2.2, zb - 1, zb + 1.4, BLADE_SCREW_X, y, 32)          # screw head recess
    m = m - box(TCRT_WIN[0] - 1, TCRT_WIN[1] - 1, zb - 1, TCRT_WIN[2] + 1, TCRT_WIN[3] + 1, 1)
    return m


def cargo_bed():
    """Big LEGO tray on the rear of the lid (6 x 7 studs), held by three lid screws (M2 x 10)."""
    x0, x1, H, T = X0, 44.0, 18.0, 1.6
    tray = rbox(x0, -YO, 0, x1, YO, 2, 3.5) + (rbox(x0, -YO, 0, x1, YO, H, 3.5) - rbox(x0 + T, -YO + T, 2, x1 - T, YO - T, H + 1, 2.0))
    tray = tray - box(x1 - T - 1, -10, 9, x1 + 1, 10, H + 1)            # low front edge, easy to grab the bricks
    for (x, s) in ((13.0, -1), (13.0, 1), (33.0, -1)):
        yc = s * (YI - POST_R)
        tray = tray - cyl_z(1.1, -1, 3, x, yc, 24)
        tray = tray - cyl_z(2.1, 1.2, 3, x, yc, 24)
    tray = tray + P.lego_studs(6, 7, -8.0, -24.0, 2)
    return tray


def side_skirt(side=1):
    """Fender over one track. Flange is hot-glued (or CA-glued) to the side wall above the track.
    Built for the right side; side=-1 mirrors."""
    x0, x1 = X0 - 6.0, X1 + 4.0
    zf, T = 29.6, 1.6                       # fender bottom (track top ~27.9)
    yo_ = YO + 19.8
    flange = box(x0 + 8, YO + 0.1, zf, x1 - 8, YO + 1.7, WALL_H - 2.0)
    fender = box(x0, YO + 0.1, zf, x1, yo_, zf + T)
    lip = hull(box(x0, yo_ - 0.01, zf - 4.0, x1, yo_, zf + 0.01), box(x0, yo_ - 4.0, zf, x1, yo_, zf + 0.01))
    m = flange + fender + lip
    for x in SKIRT_HOOKS_X:                                  # hooks over the wall top, clamped by the lid
        m = m + box(x - HOOK_W / 2, YO + 0.1, WALL_H - 2.5, x + HOOK_W / 2, YO + 1.7, WALL_H - 0.15)
        m = m + box(x - HOOK_W / 2, YI + 0.4, WALL_H - HOOK_T + 0.05, x + HOOK_W / 2, YO + 1.7, WALL_H - 0.15)
    for i in range(14):                                     # rivets on the outer lip face
        x = x0 + 5 + i * 9.0
        if x > x1 - 4:
            break
        m = m + cyl_y(0.8, yo_ - 0.01, yo_ + 0.6, x, zf - 1.6, 16)
    m = m - box(x0 + 40, yo_ - 0.4, zf - 4.1, x0 + 40.8, yo_ + 1, zf + 0.5)
    if side < 0:
        m = m.mirror([0, 1, 0])
    return m


def side_skirt_print(side=1):
    p = side_skirt(side).rotate([180, 0, 0])            # fender top on the bed, flange + hooks point up
    b = p.bounding_box()
    return p.translate([-b[0], -b[1], -b[2]])


def trailer_body():
    zb = 4.3
    fx0, fx1, w, H = HITCH_X - 76, HITCH_X - 26, 22.0, 14.0
    bar = box(fx1 - 1, -4, zb, HITCH_X + 5, 4, zb + 3) + cyl_z(5, zb, zb + 3, HITCH_X, 0, 48)
    bar = bar - cyl_z(1.75, zb - 1, zb + 4, HITCH_X, 0, 32)
    tray = box(fx0, -w, zb, fx1, w, zb + 2) + (box(fx0, -w, zb, fx1, w, zb + H) - box(fx0 + 1.6, -w + 1.6, zb + 2, fx1 - 1.6, w - 1.6, zb + H + 1))
    ax_x, ax_z = fx0 + 14, P.TRAILER_AXLE_Z
    for s_ in (-1, 1):
        y0, y1 = sorted((s_ * (w - 1.6), s_ * w))
        tray = tray + box(ax_x - 5, min(y0, y1) - (1.0 if s_ < 0 else 0), zb, ax_x + 5, max(y0, y1) + (1.0 if s_ > 0 else 0), ax_z + 4)
    tray = tray - cyl_y(1.65, -w - 3, w + 3, ax_x, ax_z, 32)
    tray = tray + P.lego_studs(4, 4, fx0 + 22, -12, zb + 2)
    return tray + bar


if __name__ == "__main__":
    save(chassis(), "1_chassis_PETG.stl")
    save(lid(), "2_lid_PETG.stl")
    save(deck(), "3_electronics_deck_PETG.stl")
    ff = front_face()
    save(ff.translate([0, 0, 0]), "4_front_face_PETG.stl")
    for side, nm in ((1, "RIGHT"), (-1, "LEFT")):
        save(side_skirt_print(side), f"5_side_skirt_{nm}_PETG.stl")
    save(cargo_bed(), "6_cargo_bed_PETG.stl")
    save(bulldozer_blade_print(), "7_bulldozer_blade_PETG.stl")
    save(snow_plow(), "8_snow_plow_PETG_supports.stl")
    save(trailer_body().translate([0, 0, -4.3]), "trailer_body_PETG.stl")
    print("links per track:", N_LINKS)


# ---------------- robot head (sits on the front of the lid, the two LED eyes light it from below) ----------------
HEAD_X0, HEAD_X1 = X1 - 26.0, X1 - 1.0        # 78 .. 103
HEAD_W, HEAD_H, HEAD_R, HEAD_T = 44.0, 24.0, 4.0, 1.6
EYE_Y, EYE_Z, EYE_R = 11.0, 13.0, 5.2          # eye windows in the head's face (z above lid top)


def _rbox(x0, y0, z0, x1, y1, z1, r):
    pts = [cyl_z(r, z0, z1, x, y, 32) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)]
    return Manifold.batch_hull(pts)


def robot_head():
    """Hollow shell, open at the bottom, glued (hot glue) onto the lid over the two eye LEDs."""
    hw = HEAD_W / 2
    outer = _rbox(HEAD_X0, -hw, 0, HEAD_X1, hw, HEAD_H, HEAD_R)
    inner = _rbox(HEAD_X0 + HEAD_T, -hw + HEAD_T, -1, HEAD_X1 - HEAD_T, hw - HEAD_T, HEAD_H - HEAD_T, HEAD_R - HEAD_T)
    m = outer - inner
    for y in (-EYE_Y, EYE_Y):                                  # big round eyes + a rim around each
        m = m - cyl_x(EYE_R, HEAD_X1 - 3, HEAD_X1 + 1, y, EYE_Z, 48)
        rim = cyl_x(EYE_R + 1.6, HEAD_X1 - 0.01, HEAD_X1 + 1.2, y, EYE_Z, 48) - cyl_x(EYE_R, HEAD_X1 - 1, HEAD_X1 + 2, y, EYE_Z, 48)
        m = m + rim
    for k in range(5):                                         # mouth grille
        y = -8 + k * 4
        m = m - box(HEAD_X1 - 3, y - 1.0, 3.5, HEAD_X1 + 1, y + 1.0, 6.5)
    for s in (-1, 1):                                          # ears
        y0, y1 = sorted((s * hw, s * (hw + 2.5)))
        m = m + (cyl_y(5.0, y0, y1, (HEAD_X0 + HEAD_X1) / 2, HEAD_H * 0.55, 48))
        y0, y1 = sorted((s * (hw + 2.4), s * (hw + 4.0)))
        m = m + cyl_y(2.5, y0, y1, (HEAD_X0 + HEAD_X1) / 2, HEAD_H * 0.55, 32)
    ax = (HEAD_X0 + HEAD_X1) / 2                                # antenna with a ball
    m = m + cyl_z(1.3, HEAD_H - 0.5, HEAD_H + 12, ax, 0, 24)
    sphere = Manifold.sphere(3.2, 32).translate([ax, 0, HEAD_H + 13.5])
    m = m + sphere
    return m


def robot_head_print():
    # printed upside down? no: printed upright, open bottom on the bed; eyes/mouth are bridges, ears get a tiny overhang
    return robot_head()


def eye_lenses():
    """Two clear discs that press into the head's eye windows."""
    m = None
    for i in range(2):
        d = cyl_z(EYE_R - 0.15, 0, 2.6, i * 14.0, 0, 64) + cyl_z(EYE_R + 1.2, 0, 0.8, i * 14.0, 0, 64)
        m = d if m is None else m + d
    return m
