# Hydroponic Tower

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
![Status: design phase](https://img.shields.io/badge/status-design%20phase-orange)
![CAD: Fusion 360](https://img.shields.io/badge/CAD-Fusion%20360-f37021)
![3D printed](https://img.shields.io/badge/3D%20printed-PETG%20%2F%20ASA-blue)

A 3D-printed vertical hydroponic tower for strawberries. The tower turns on a motorised base, and a camera on a Z axis photographs every plant to tell its growth stage.

![Assembly, front](renders/01-assembly-front.png)

> **Status:** design phase. The CAD model, the technical diagram and the cost estimate are done. Nothing has been printed yet, and the firmware and vision pipeline have not been started. See [Status and next steps](#status-and-next-steps).

## Contents

- [The system at a glance](#the-system-at-a-glance)
- [Repository layout](#repository-layout)
- [Using the files](#using-the-files)
- [Design history: v1 → v2](#design-history-v1--v2)
- [Status and next steps](#status-and-next-steps)
- [License](#license)

## The system at a glance

| | |
|---|---|
| **Tower** | 5 modules, Ø200 mm, 150 mm tall. 3 two-inch net pots per module, tilted 45° and offset +30° per module in a spiral (15 plants). |
| **Joint** | 3 keys with 12 indexing positions at a 30° pitch, plus a flat TPU gasket. |
| **Rotation** | NEMA 17 with a pinion on a ring gear at the base. The slewing ring sits above the wet zone. A fixed Ø20 PP/PVC tube is both the rotation axis and the water supply. |
| **Water** | A ~24 L commercial container under a printed adapter lid. A 12 V pump runs in pulses. A fixed sprinkler at the top wets the inner wall, and drip tabs guide the water into each pot. A filter sits before the return. |
| **Inspection** | Z column with a 2040 V-slot profile and a GT2 belt. The carriage holds a camera and an LED ring 280 mm from the tower. An LED strip marks the height of a plant that is ready. |
| **Electronics** | Raspberry Pi 5 (vision) + ESP32 (motors, pump, sensors) + 2 × TMC2209, in a dry box on the base plate. |
| **Estimated cost** | about 350–550 EUR |

![Technical diagram](docs/diagram.png)

| Modules and pots | Camera carriage and electronics |
|---|---|
| ![Modules and pots](renders/03-modules-and-pots.png) | ![Camera and electronics](renders/04-camera-and-electronics.png) |

## Repository layout

```
DESIGN.md                 full design document (v2): spec, problems, improvements, CAD parameters, progress log
docs/diagram.svg / .png   technical diagram (assembly, water section, details, block diagram)
docs/concept-v1.md        the original v1 concept (July 2026)
docs/viewer.png           screenshot of the 3D viewer
cad/tower.py              Fusion 360 script that builds the whole tower (parameters at the top)
cad/inventor/             v1 model in Autodesk Inventor (Italian file names, see below)
viewer/tower-3d.html      interactive 3D view in the browser
renders/                  assembly and detail renders
```

## Using the files

### Interactive 3D viewer

Open [`viewer/tower-3d.html`](viewer/tower-3d.html) in a browser. It loads three.js from a CDN, so it needs an internet connection. The page simulates the automatic scan: the tower turns 30° at a time and the camera moves to each pot. You can also drive both axes by hand, or click a pot to frame it. The panel shows the motor microsteps for every position.

![3D viewer](docs/viewer.png)

### Fusion 360 model

[`cad/tower.py`](cad/tower.py) builds the full assembly in a new Fusion 360 document called `Hydroponic_Tower`. The module, joints, sleeves, gaskets, pots and water circuit are modelled in detail. The tank, base, Z column and camera are simplified placeholders. All dimensions are constants at the top of the script, in millimetres.

1. In Fusion 360, open **Utilities → Add-Ins → Scripts and Add-Ins** and create a new Python script.
2. Replace its code with `tower.py` and run it.
3. The script prints a log of every step, followed by checks: module volume and weight, interference between stacked modules at every indexing angle, gasket compression, clearances between parts, and the overall size.

A hidden `Section` component holds a cut through the water circuit. Show it and hide the rest to see inside.

### Inventor model (v1)

`cad/inventor/` holds the first concept in Autodesk Inventor 2025. The file names are kept in Italian because the assembly refers to its parts by name: `Assieme1.iam` is the assembly, `modulo.ipt` the module, `rete.ipt` the root barrier mesh.

## Design history: v1 → v2

The project went through two phases. Where they disagree, v2 wins, except for the points under [What to bring back from v1](#what-to-bring-back-from-v1).

| Phase | Period | Contents |
|---|---|---|
| **v1 – Concept** | July 2026 | Initial idea, Inventor model (module, mesh, assembly), control and vision spec ([concept-v1.md](docs/concept-v1.md)) |
| **v2 – Tower** | October 2026 | Full technical review, parametric Fusion CAD, renders, diagram, cost estimate ([DESIGN.md](DESIGN.md)) |

| Aspect | v1 (July) | v2 (October) | Notes |
|---|---|---|---|
| Structure | Single module, 5 positions | 5 modules × 3 pots | v2 scales in height |
| Camera | Fixed | On a motorised Z axis | With more modules the camera has to move vertically |
| Rotation | Back and forth ±360°, so cables and tube don't twist | Continuous, in steps, fixed central tube | In v2 neither cables nor tube rotate, so back-and-forth is no longer needed |
| Motor | NEMA 17 or 23 | NEMA 17 + ring gear reduction | The reduction makes up for the torque |
| Water distribution | Pressurised toroidal ring in the cap | Radial-nozzle sprinkler + water film on the wall + drip tabs | Two answers to the same problem |
| Roots | Barrier (perforated cylinder / mesh) around the central tube | Filter above the return to the tank | v1 also protects the tube: worth keeping (see below) |
| Material | PLA, 0.12 layer, 4–5 perimeters, +2–4% flow | Dark PETG or ASA, 2.0 mm wall | PLA degrades in water and heat: v2 stands |
| Environment | Indoor grow tent with constant LEDs | Undecided (open question in DESIGN.md) | v1 already gives the answer: indoors |
| CAD | Autodesk Inventor | Fusion 360 through a script | The Inventor files are the historical reference |

### What to bring back from v1

1. **Indoor grow tent with constant LED light.** This settles open question 3 in `DESIGN.md`, and it keeps colour and white balance stable for the vision model.
2. **Growth stages for the vision model**, which v2 does not define:
   - vegetative: leaf mass grows (area of green pixels);
   - flowering: white flowers appear;
   - fruit development: pale green fruit, recognised by shape;
   - ripening: the fruit turns from green to red.
3. **Root barrier around the central tube** (`rete.ipt`). Strawberry roots are fibrous. Besides the filter on the return, a cylindrical mesh around the fixed tube, inside the modules, is worth adding.
4. **Motor step calculation**, updated for v2:
   `microsteps per position = 200 × microstepping × reduction ratio / positions per turn`.
   With 3 pots per module and a 30° offset, the camera has to stop every 30°, which is 12 positions per turn.
   - A 1:5 ring gear with 1/16 microstepping gives 200 × 16 × 5 / 12 ≈ 1333.3 microsteps per position. That is not a whole number, so the error builds up.
   - There are two fixes: always compute the absolute position, or choose a ratio that is a multiple of 3. With 1:6, for example, it comes to 200 × 6 / 12 = 100 whole steps per position.
   - The 3D viewer uses a 54:10 ring gear and pinion (5.4:1), which also comes out whole: 1,440 microsteps per 30°.
5. **Everbearing strawberry varieties.** They fruit all season, so they give the model more data.

## Status and next steps

The detailed progress log is in [section 8 of DESIGN.md](DESIGN.md#8-progress-log-and-next-steps). Still to do:

- [ ] Ring gear and pinion teeth, pump-to-tube fitting, sprinkler holes
- [ ] Test print of the joint (clearances and gasket compression)
- [ ] Camera to Raspberry Pi link (USB camera, or a Pi Zero 2 W on the carriage)
- [ ] Top-up jerrycan with float valve and level sensor
- [ ] ESP32 firmware
- [ ] Vision pipeline

## License

Released under the [MIT License](LICENSE). This covers the CAD script, the drawings and the documentation.
