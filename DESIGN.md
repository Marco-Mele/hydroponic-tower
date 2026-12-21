# Design document: automated vertical hydroponic tower

The project's reference document: the original specification, the technical review, and the proposed improvements.
Last updated: 2026-10-02. The numbers are order-of-magnitude estimates and still need checking against the real components.

---

## 1. Original specification

**Goal:** a vertical, modular, rotating hydroponic tower, modelled in CAD for FDM 3D printing (max 256 x 256 x 256 mm per part), with an independent linear Z axis that moves a camera (e.g. ESP32-CAM) to monitor the fruit.

### Tower modules (rotating cylinder)
- Stackable cylinders with a male/female fit, 0.2-0.3 mm clearance.
- Module height 150 mm.
- 4 pot seats per module, 90 degrees apart.
- 50 mm holes for standard 2" net pots, tilted upwards by 45 degrees from vertical (keeps water from spilling out).
- Minimum wall 3.5 mm ("4 perimeters") for watertightness.
- Hollow central channel for the water tube, from the tank to the top.

### Fixed base and rotation
- Height 120 mm, max outer diameter 240 mm.
- Static tank for the nutrient solution + housing for the rotation system.
- Tower on a slewing ring with steel bearings (608zz series); ring gear at the bottom of the first module.
- NEMA 17 stepper motor (42 x 42 mm flange) in its own seat, pinion on the ring gear, 90-degree steps.

### Inspection system (external Z axis)
- Linear guide column about 1000 mm tall, next to the tower.
- Motorised camera carriage, fixed framing at 200 mm from the outer surface of the tower.
- Z motion: 6 mm GT2 timing belt + a second stepper.
- LED panel at the top to signal a detection ("ready to harvest").

### Hydraulics
- 12 V DC submersible pump in the base tank.
- Rated head (Hmax) of at least 1.5-2 m (hydrostatics, P = rho g h); water is pushed up the central tube to the sprinkler in the top cap.

---

## 2. Problems to solve (high priority)

1. **Wall thickness vs perimeters.** 4 perimeters with a 0.4 mm nozzle give ~1.6-1.8 mm, not 3.5 mm (that would take ~8 perimeters).
   - 2-2.4 mm (5-6 perimeters) is enough for watertightness, with PETG or ASA, calibrated flow, 100% infill on the base and bottoms.
   - Keep 3.5 mm only on joints and bushings.
   - Water flows by gravity; there is no pressure to contain.

2. **Water path to the roots not defined.** If the sprinkler pours into the centre, the water falls without touching the roots.
   - Sprinkler that aims the water at the inner wall (water film).
   - Printed tab/gutter above each pot that collects the film and directs it into the inner opening of the pot.
   - Small step on the lower edge of each hole so the water does not run along the net pot to the outside.

3. **Tank too small.** Base Ø240 x 120 mm: about 2.5-3 L usable (after motor, slewing ring and pump). 24 plants can use a few litres a day: it empties in less than a day and pH and EC swing.
   - External 15-30 L tank with a return line, or automatic top-up from a jerrycan through a float valve.
   - Level sensor.

4. **Bearings and ring gear in the wet zone.** Chrome steel 608zz bearings corrode in the nutrient solution.
   - Slewing ring and ring gear above the splash zone, with a drip ring (labyrinth).
   - Or stainless/hybrid bearings, or a commercial slewing ring (200-250 mm stainless lazy Susan).
   - With ~1 m of tower a guide is also needed at the top: fixed central shaft/tube with a bushing in the cap.

5. **The modules do not transmit torque.** A joint with 0.2-0.3 mm clearance is not enough.
   - Keys or an anti-rotation bayonet (which also keeps the pots aligned).
   - Gasket (O-ring or TPU) between modules, male end facing up so the water inside never meets the gap.

6. **Missing dimensions / spacing between pots.** The tower diameter is missing.
   - 2" net pot at 45 degrees: the ellipse on the wall is ~70 mm tall.
   - 4 coplanar pots + central tube: inner diameter at least ~150-180 mm, otherwise the roots collide.
   - Consider a vertical spiral offset (~37 mm per pot).
   - The 45-degree sleeve can be printed without supports (overhang right at the 45-degree limit).

7. **Plant size vs the camera's 200 mm.** Strawberries/basil can stick out 150-250 mm; a carriage at 200 mm may hit the leaves.
   - Define the maximum foliage radius; move the distance to 250-300 mm.
   - If the "fruit" are tomatoes/peppers, 45-degree pots and plastic walls cannot hold the weight. Good fits: strawberries, lettuce, herbs.

---

## 3. Other improvements

### Mechanics
- A 1 m Z column cannot be printed: 2020/2040 aluminium profile with a V-slot carriage or an MGN12 rail.
- A GT2 belt is back-drivable: with the motor off the carriage drops. Use holding current, a counterweight or a T8 lead screw; endstop and homing.
- Tower and column on a single base plate: keeps the camera distance constant and adds stability.
- Hall sensor + magnet for the rotation home (the stepper is open loop).
- Drive: ~200 mm ring gear (module 2, ~100 teeth) + 20-tooth pinion = 1:5. Alternatively a GT2 belt loop around the base (quieter, tolerates printing inaccuracies).
- The 240 mm base fits the 256 mm bed, but with skirt/brim/purge the margin is minimal: consider splitting it in two parts.
- Total height: base 120 mm + N x 150 mm (6 modules ~1020 mm, right at the 1000 mm column limit).

### Hydraulics
- With ~1 m of tower the hydrostatic pressure is only ~10 kPa: the real requirement is the **flow rate** at the working height. Check the pump's Q-H curve at ~1.2 m; do not run it close to Hmax.
- Pulsed irrigation (e.g. 5 min every 30), pump driven through a MOSFET/PWM: oxygenated roots, less energy.
- Make clear what rotates: tube and sprinkler fixed, cap turning around them, to avoid a rotary union.

### Vision and signalling
- The ESP32-CAM (OV2640, fixed focus) is weak for ripeness detection: better a Pi Camera 3 (autofocus) or an ESP32-S3 with OV5640.
- Detection (HSV segmentation or a light model) on a PC/Raspberry Pi, not on the ESP32.
- LED ring on the carriage for constant lighting.
- An LED panel at the top does not say where: better a WS2812 strip along the column that lights the LED at the right height + a notification with module and angle.
- Grow lights are missing from the design: indoors, full-spectrum lights are needed (rotation gives even exposure even with a single vertical strip).

### Electronics and materials
- TMC2209 drivers (quiet), an ESP32 dedicated to control; the ESP32-CAM only for images.
- Level and temperature sensors, optional pH/EC; MQTT or Home Assistant.
- Motor and electronics in a dry compartment, with drip loops on the cables.
- Dark/opaque PETG or ASA (blocks light and algae). No PLA: hydrolysis and heat creep.

---

## 4. Open questions

1. ~~Outer/inner tower diameter and number of modules~~ - decided, see section 7.
2. ~~Plants to grow~~ - strawberries, see section 7.
3. Environment: indoors with artificial light or outdoors. (The v1 concept already answers this: indoors, in a grow tent. See the [README](README.md#what-to-bring-back-from-v1).)

## 5. Revised technical diagram

[`docs/diagram.svg`](docs/diagram.svg) (editable source) and [`docs/diagram.png`](docs/diagram.png) (render): general view with dimensions, section with water recirculation (A-H), details of the 45-degree pot with drip tab, the joint between modules and the base (slewing ring, ring gear, tank), block diagram of the circuit and legend. Assumptions: 5 modules, tower Ø~190 mm. Colours: white = from the spec, amber = improvement, light blue = water.

## 6. Cost estimate (2026-10-02, rough, to be redone with the real CAD volumes)

Assumptions: 5 modules, Ø190 mm, 2.4 mm wall, PETG.

**3D printing** (~3.35 kg net, ~3.9 kg with supports/waste): modules 5 x ~350 g, cap ~100 g, base ~800 g, rotating ring + ring gear ~250 g, pinion/brackets/filter ~150 g, Z column parts ~300 g.
- Filament: PETG ~85-100 EUR (ASA ~115-120 EUR). Time ~110-150 h, energy ~5 EUR.
- Printed by an external service: ~500-1000 EUR.

**Non-printed parts** (~250-420 EUR): 2 NEMA17 + 2 TMC2209 (~40), ESP32 + camera (Pi Cam 3 ~35), power supply/MOSFET/buck (~20), 12 V pump (~20), 1 m 2040 profile + carriage (~25), GT2 + pulleys (~10), stainless slewing ring/608 (~20), 20 net pots (~10), O-rings/tubes/fittings (~20), Hall/endstop (~7), LEDs (~13), float/level probe/DS18B20 (~15), jerrycan + nutrients (~25), screws/cables (~20), base plate (~10). Optional: EC/pH (~30-60), grow light (~25-50).

**Project total: ~350-550 EUR.**

## 7. CAD parameters (agreed)

Decisions taken for the modelling. They replace the assumptions of sections 1 and 5 where they differ (e.g. 4 seats per module at 90 degrees, tower Ø~190 mm, camera at 200 mm).

| Parameter | Value |
|---|---|
| Plants | Strawberries |
| Seats per module | 3, at 120 degrees |
| Rotation between modules | +30 degrees per module (spiral offset) |
| Number of modules | 5 |
| Tower diameter | Ø200 mm outer / Ø195 mm inner |
| Joint between modules | 12 positions (30-degree pitch, matching the offset) |
| Camera distance from the tower | 280 mm |

Notes:
- Ø200/195 is the outer/inner size of the tower: the wall is ~2.5 mm, in line with the 2-2.4 mm of section 2.1; thicken only joints and bushings.
- With 3 seats at 120 degrees and +30 degrees per module, the angular position repeats every 4 modules (4 x 30 = 120): modules 1 and 5 have their seats in the same orientation.
- Camera at 280 mm: inside the 250-300 mm band recommended in section 2.7 for strawberry foliage.

## 8. Progress log and next steps

- DONE (2026-10-02): Fusion MCP test. Sketches, extrusions, revolves, tilted planes with `setByAngle`, circular patterns and multiple bodies work. `setByPlane` (parametric design) does not.
- DONE (2026-10-02): module in Fusion, generated by a first script, `modulo.py` (parameters at the top). Joint with 24 mm thickened zones, 15 mm male ring with a key, female groove with 12 pockets at 30 degrees (0.25 mm clearance), 3 Ø50 holes at 45 degrees and 120 degrees apart, drip tabs. Checked: two stacked modules do not interfere at multiples of 30 degrees and do interfere at 15/45 degrees.
- DONE (2026-10-02): full system preview in Fusion (document `Hydroponic_Tower`), generated by [`cad/tower.py`](cad/tower.py) (replaces `modulo.py`). Module updated with the review in section 9: 2.0 mm wall (~545 g PETG), 3 keys at 120 degrees, drip tab 4 mm from the hole, seat for a flat TPU gasket (1.7 x 1.8 mm, protruding 0.3 mm = compression) on the inner step of each joint. Placeholders: ~24 L commercial container, adapter lid, filter, slewing ring, rotating base with ring gear (no teeth), pinion + NEMA17, fixed Ø20 aluminium tube, pump, top cap, plate, 2040 profile with NEMA17, LED strip, carriage and camera at 280 mm. In the model the origin is the base of the first module (ground at z=-348).
- DONE (2026-10-02): Z column redesigned after diagram A ([`docs/diagram.png`](docs/diagram.png)), still in `cad/tower.py`: foot, 2040 V-slot profile, NEMA17 at the bottom behind the column with a 20T GT2 pulley, idler at the top, GT2 belt (2 runs), carriage with 4 Ø24 V-slot wheels + belt clamp, arm with tilt joint, camera box with LED ring (front at 280 mm from the tower), endstop at the bottom, LED strip on the back of the profile, status panel with a "ready" indicator on top. Cable chain removed on request: the camera cable needs another route (coiled cable, cable in the profile slot, or a wireless camera).
- DONE (2026-10-02): 15 2" net pots (Ø62 flange, Ø49-38 body, 52 mm) with clay pebbles and simplified strawberry foliage (Ø100 sphere), one per hole. No interference with modules, camera or electronics box; the foliage reaches r=213 mm (limit 250).
- PROBLEM found in the preview: with a plain hole in the 2 mm wall, the net pot rests its flange only on the bottom edge of the hole: it sticks out 33 mm and is only 19 mm inside the tower, with a gap above the flange that lets light in (algae). It needs the 45-degree sleeve/collar of section 2.6 and diagram C1, which supports the whole flange and brings the pot inside the tower.
- DONE (2026-10-02): electronics box on the plate between the tank and the column (x 255-420 mm from the tower axis, 165 x 160 x 100 mm + roof sloping towards the tower): Raspberry Pi 5 with heatsink, ESP32, power board with 2 TMC2209, side vents, 3 cable glands towards the column, cable duct. It stays outside the foliage envelope (r <= 250) and below the camera travel (camera down to ~156 mm from the ground, lowest hole at 423 mm). Checked: no interference with column, carriage, tank and cable chain.
- TO DECIDE: camera-Raspberry Pi link. A ~1 m CSI ribbon in the cable chain is unreliable; alternatives: USB camera with autofocus (cable up to 3-5 m) or a Pi Zero 2 W on the carriage sending images over Wi-Fi.
- BACKUP (2026-10-03 00:07): full project copy taken locally; the Fusion cloud has version 1 of the design (Default Project).
- DONE (2026-10-03, in `cad/tower.py`, to regenerate in Fusion): closed water circuit.
  - Fixed sprinkler on the tube inside the top module (collar + 8 radial nozzles aimed at the wall), tube capped at the top; bushing in the top cap turning on the fixed tube.
  - Ø20 central tube in PP/PVC instead of aluminium (corrosion in the nutrient solution).
  - Funnel drip edge in the rotating base (~48-degree cone, printable): the water film drips at r=68 above the filter instead of at r~90 above the slewing ring (r>=85).
  - Tank lid: 18 Ø10 return holes under the filter and a containment rim at r=81-84; filter reduced to 10 mm height.
  - 45-degree sleeve for each pot (Ø66, from t=-30 to t=+8 mm along the axis) with a Ø63 flange seat: the pot sits ~43 mm out of 52 inside the tower instead of 19, and the flange rests on its whole circumference. Hole lowered from z=75 to z=68 and drip tab moved above the seat; the drop from the tab falls onto the flange and slides into the pot.
  - Printed locking ring for each pot (15 parts): fills the seat beyond the flange up to the outer surface of the tower. Without it the seat left a window between outside and inside (light, splashes); the ring closes it and holds the pot. The pot goes in from outside, then the ring is inserted.
- VERIFIED (2026-10-03, regenerated in Fusion): no interference between pot/clay/ring and module, rotating base/slewing ring/filter/tank lid, bushing/sprinkler/tube/top cap; section checked visually. The regenerated model is not yet saved to the cloud (the saved v1 is the previous one). Module now ~743 g of PETG (sleeves included).
- TO DO on the circuit: cross holes in the tube inside the sprinkler collar, pump-to-tube fitting, bench test of the nozzle flow.
- TO DO on the module: step on the lower edge of the hole (needs the real net pot geometry), joint clearances and gasket compression to tune with a test print; the walls on either side of the gasket seat are only ~0.9 mm.
- TO DO elsewhere: ring gear and pinion teeth, pump-to-tube fitting, top-up jerrycan with float and level sensor, lid-to-container fastening, plugs for empty holes, printed net pots, real V-slot carriage.
- Alternatives if the Fusion MCP proves too limited: OpenSCAD or CadQuery.

## 9. Comparison with existing projects (review 2026-10-02)

Sources: the project pages and user comments. Other designers' module dimensions (diameter, wall) are not published: getting them means measuring the STLs.

### What others do

| Project | Modules and pots | Joint | Water | Tank | User notes |
|---|---|---|---|---|---|
| boundarycondition "Modular Hydroponic Tower Garden" (Thingiverse original, removed; MakerWorld remixes 65860, 919175, Dextera 640229) | Modules with 1 to 5 pots; printed pots for 41 mm Jiffy-7 plugs; 40 and 120 mm spacers; 180x180 bed | Stacked modules; tank lid in 6 parts with M6 screws | Outlet at the top, pump on a timer (firmware: PWM, on/off, e.g. 5 min every 60) | Commercial Ø24-28 cm flower pot with a printed lid | 4 walls is overkill: with 2 walls the 5-pot planter drops from 320 to 219 g. A 24-plant tower is ~3.5 kg of PETG. Mesh filter above the lid to protect the pump. The tower sways: remix with a stiffening spacer and a chamfered TPU gasket. The hole in the base does not let the pump plug through |
| ThatRobotGuy (Thingiverse 6432197) | 3 50 mm (2") pots per module; 170x170 bed | Bolted modules, 3 M3 inserts per joint | Central tube up to the shower head at the top; base with a 16 mm fitting | Container with lid | Leaks from the base even in PETG; "too much light inside": algae |
| Instructables SylvainH9 | 3 baskets per module, offset; ~130 mm pitch (tube = N modules x 13 cm); 180x180x140 bed | Push fit | Top cap with internal channels splitting the flow into 3 jets, one per basket; channels on the wall to spread the water | Printed tank or funnel on a container | Pump 15 min twice a day. A comment advises: root guard on the pump, spacer between pump and plants, covering the pots against algae, continuous flow once the roots leave the substrate |
| Structales "Vertical Garden" (MakerWorld 1343259, extra) | Large pots (4 per level) for heavy vegetables; 180 cm tower | Ø20 aluminium tube in the centre as structure and supply; M4 screws between levels | Central tube + sprinkler at the top | 45 L square pot; 2 M6 rods lock the tower to the pot | Tested 5 months outdoors in the wind. 30 mm sponge filter. Tower can be lifted to clean the tank. Upper parts black against algae, white cap against heat |
| 3Dponics (drip) | Cascading 2 L bottles | Cable ties | Air pump + "conduit" (air-lift): no electric pump in the water | 8 L | Air-lift suits a few decimetres of lift: not suitable for ~1 m of tower |

### Comparison with this project

What the examples confirm:
- 2" (50 mm) holes for net pots and 3 seats per module: the choices of ThatRobotGuy and Instructables.
- Water aimed above each pot: Instructables splits the flow into 3 jets, one per basket. Here the wall sprinkler and the drip tabs do it.
- Large external tank (section 2.3): everyone uses a 20-45 L commercial container, nobody a printed tank under the tower.
- Fixed central tube (section 2.4): Structales uses a Ø20 aluminium tube as structure and supply, and the tower lifts off around the tube.
- Dark, opaque material and pulsed pump: algae and pump timers come up in every project.
- Our keyed joint with 15 mm of engagement is stiffer than plain push fits, which sway (Dextera).

What changes or needs adding:
1. **Thinner wall.** Static towers work with 2 walls (~0.9 mm); the water runs down by gravity and the leaks are at the joints, not through the wall. Proposal: 2.0 mm instead of 2.5 mm, still conservative for Ø200 and rotation. Our module weighs ~570 g, Dextera's 4-pot planter 219 g.
2. **Three keys at 120 degrees instead of one.** Our joint transmits the rotation torque, which no example does; a single 5.5 mm key is the weak point. With 3 keys and 12 pockets the positions keep a 30-degree pitch.
3. **Gasket in the joint.** Leaks at joints and base are the most cited defect (ThatRobotGuy). In our joint the gap on the inner side is horizontal and the water has to climb 15 mm to get out. But with 0.25 mm of clearance capillarity can climb ~2 cm: a TPU ring on the inner step is needed (a solution already used in a remix).
4. **Filter before the pump.** Mesh or sponge above the tank (Dextera, Structales). Strawberry roots and substrate debris clog the pump.
5. **Base = lid of a commercial container.** The printed Ø240 base becomes an adapter lid with slewing ring and ring gear, sitting on a 20-45 L container. It must be fixed to the container (rods or screws): with 1 m of rotating tower, tipping over is a real risk. The passage for cables and the pump plug must open.
6. **Fixed Ø20 central tube.** It is the water supply, the rotation axis (bushing in the top cap) and a guide against sway. The modules are already hollow (Ø179 inside the thickened zones), so it fits.
7. **Plugs for empty holes and pot covers.** They block light against algae (Dextera, comment on Instructables).
8. **Drip tab to hole margin.** Currently 0.8 mm: raise it to ~3 mm.
9. **Net pots.** The original prints its own pots (for 41 mm Jiffy plugs). Printing our own 2" pots gives full control over the fit in the 45-degree hole and allows the anti-drip step to be built in. Otherwise measure commercial net pots before fixing the hole.

What the examples do not have and stays ours: motorised rotation, a Z axis with a camera, ripeness detection. No example rotates the tower: grow lights are mounted around it or on top (remix "w/ Grow Lights"). Rotation remains the riskiest part of the project (torque on the joint, sealing, top guide).

### Reference dimensions collected
- Print beds they are designed for: 170x170 or 180x180 mm (our 256 mm allows Ø200).
- Module pitch: ~130 mm (Instructables); ours is 150 mm, suitable for strawberries.
- Supply tube: 6/10 mm (Instructables, small); 16 mm fitting (ThatRobotGuy); Ø20 structural aluminium (Structales).
- Tank: 8 L (3Dponics), Ø24-28 cm (boundarycondition/Dextera), 23 L, 45 L (Structales).
- Filament: ~3.5 kg for 24 plants with 2 walls (Dextera).
