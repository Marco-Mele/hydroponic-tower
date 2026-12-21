# Hydroponic tower - full preview for Fusion 360 (run through the Fusion MCP). Units: mm.
# The module is detailed; the rest (tank, base, Z column, camera) is placeholder geometry.
# Run the script again after changing the parameters below.
import adsk.core, adsk.fusion, math, traceback

NEW_DOC = True
DOC_NAME = 'Hydroponic_Tower'
# ---------------- MODULE ----------------
OD, ID, H = 200.0, 196.0, 150.0      # 2.0 mm wall (DESIGN.md section 9)
ZONE_H = 24.0                        # height of the thickened zones at the joints
R_THICK = 89.5                       # inner radius in the thickened zones
TOL = 0.25                           # joint clearance
SP_R_IN, SP_R_OUT, SP_H = 93.0, 96.5, 15.0   # male spigot ring
GR_DEPTH = SP_H + 0.3                # depth of the female groove
LUG_W, LUG_H, N_LUGS = 5.5, 4.5, 3   # keys at 120 degrees (DESIGN.md section 9)
POCK_W, POCK_D = LUG_W + 2 * TOL, 5.0
N_SLOTS = 12                         # indexing positions (30 degrees)
N_HOLES = 3
HOLE_D, HOLE_Z = 50.0, 68.0          # hole lowered (was 75) to make room for sleeve and drip tab
TAB_W, TAB_GAP = 34.0, 2.0           # drip tab: width, distance from the flange seat
# 45-degree sleeve: brings the pot inside the tower and supports the whole flange (diagram C1).
# t = coordinate along the hole axis from the hole centre on the wall (positive outwards).
SLV_R, SLV_T0, T_FACE = 33.0, -30.0, 8.0   # sleeve outer radius, inner start, flange seating face
CB_R, CB_LEN = 31.5, 20.0            # flange seat beyond the face (0.5 radial clearance)
# flat TPU gasket, in a seat on the inner step of the top face
GS_R_IN, GS_R_OUT, GS_DEPTH = 90.4, 92.1, 1.5   # seat in the module
GK_CLR, GK_PROUD = 0.1, 0.3          # gasket radial clearance, protrusion (compression)
# commercial 2" net pot (typical dimensions, to be checked on the real pot)
NP_FLANGE_R, NP_FLANGE_T = 31.0, 3.0
NP_TOP_R, NP_BOT_R, NP_H, NP_WALL = 24.5, 19.0, 52.0, 1.5
# ---------------- TOWER AND BASE ----------------
N_MOD, ROT_STEP = 5, 30.0
TANK_R, TANK_H, TANK_T = 160.0, 300.0, 3.0      # commercial container, ~24 L
LID_R, LID_T = 165.0, 6.0                       # printed adapter lid
SLEW_R_IN, SLEW_R_OUT, SLEW_H = 85.0, 115.0, 12.0
FILTER_R, FILTER_H = 80.0, 10.0
LID_HOLES = [(50.0, 12), (28.0, 6)]             # return holes under the filter: (radius, count)
LID_HOLE_R = 5.0
RIM_R, RIM_H = (81.0, 84.0), 6.0                # rim that keeps the water on the filter, inside the slewing ring
BASE_H = 30.0                                   # rotating base
DRIP_R, DRIP_LIP = 68.0, 2.0                    # funnel drip edge in the base: radius and lip height
GEAR_R, GEAR_H = 108.0, 10.0                    # ring gear (teeth still to model)
PINION_R = 20.0
CAP_H = 26.0                                    # top cap
TUBE_R_OUT, TUBE_R_IN = 10.0, 8.0               # fixed Ø20 PP/PVC tube (aluminium corrodes in the nutrient solution)
BUSH_R_OUT, BUSH_H = 14.0, 16.0                 # bushing in the top cap: turns with the tower around the fixed tube
IRR_R, IRR_Z, IRR_H = 16.0, -28.0, 16.0         # fixed sprinkler on the tube: radius, height (from Z_CAP), length
NOZ_N, NOZ_L, NOZ_R = 8, 14.0, 2.0              # radial nozzles aimed at the inner wall
# ---------------- Z COLUMN AND CAMERA ----------------
CAM_DIST = 280.0                    # from the front of the LED ring to the tower surface
COL_X, COL_H = 450.0, 1150.0        # axis of the 2040 profile (20 in x, 40 in y), height
CAM_Z = 700.0                       # carriage height in the preview (from the ground)
GT2_PULLEY_R = 6.4                  # GT2 pulley, 20 teeth
BELT_X = COL_X + 26.0               # pulley axis, behind the column
PLATE = (-180.0, -200.0, 520.0, 200.0, 10.0)    # x0, y0, x1, y1, thickness
# ---------------- ELECTRONICS BOX (between the plants and the column) ----------------
# Raspberry Pi (vision) + ESP32 (motors, pump, sensors) + TMC2209 drivers + buck converter.
# Sits below the camera travel and outside the foliage envelope (r <= ~250 mm).
EL_X0, EL_X1 = 255.0, 420.0
EL_Y = 80.0                         # half width
EL_H, EL_T = 100.0, 3.0             # box height, wall
EL_ROOF = (8.0, 28.0)               # sloped roof: thickness on the tower side, on the column side
# --------------------------------------------------

R_IN, R_OUT = ID / 2.0, OD / 2.0
R_MID = (R_IN + R_OUT) / 2.0
S2 = math.sqrt(0.5)
Z_LID = TANK_H
Z_SLEW = Z_LID + LID_T
Z_BASE = Z_SLEW + SLEW_H
Z_MOD0 = Z_BASE + BASE_H
Z_CAP = Z_MOD0 + N_MOD * H
CM = 0.1
# Model origin = base of the first module: the first occurrence of module and gasket
# stays at the origin (moving occurrences in a parametric design is not reliable through the API),
# the single parts are built already shifted by SHIFT.
SHIFT = [0.0]
NEWB = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation

app = adsk.core.Application.get()
log = []
if NEW_DOC:
    for d in [app.documents.item(i) for i in range(app.documents.count)]:
        try:
            if d.name == DOC_NAME and d.dataFile is None:
                log.append('closed unsaved document: ' + d.name)
                d.close(False)
        except:
            pass
    doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    doc.name = DOC_NAME
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent


def P(x, y, z):
    return adsk.core.Point3D.create(x * CM, y * CM, z * CM)


def V(s):
    return adsk.core.ValueInput.createByString(s)


def step(name, fn):
    try:
        r = fn()
        log.append('OK  ' + name)
        return r
    except:
        log.append('ERR ' + name + ': ' + traceback.format_exc().splitlines()[-1])
        return None


def to_sk(sk, x, y, z):
    p = sk.modelToSketchSpace(P(x, y, z))
    return adsk.core.Point3D.create(p.x, p.y, 0)


def plane_z(comp, z):
    if abs(z) < 1e-9:
        return comp.xYConstructionPlane
    pin = comp.constructionPlanes.createInput()
    pin.setByOffset(comp.xYConstructionPlane, V('%g mm' % z))
    return comp.constructionPlanes.add(pin)


def extrude(comp, prof, z0, z1, op, name):
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    d = z1 - z0
    dirn = (adsk.fusion.ExtentDirections.PositiveExtentDirection if d > 0
            else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V('%g mm' % abs(d))), dirn)
    if op == CUT:   # without this a cut also carves bodies of other components in the same area
        inp.participantBodies = [b for b in comp.bRepBodies]
    f = ext.add(inp)
    if op == NEWB:
        f.bodies.item(0).name = name
    return f


def box(comp, x0, y0, z0, x1, y1, z1, name, op=NEWB):
    z0, z1 = z0 + SHIFT[0], z1 + SHIFT[0]
    sk = comp.sketches.add(plane_z(comp, z0))
    sk.name = name
    sk.sketchCurves.sketchLines.addTwoPointRectangle(to_sk(sk, x0, y0, z0), to_sk(sk, x1, y1, z0))
    return extrude(comp, sk.profiles.item(0), z0, z1, op, name)


def ring(comp, r_in, r_out, z0, z1, name, op=NEWB, cx=0.0, cy=0.0):
    z0, z1 = z0 + SHIFT[0], z1 + SHIFT[0]
    sk = comp.sketches.add(plane_z(comp, z0))
    sk.name = name
    circ = sk.sketchCurves.sketchCircles
    c = to_sk(sk, cx, cy, z0)
    circ.addByCenterRadius(c, r_out * CM)
    if r_in > 0:
        circ.addByCenterRadius(c, r_in * CM)
        prof = [sk.profiles.item(i) for i in range(sk.profiles.count)
                if sk.profiles.item(i).profileLoops.count == 2][0]
    else:
        prof = sk.profiles.item(0)
    return extrude(comp, prof, z0, z1, op, name)


def revolve(comp, rz, name, z0=0.0):
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = name
    sp = [to_sk(sk, r, 0, z + z0 + SHIFT[0]) for r, z in rz]
    lines = sk.sketchCurves.sketchLines
    for i in range(len(sp)):
        lines.addByTwoPoints(sp[i], sp[(i + 1) % len(sp)])
    rev = comp.features.revolveFeatures
    inp = rev.createInput(sk.profiles.item(0), comp.zConstructionAxis, NEWB)
    inp.setAngleExtent(False, V('360 deg'))
    f = rev.add(inp)
    f.bodies.item(0).name = name
    return f


def _signed_extrude(comp, prof, dist, op, name):
    """Extrudes by |dist| along the sketch plane normal (direction given by the sign)."""
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(prof, op)
    dirn = (adsk.fusion.ExtentDirections.PositiveExtentDirection if dist > 0
            else adsk.fusion.ExtentDirections.NegativeExtentDirection)
    inp.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(V('%g mm' % abs(dist))), dirn)
    if op == CUT:
        inp.participantBodies = [b for b in comp.bRepBodies]
    f = ext.add(inp)
    if op == NEWB:
        f.bodies.item(0).name = name
    return f


def cyl(comp, axis, u, v, r_out, a0, a1, name, r_in=0.0, op=NEWB):
    """Cylinder/ring with its axis parallel to X or Y, from a0 to a1 along the axis.
    axis='x': u=y, v=z; axis='y': u=x, v=z (z from the ground, SHIFT is applied)."""
    i = 0 if axis == 'x' else 1
    base = comp.yZConstructionPlane if axis == 'x' else comp.xZConstructionPlane
    n = base.geometry.normal
    s = 1.0 if (n.x, n.y, n.z)[i] > 0 else -1.0     # direction of the normal along the axis
    if abs(a0) < 1e-9:
        pl = base
    else:
        pin = comp.constructionPlanes.createInput()
        pin.setByOffset(base, V('%g mm' % (a0 * s)))
        pl = comp.constructionPlanes.add(pin)
    sk = comp.sketches.add(pl)
    sk.name = name
    v = v + SHIFT[0]
    c = to_sk(sk, *((a0, u, v) if axis == 'x' else (u, a0, v)))
    circ = sk.sketchCurves.sketchCircles
    circ.addByCenterRadius(c, r_out * CM)
    if r_in > 0:
        circ.addByCenterRadius(c, r_in * CM)
        prof = [sk.profiles.item(k) for k in range(sk.profiles.count)
                if sk.profiles.item(k).profileLoops.count == 2][0]
    else:
        prof = sk.profiles.item(0)
    return _signed_extrude(comp, prof, (a1 - a0) * s, op, name)


def prism_y(comp, xz, y_half, name, op=NEWB):
    """Polygon in the XZ plane (x, z coordinates from the ground) extruded symmetrically in Y."""
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = name
    sp = [to_sk(sk, x, 0, z + SHIFT[0]) for x, z in xz]
    for k in range(len(sp)):
        sk.sketchCurves.sketchLines.addByTwoPoints(sp[k], sp[(k + 1) % len(sp)])
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), op)
    inp.setSymmetricExtent(V('%g mm' % (2 * y_half)), True)
    if op == CUT:
        inp.participantBodies = [b for b in comp.bRepBodies]
    f = ext.add(inp)
    if op == NEWB:
        f.bodies.item(0).name = name
    return f


def pattern(comp, feats, n):
    col = adsk.core.ObjectCollection.create()
    for f in feats:
        col.add(f)
    cp = comp.features.circularPatternFeatures
    inp = cp.createInput(col, comp.zConstructionAxis)
    inp.quantity = V(str(n))
    inp.totalAngle = V('360 deg')
    inp.isSymmetric = False
    return cp.add(inp)


def hole_frame(comp):
    """Plane through the origin tilted 45 degrees around X: perpendicular to the axis of the hole at 90 degrees.
    Returns (plane, direction of its normal relative to d = (0, .707, .707))."""
    pin = comp.constructionPlanes.createInput()
    pin.setByAngle(comp.xConstructionAxis, V('-45 deg'), comp.xYConstructionPlane)
    cpl = comp.constructionPlanes.add(pin)
    return cpl, (1.0 if cpl.geometry.normal.y > 0 else -1.0)


def axis_feat(comp, frame, t0, t1, r_out, op, name):
    """Cylinder coaxial with the hole at 90 degrees, from t0 to t1 (t from the hole centre on the wall,
    positive outwards). The hole centre is (R_MID + HOLE_Z)*S2 away from the frame plane."""
    cpl, sgn = frame
    dist = (R_MID + HOLE_Z) * S2
    pin = comp.constructionPlanes.createInput()
    pin.setByOffset(cpl, V('%g mm' % ((dist + t0) * sgn)))
    pl = comp.constructionPlanes.add(pin)
    sk = comp.sketches.add(pl)
    sk.name = name
    sk.sketchCurves.sketchCircles.addByCenterRadius(to_sk(sk, 0, R_MID + S2 * t0, HOLE_Z + S2 * t0), r_out * CM)
    return _signed_extrude(comp, sk.profiles.item(0), (t1 - t0) * sgn, op, name)


def new_comp(name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ


def matrix(angle_deg, z):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(angle_deg), adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
    m.translation = adsk.core.Vector3D.create(0, 0, z * CM)
    return m


# ---------- joints ----------
def top_joint(comp, z_top):
    """Keys on the male spigot + gasket seat on the inner step."""
    lug = box(comp, SP_R_IN, -LUG_W / 2, z_top + SP_H, SP_R_OUT, LUG_W / 2, z_top + SP_H + LUG_H, 'key', JOIN)
    if N_LUGS > 1:
        pattern(comp, [lug], N_LUGS)
    ring(comp, GS_R_IN, GS_R_OUT, z_top, z_top - GS_DEPTH, 'gasket_seat', CUT)


def socket_pockets(comp, z_bottom):
    """Indexing pockets in the ceiling of the female groove."""
    z = z_bottom + GR_DEPTH
    f = box(comp, SP_R_IN - TOL, -POCK_W / 2, z, SP_R_OUT + TOL, POCK_W / 2, z + POCK_D, 'index_pocket', CUT)
    pattern(comp, [f], N_SLOTS)


SOCKET = [(SP_R_IN - TOL, 0), (SP_R_IN - TOL, GR_DEPTH), (SP_R_OUT + TOL, GR_DEPTH), (SP_R_OUT + TOL, 0)]


# ---------- module ----------
def build_module(comp):
    z_ch = H - ZONE_H - (R_IN - R_THICK)
    pts = [(R_OUT, 0), (R_OUT, H),
           (SP_R_OUT, H), (SP_R_OUT, H + SP_H), (SP_R_IN, H + SP_H), (SP_R_IN, H),
           (R_THICK, H), (R_THICK, H - ZONE_H), (R_IN, z_ch),
           (R_IN, ZONE_H), (R_THICK, ZONE_H), (R_THICK, 0)] + SOCKET
    revolve(comp, pts, 'Module')
    top_joint(comp, H)
    socket_pockets(comp, 0.0)

    s2 = math.sqrt(0.5)

    # drip tab above the hole (+Y side), profile in the YZ plane. Its lower edge sits above
    # the flange seat: the seat's top generatrix is the line z = y + HOLE_Z - R_MID + CB_R*sqrt(2).
    sk = comp.sketches.add(comp.yZConstructionPlane)
    sk.name = 'drip_tab'
    y_wall = R_IN + 0.3
    z_top = y_wall + HOLE_Z - R_MID + CB_R * math.sqrt(2) + TAB_GAP
    prof = [(y_wall, z_top + 8.5), (y_wall - 12.0, z_top + 2.5), (y_wall - 12.0, z_top), (y_wall, z_top)]
    sp = [to_sk(sk, 0, y, z) for y, z in prof]
    for i in range(4):
        sk.sketchCurves.sketchLines.addByTwoPoints(sp[i], sp[(i + 1) % 4])
    ext = comp.features.extrudeFeatures
    inp = ext.createInput(sk.profiles.item(0), JOIN)
    inp.setSymmetricExtent(V('%g mm' % TAB_W), True)
    tabf = ext.add(inp)

    fr = hole_frame(comp)
    slvf = axis_feat(comp, fr, SLV_T0, T_FACE, SLV_R, JOIN, 'sleeve_45')              # sleeve
    holef = axis_feat(comp, fr, SLV_T0 - 2, 45.0, HOLE_D / 2, CUT, 'hole_45')         # Ø50 through hole
    cbf = axis_feat(comp, fr, T_FACE, T_FACE + CB_LEN, CB_R, CUT, 'flange_seat')     # flange seat
    pattern(comp, [tabf, slvf, holef, cbf], N_HOLES)


occ_mod = new_comp('Module')
mod = occ_mod.component
step('module', lambda: build_module(mod))

occ_gk = new_comp('TPU_gasket')
gk = occ_gk.component
step('TPU gasket', lambda: ring(gk, GS_R_IN + GK_CLR, GS_R_OUT - GK_CLR, -GS_DEPTH, GK_PROUD, 'TPU_gasket'))


# ---------- pot and substrate in the 90-degree hole of the first module ----------
# Coordinates along the hole axis: s (outwards, 0 = flange seating face) and rho (radial).
S2 = math.sqrt(0.5)
HOLE_C = (R_MID, HOLE_Z)                  # hole centre on the wall (y, z), plane x = 0
D_AX = (S2, S2)                           # hole axis (y, z): outwards and upwards
E_RAD = (S2, -S2)                         # radial direction in the YZ plane


T_FL = T_FACE          # the flange rests on the sleeve face


def ax_pt(rho, s):
    """World point (x, y, z) for coordinates (rho, s) on the axis of the hole at 90 degrees."""
    t = T_FL + s
    return (0.0, HOLE_C[0] + t * D_AX[0] + rho * E_RAD[0], HOLE_C[1] + t * D_AX[1] + rho * E_RAD[1])


def revolve_on_hole(comp, rs, name, arc=None):
    """Revolves a (rho, s) profile around the hole axis; arc = (start, middle, end)."""
    sk = comp.sketches.add(comp.yZConstructionPlane)
    sk.name = name
    axis = sk.sketchCurves.sketchLines.addByTwoPoints(to_sk(sk, *ax_pt(0, -NP_H - 20)),
                                                      to_sk(sk, *ax_pt(0, NP_FLANGE_T + 20)))
    axis.isConstruction = True
    sp = [to_sk(sk, *ax_pt(r, s)) for r, s in rs]
    for k in range(len(sp) - (1 if arc else 0)):
        sk.sketchCurves.sketchLines.addByTwoPoints(sp[k], sp[(k + 1) % len(sp)])
    if arc:
        a0, am, a1 = [to_sk(sk, *ax_pt(r, s)) for r, s in arc]
        sk.sketchCurves.sketchArcs.addByThreePoints(a0, am, a1)
    rev = comp.features.revolveFeatures
    inp = rev.createInput(sk.profiles.item(0), axis, NEWB)
    inp.setAngleExtent(False, V('360 deg'))
    f = rev.add(inp)
    f.bodies.item(0).name = name
    return f


def build_pots():
    pot = new_comp('Pot_2in').component
    r_in_top = NP_FLANGE_R - 8.0
    revolve_on_hole(pot, [(0, -NP_H), (NP_BOT_R, -NP_H), (NP_TOP_R, 0), (NP_FLANGE_R, 0),
                          (NP_FLANGE_R, NP_FLANGE_T), (r_in_top, NP_FLANGE_T),
                          (NP_BOT_R - NP_WALL, -NP_H + NP_WALL), (0, -NP_H + NP_WALL)], 'Net_pot_2in')
    fill = new_comp('Clay_pebbles').component
    r_fill = (NP_BOT_R - NP_WALL) + (r_in_top - (NP_BOT_R - NP_WALL)) * (NP_H - NP_WALL) / (NP_H - NP_WALL + NP_FLANGE_T)
    revolve_on_hole(fill, [(0, -NP_H + NP_WALL), (NP_BOT_R - NP_WALL - 0.05, -NP_H + NP_WALL),
                           (r_fill - 0.05, 0), (0, 0)], 'Clay_pebbles')
    # locking ring (printed): fills the seat beyond the flange up to the outer surface of the
    # tower, so the seat leaves no window between outside and inside; it also holds the pot in place.
    gh = new_comp('Pot_ring').component
    fr = hole_frame(gh)
    axis_feat(gh, fr, T_FACE + NP_FLANGE_T + 0.5, T_FACE + CB_LEN, CB_R - 0.2, NEWB, 'Pot_ring')
    ring(gh, R_OUT, R_OUT + 100, -20.0, H + 20, 'outer_trim', CUT)
    axis_feat(gh, fr, T_FACE, T_FACE + CB_LEN + 5, r_in_top, CUT, 'ring_opening')
    return pot, fill, gh


pots = step('pots and substrate', build_pots)

# ---------- single parts (built already in place) ----------
def build_base():
    c = new_comp('Rotating_base').component
    # funnel drip edge: the film running down the wall (r = R_THICK) follows the cone and drips
    # at r = DRIP_R above the filter, away from the slewing ring (r >= SLEW_R_IN). ~48 degree cone: printable.
    slope = (BASE_H - 2 - (DRIP_LIP + 2)) / (R_THICK - DRIP_R)
    z_under = DRIP_LIP + slope * (R_THICK - DRIP_R - 2.5)
    pts = [(R_THICK, 0), (GEAR_R, 0), (GEAR_R, GEAR_H), (R_OUT, GEAR_H), (R_OUT, BASE_H),
           (SP_R_OUT, BASE_H), (SP_R_OUT, BASE_H + SP_H), (SP_R_IN, BASE_H + SP_H), (SP_R_IN, BASE_H),
           (R_THICK, BASE_H), (R_THICK, BASE_H - 2), (DRIP_R, DRIP_LIP + 2), (DRIP_R, DRIP_LIP),
           (DRIP_R + 2.5, DRIP_LIP), (R_THICK, z_under)]
    revolve(c, pts, 'Rotating_base_ring_gear', Z_BASE)
    top_joint(c, Z_BASE + BASE_H)
    return c


def build_cap():
    c = new_comp('Top_cap').component
    pts = [(R_OUT, 0), (R_OUT, CAP_H), (BUSH_R_OUT + 0.1, CAP_H), (BUSH_R_OUT + 0.1, CAP_H - 5),
           (R_THICK, CAP_H - 5), (R_THICK, 0)] + SOCKET
    revolve(c, pts, 'Top_cap', Z_CAP)
    socket_pockets(c, Z_CAP)
    return c


def build_bushing():
    c = new_comp('Bushing').component
    ring(c, TUBE_R_OUT + 0.1, BUSH_R_OUT, Z_CAP + CAP_H - BUSH_H, Z_CAP + CAP_H, 'PTFE_bushing')
    ring(c, TUBE_R_OUT + 0.1, BUSH_R_OUT + 4, Z_CAP + CAP_H, Z_CAP + CAP_H + 2, 'Bushing_flange', JOIN)
    return c


def build_sprinkler():
    """Fixed sprinkler on the tube, inside the top module: water leaves the cross holes of the tube
    inside the collar and the radial nozzles towards the inner wall, which turns in front of the nozzles."""
    c = new_comp('Sprinkler').component
    z0 = Z_CAP + IRR_Z
    ring(c, TUBE_R_OUT, IRR_R, z0, z0 + IRR_H, 'Sprinkler_collar')
    f = cyl(c, 'x', 0, z0 + IRR_H / 2, NOZ_R, IRR_R - 0.5, IRR_R + NOZ_L, 'Nozzle')
    pattern(c, [f], NOZ_N)
    return c


def build_tank():
    c = new_comp('Commercial_tank').component
    pts = [(0, 0), (TANK_R, 0), (TANK_R, TANK_H), (TANK_R - TANK_T, TANK_H),
           (TANK_R - TANK_T, TANK_T), (0, TANK_T)]
    revolve(c, pts, 'Tank_24L')
    return c


def build_lid():
    c = new_comp('Tank_lid').component
    ring(c, TUBE_R_OUT + 1, LID_R, Z_LID, Z_LID + LID_T, 'Adapter_lid')
    for r, n in LID_HOLES:                                    # return holes under the filter
        f = ring(c, 0, LID_HOLE_R, Z_LID - 1, Z_LID + LID_T + 1, 'return_hole', CUT, cx=r)
        pattern(c, [f], n)
    ring(c, RIM_R[0], RIM_R[1], Z_LID + LID_T, Z_LID + LID_T + RIM_H, 'containment_rim', JOIN)
    return c


def build_filter():
    c = new_comp('Filter').component
    ring(c, TUBE_R_OUT + 2, FILTER_R, Z_SLEW, Z_SLEW + FILTER_H, 'Sponge_filter')
    return c


def build_slewing_ring():
    c = new_comp('Slewing_ring').component
    ring(c, SLEW_R_IN, SLEW_R_OUT, Z_SLEW, Z_SLEW + SLEW_H, 'Stainless_slewing_ring')
    return c


def build_drive():
    c = new_comp('Rotation_drive').component
    px = GEAR_R + PINION_R
    ring(c, 0, PINION_R, Z_BASE, Z_BASE + GEAR_H, 'Pinion', cx=px)
    z_m = Z_BASE + GEAR_H + 2
    box(c, px - 21, -21, z_m, px + 21, 21, z_m + 48, 'NEMA17')
    box(c, px + 21, -21, Z_SLEW, px + 29, 21, z_m + 48, 'Motor_mount')
    return c


def build_tube():
    c = new_comp('Center_tube').component
    top = Z_CAP + CAP_H + 5
    ring(c, TUBE_R_IN, TUBE_R_OUT, 50.0, top, 'PP_tube_D20')
    ring(c, 0, TUBE_R_OUT, top, top + 3, 'Tube_cap')          # water only comes out of the sprinkler
    return c


def build_pump():
    c = new_comp('Pump').component
    box(c, -30, -25, TANK_T, 30, 25, 50.0, 'Pump_12V')
    return c


def build_plate():
    c = new_comp('Base_plate').component
    x0, y0, x1, y1, t = PLATE
    box(c, x0, y0, -t, x1, y1, 0.0, 'Base_plate')
    return c


# ---------- Z column (diagram A: 7 column + GT2, 8 carriage, 9 LED strip, 10 panel) ----------
XF, XB = COL_X - 10, COL_X + 10          # profile face towards the tower / rear face
Z_PULLEY = 38.5                          # motor pulley axis (from the ground)
Z_IDLER = COL_H - 25                     # idler pulley axis


def build_column():
    c = new_comp('Z_column').component
    box(c, XF - 12, -50, 0.0, XB + 42, 50, 6.0, 'Column_foot')
    box(c, XF, -20, 6.0, XB, 20, COL_H, 'Profile_2040_Vslot')
    # idler at the top: rear plate + two cheeks + idler pulley
    box(c, XB, -9, COL_H - 50, XB + 6, 9, COL_H, 'Idler_mount')
    for s in (1, -1):
        box(c, XB + 6, 6 * s, COL_H - 50, BELT_X + 12, 9 * s, COL_H, 'Idler_cheek')
    cyl(c, 'y', BELT_X, Z_IDLER, GT2_PULLEY_R, -5, 5, 'Idler_pulley')
    box(c, XF + 4, -30, 80.0, XB - 4, -21, 95.0, 'Z_endstop')
    return c


def build_z_motor():
    c = new_comp('Z_motor').component
    box(c, XB - 5, 20, 15.0, XB + 37, 23, 60.0, 'NEMA17_bracket')
    box(c, XB - 5, 23, Z_PULLEY - 21, XB + 37, 71, Z_PULLEY + 21, 'NEMA17_Z')
    cyl(c, 'y', BELT_X, Z_PULLEY, 2.5, 5, 23, 'Shaft')
    cyl(c, 'y', BELT_X, Z_PULLEY, GT2_PULLEY_R, -5, 5, 'GT2_pulley_20T')
    return c


def build_belt():
    c = new_comp('GT2_belt').component
    r = GT2_PULLEY_R
    box(c, BELT_X - r, -3, Z_PULLEY, BELT_X - r + 1.4, 3, Z_IDLER, 'Carriage_run')
    box(c, BELT_X + r - 1.4, -3, Z_PULLEY, BELT_X + r, 3, Z_IDLER, 'Return_run')
    return c


def build_led_strip():
    c = new_comp('LED_strip').component
    box(c, XB, 8, 70.0, XB + 1.5, 18, COL_H - 60, 'WS2812_strip')
    return c


def build_carriage():
    c = new_comp('Camera_carriage').component
    cz = CAM_Z
    box(c, XF - 8, -38, cz - 45, XF, 38, cz + 45, 'Carriage_plate')
    for sy in (32, -32):                         # 4 Ø24 V-slot wheels on the side faces of the profile
        for dz in (32, -32):
            cyl(c, 'x', sy, cz + dz, 2.5, XF, XF + 4, 'Wheel_axle')
            cyl(c, 'x', sy, cz + dz, 12.0, XF + 4, XF + 16, 'Vslot_wheel')
    box(c, XF - 8, 44, cz - 20, BELT_X - 2, 48, cz + 20, 'Carriage_side')
    box(c, XB + 6, -8, cz - 15, BELT_X - 1, 44, cz + 15, 'Belt_clamp')
    box(c, R_OUT + CAM_DIST + 28, -10, cz - 10, XF - 8, 10, cz + 10, 'Arm')
    cyl(c, 'y', R_OUT + CAM_DIST + 30, cz, 9.0, -24, 24, 'Tilt_joint')
    box(c, R_OUT + CAM_DIST + 4, -24, cz - 24, R_OUT + CAM_DIST + 28, 24, cz + 24, 'Camera_box')
    cyl(c, 'x', 0, cz, 8.0, R_OUT + CAM_DIST, R_OUT + CAM_DIST + 4, 'Lens')
    return c


def build_led_ring():
    c = new_comp('LED_ring').component
    cyl(c, 'x', 0, CAM_Z, 30.0, R_OUT + CAM_DIST, R_OUT + CAM_DIST + 4, 'LED_ring', r_in=13.0)
    return c


def build_status_panel():
    c = new_comp('Status_panel').component
    box(c, XF - 10, -45, COL_H, XB + 10, 45, COL_H + 55, 'Status_panel')
    c2 = new_comp('Ready_indicator').component
    cyl(c2, 'y', COL_X, COL_H + 27.5, 18.0, -48, -45, 'Ready_LED', r_in=12.0)
    return c


# ---------- electronics box ----------
def build_electronics():
    c = new_comp('Electronics_box').component
    box(c, EL_X0, -EL_Y, 0.0, EL_X1, EL_Y, EL_H, 'Enclosure')
    box(c, EL_X0 + EL_T, -EL_Y + EL_T, EL_T, EL_X1 - EL_T, EL_Y - EL_T, EL_H + 1, 'Cavity', CUT)
    for xv in (285.0, 315.0, 345.0, 375.0):                  # ventilation slots on the sides
        for y0, y1 in ((-EL_Y - 1, -EL_Y + EL_T + 1), (EL_Y - EL_T - 1, EL_Y + 1)):
            box(c, xv, y0, 35.0, xv + 8, y1, 75.0, 'Vent', CUT)
    for yg in (-40.0, 0.0, 40.0):                            # cable glands towards the column
        cyl(c, 'x', yg, 52.0, 7.0, EL_X1 - EL_T - 1, EL_X1 + 1, 'Cable_gland', op=CUT)
    prism_y(c, [(EL_X0 - 5, EL_H), (EL_X1 + 5, EL_H), (EL_X1 + 5, EL_H + EL_ROOF[1]),
                (EL_X0 - 5, EL_H + EL_ROOF[0])], EL_Y + 5, 'Sloped_roof')
    box(c, EL_X0 + 10, -70, EL_T, EL_X1 - 10, 70, EL_T + 3, 'Mounting_plate')

    s = new_comp('Electronics_boards').component
    box(s, 268, -65, 12.0, 353, -9, 13.6, 'Raspberry_Pi_5')
    box(s, 290, -57, 13.6, 330, -17, 25.0, 'Heatsink_fan')
    box(s, 268, 10, 12.0, 323, 38, 13.6, 'ESP32')
    box(s, 335, 5, 12.0, 405, 60, 13.6, 'Power_board')
    for xd in (345.0, 370.0):
        box(s, xd, 15, 13.6, xd + 15, 35, 25.0, 'TMC2209')
    return c


SHIFT[0] = -Z_MOD0
parts = {}
for name, fn in [('rotating_base', build_base), ('top_cap', build_cap), ('bushing', build_bushing),
                 ('sprinkler', build_sprinkler), ('tank', build_tank),
                 ('tank_lid', build_lid), ('filter', build_filter), ('slewing_ring', build_slewing_ring),
                 ('rotation_drive', build_drive), ('tube', build_tube), ('pump', build_pump),
                 ('plate', build_plate), ('z_column', build_column), ('z_motor', build_z_motor),
                 ('gt2_belt', build_belt), ('led_strip', build_led_strip), ('carriage', build_carriage),
                 ('led_ring', build_led_ring), ('status_panel', build_status_panel), ('electronics_box', build_electronics)]:
    parts[name] = step(name, fn)

# ---------- module and gasket instances ----------
def place_all():
    for i in range(1, N_MOD):
        root.occurrences.addExistingComponent(mod, matrix(ROT_STEP * i, H * i))
    for k in range(1, N_MOD + 1):
        root.occurrences.addExistingComponent(gk, matrix(0.0, H * k))
    if pots:
        for i in range(N_MOD):
            for j in range(N_HOLES):
                if i == 0 and j == 0:
                    continue          # the first instance is already in the 90-degree hole of the first module
                for comp in pots:
                    root.occurrences.addExistingComponent(comp, matrix(ROT_STEP * i + 360.0 / N_HOLES * j, H * i))
step('instances: %d modules (+%g degrees each), %d gaskets, %d pots with clay pebbles and locking ring' % (
    N_MOD, ROT_STEP, N_MOD + 1, N_MOD * N_HOLES), place_all)

# ---------- appearance ----------
_base_app = []


def base_appearance():
    if _base_app:
        return _base_app[0]
    for lib in app.materialLibraries:
        try:
            apps = lib.appearances
        except:
            continue
        for i in range(apps.count):
            a = apps.item(i)
            if 'plast' not in a.name.lower():
                continue
            for j in range(a.appearanceProperties.count):
                if adsk.core.ColorProperty.cast(a.appearanceProperties.item(j)):
                    _base_app.append(a)
                    return a
    return None


def color(comp, name, rgb):
    a = design.appearances.itemByName(name)
    if not a:
        a = design.appearances.addByCopy(base_appearance(), name)
        props = a.appearanceProperties
        cp = adsk.core.ColorProperty.cast(props.itemById('opaque_albedo')) if props.itemById('opaque_albedo') else None
        if not cp:
            for j in range(props.count):
                cp = adsk.core.ColorProperty.cast(props.item(j))
                if cp:
                    break
        cp.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
    for b in comp.bRepBodies:
        b.appearance = a


def paint():
    cols = {'Module': (35, 75, 45), 'TPU_gasket': (230, 110, 30), 'Rotating_base': (45, 45, 48),
            'Top_cap': (45, 45, 48), 'Commercial_tank': (95, 95, 100),
            'Tank_lid': (60, 60, 64), 'Filter': (40, 80, 200), 'Slewing_ring': (185, 185, 190),
            'Rotation_drive': (25, 25, 25), 'Center_tube': (225, 225, 220), 'Pump': (30, 30, 30),
            'Bushing': (235, 235, 230), 'Sprinkler': (40, 110, 200),
            'Base_plate': (165, 135, 95), 'Z_column': (190, 190, 195), 'Z_motor': (25, 25, 25),
            'GT2_belt': (15, 15, 15), 'LED_strip': (240, 240, 240), 'Camera_carriage': (30, 30, 32),
            'LED_ring': (245, 245, 245), 'Status_panel': (30, 30, 32),
            'Pot_2in': (20, 20, 20), 'Clay_pebbles': (150, 90, 55), 'Pot_ring': (35, 75, 45),
            'Ready_indicator': (40, 200, 80), 'Electronics_box': (205, 205, 210),
            'Electronics_boards': (20, 120, 60)}
    for occ in root.occurrences:
        c = occ.component
        if c.name in cols:
            color(c, 'Tower_' + c.name, cols[c.name])
            cols.pop(c.name)
step('colors', paint)


def hide_helpers():
    for comp in design.allComponents:
        comp.isSketchFolderLightBulbOn = False
        comp.isConstructionFolderLightBulbOn = False
step('sketches and construction planes hidden', hide_helpers)


def build_section():
    """Hidden 'Section' component: copy of the water-circuit parts cut on the plane x = 0,
    which contains the axis of the 90-degree hole of module 1. Turn it on and hide the rest to see inside."""
    tbm = adsk.fusion.TemporaryBRepManager.get()
    half = tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        adsk.core.Point3D.create(50, 0, 0), adsk.core.Vector3D.create(1, 0, 0),
        adsk.core.Vector3D.create(0, 1, 0), 100, 300, 400))
    keep = {'Module:1', 'Module:5', 'Rotating_base:1', 'Top_cap:1', 'Tank_lid:1', 'Filter:1',
            'Slewing_ring:1', 'Pot_2in:1', 'Clay_pebbles:1', 'Pot_ring:1', 'Sprinkler:1', 'Center_tube:1',
            'Bushing:1', 'TPU_gasket:1', 'TPU_gasket:5', 'TPU_gasket:6', 'Commercial_tank:1'}
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    sec = occ.component
    sec.name = 'Section'
    bf = sec.features.baseFeatures.add()
    bf.startEdit()
    for o in list(root.occurrences):
        if o.name not in keep:
            continue
        for b in o.component.bRepBodies:
            t = tbm.copy(b)
            tbm.transform(t, o.transform2)
            tbm.booleanOperation(t, half, adsk.fusion.BooleanTypes.IntersectionBooleanType)
            if t.volume <= 0:
                continue
            nb = sec.bRepBodies.add(t, bf)
            nb.name = o.name.replace(':', '_') + '_sec'
            nb.appearance = b.appearance
    bf.finishEdit()
    occ.isLightBulbOn = False
step('water circuit section (hidden component)', build_section)

# ---------------- CHECKS ----------------
b = mod.bRepBodies.item(0)
log.append('module: volume=%.1f cm3 (~%.0f g PETG), faces=%d' % (b.volume, b.volume * 1.27, b.faces.count))
for f in b.faces:
    g = f.geometry
    if g.surfaceType == adsk.core.SurfaceTypes.CylinderSurfaceType and abs(g.radius * 10 - HOLE_D / 2) < 1e-3:
        fb = f.boundingBox
        ang = math.degrees(math.atan2(fb.minPoint.y + fb.maxPoint.y, fb.minPoint.x + fb.maxPoint.x)) % 360
        log.append('  hole: axis %.1f deg from Z, at %.0f deg, z=%.1f..%.1f' % (
            math.degrees(math.acos(abs(g.axis.z))), ang, fb.minPoint.z * 10, fb.maxPoint.z * 10))

tbm = adsk.fusion.TemporaryBRepManager.get()


def inter(body_a, body_b, m):
    a = tbm.copy(body_a)
    c = tbm.copy(body_b)
    tbm.transform(c, m)
    try:
        tbm.booleanOperation(a, c, adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return a.volume
    except:
        return 0.0


res = ['%d: %.3f' % (a, inter(b, b, matrix(a, H))) for a in (0, 30, 60, 90, 120, 15, 45)]
log.append('module-module interference cm3 (0 at multiples of 30, >0 at 15/45): ' + '; '.join(res))
g = gk.bRepBodies.item(0)
# in the gasket frame z=0 is the joint plane: the module above starts at z=0,
# the one below is shifted by -H
log.append('gasket: overlap with the module above %.3f cm3 (= intended compression), with the module below %.3f cm3 (must be 0)' % (
    inter(g, b, matrix(0, 0)), inter(g, b, matrix(0, -H))))


def comp_inter(na, nb):
    ca, cb = design.allComponents.itemByName(na), design.allComponents.itemByName(nb)
    ident = adsk.core.Matrix3D.create()
    return sum(inter(x, y, ident) for x in ca.bRepBodies for y in cb.bRepBodies)


chk = []
for na, nb in [('Camera_carriage', 'Z_column'), ('Camera_carriage', 'LED_strip'),
               ('Camera_carriage', 'Z_motor'), ('LED_ring', 'Camera_carriage'), ('Z_motor', 'Z_column'),
               ('Status_panel', 'Z_column'), ('Electronics_box', 'Z_column'),
               ('Electronics_box', 'Commercial_tank'), ('Electronics_box', 'Tank_lid'),
               ('Electronics_boards', 'Electronics_box'), ('Pot_2in', 'Module'), ('Pot_ring', 'Module'), ('Pot_ring', 'Pot_2in'),
               ('Clay_pebbles', 'Module'), ('Rotating_base', 'Slewing_ring'), ('Rotating_base', 'Filter'),
               ('Rotating_base', 'Tank_lid'), ('Filter', 'Tank_lid'),
               ('Slewing_ring', 'Tank_lid'), ('Bushing', 'Top_cap'), ('Bushing', 'Center_tube'),
               ('Sprinkler', 'Center_tube'), ('Sprinkler', 'Top_cap'), ('Center_tube', 'Filter'),
               ('Center_tube', 'Tank_lid'), ('Center_tube', 'Rotating_base')]:
    v = comp_inter(na, nb)
    chk.append('%s/%s %.3f' % (na, nb, v))
log.append('interferences (cm3, expected 0): ' + '; '.join(chk))
log.append('carriage clamp on the belt (expected >0): %.3f cm3' % comp_inter('Camera_carriage', 'GT2_belt'))
if pots:
    t_inner = (R_IN - R_MID) / S2                 # t where the hole axis crosses the inner wall
    inside = max(0.0, t_inner - (T_FL - NP_H))
    log.append('pot: flange on the sleeve face at t=%.1f mm; inside the tower for %.1f mm out of %.0f, '
               'bottom at r=%.1f, z=%.1f (module)' % (T_FL, inside, NP_H, math.hypot(*ax_pt(0, -NP_H)[:2]),
                                                    ax_pt(0, -NP_H)[2]))
    # drop from the tip of the drip tab: falls vertically from (y_tip, z_tip); where does it hit the flange?
    y_tip = R_IN + 0.3 - 12.0
    tf = T_FL + NP_FLANGE_T                       # top face of the flange
    rho = (R_MID + S2 * tf - y_tip) / S2          # distance from the axis, up and inwards, on the face
    log.append('drip tab drop: falls at r=%.1f and hits the flange %.1f mm from the axis '
               '(pot opening r=%.1f, flange r=%.1f) and slides towards the centre of the pot' % (
                   y_tip, rho, NP_FLANGE_R - 8.0, NP_FLANGE_R))
log.append('drip edge: lip at r=%.0f, filter up to r=%.0f, containment rim at r=%.0f-%.0f, slewing ring from r=%.0f' % (
    DRIP_R, FILTER_R, RIM_R[0], RIM_R[1], SLEW_R_IN))
roof_at_cam = EL_H + EL_ROOF[0] + (EL_ROOF[1] - EL_ROOF[0]) * (R_OUT + CAM_DIST + 28 - EL_X0) / (EL_X1 - EL_X0)
log.append('camera: lowest height ~%.0f mm (above the electronics box roof), lowest hole at %.0f mm, '
           'LED ring - tower distance %.0f mm, foliage clear up to r=%.0f, electronics box from r=%.0f' % (
               roof_at_cam + 24 + 5, Z_MOD0 + HOLE_Z, CAM_DIST, R_OUT + 150, EL_X0))
bb = root.boundingBox
log.append('overall size mm: x[%.0f,%.0f] y[%.0f,%.0f] z[%.0f,%.0f]' % tuple(
    v * 10 for v in (bb.minPoint.x, bb.maxPoint.x, bb.minPoint.y, bb.maxPoint.y, bb.minPoint.z, bb.maxPoint.z)))
log.append('heights from the ground: tank lid %.0f, rotating base %.0f, first module %.0f, top cap %.0f mm '
           '(the model origin is the base of the first module, ground at z=%.0f)' % (Z_LID, Z_BASE, Z_MOD0, Z_CAP, -Z_MOD0))
for occ in root.occurrences:
    if occ.component.name in ('Module', 'TPU_gasket'):
        obb = occ.boundingBox
        log.append('  %s z=%.1f..%.1f' % (occ.name, obb.minPoint.z * 10, obb.maxPoint.z * 10))

app.activeViewport.fit()
print('\n'.join(log))
