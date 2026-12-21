# Concept v1 (July 2026): smart vertical hydroponic garden

> The original concept text, translated to English. It describes the first single-module design;
> the current design is in [DESIGN.md](../DESIGN.md). The v1 Autodesk Inventor model is in
> [`cad/inventor/`](../cad/inventor/).

## Overview

An automated single-module hydroponic system for growing strawberries (everbearing varieties). It combines a motorised rotating base with a fixed camera that analyses the growth stage of the plants with computer vision.

## Hardware and software architecture

- **Control logic:** an ESP32 drives the actuator (motor) and captures images (synchronised shots). A server (or Raspberry Pi) runs the machine-learning model.
- **Motion:** stepper motor (e.g. NEMA 17 or 23) mounted in the base. Rotation is limited to back-and-forth turns (e.g. +360° followed by −360°) so the cables and the water supply tube never twist.
- **Imaging environment:** a closed indoor grow tent with constant LED lighting, so that white balance and light conditions stay stable during training and inference.

## Mechanical and fluid design (CAD)

- **Water distribution:** the cap has a pressurised toroidal ring that spreads the water evenly to all the plant positions, compensating for any unevenness in the structure.
- **Root management:** the central module has a physical barrier (perforated cylinder or printed mesh) that stops the fibrous strawberry roots from clogging the supply tube and the main drain to the tank.

## 3D printing settings (Bambu Lab)

| Setting | Value |
|---|---|
| Material | PLA |
| Layer height | 0.12 mm |
| Walls | 4-5 perimeters |
| Flow multiplier | Increased (e.g. +2-4%) to compact the layers and keep the part watertight |

## Kinematics: motor steps

With a motor of 1.8° step angle (200 steps per revolution) and $N$ plants presented to the camera, the steps needed to move from one position to the next are:

$$\text{Steps} = \frac{360}{N \cdot 1.8}$$

For a module with 5 positions ($N = 5$):

$$\text{Steps} = \frac{360}{5 \cdot 1.8} = 40$$

This value must then be multiplied by the microstepping set on the motor driver (e.g. × 16 with 1/16 microstepping, for a smoother rotation).

## Computer vision model (growth stages)

The classification / object detection algorithm maps these phenological stages of the strawberry:

1. **Vegetative:** leaf mass grows (green pixels tracked against the background).
2. **Flowering:** white flowers appear (high-contrast analysis).
3. **Fruit development:** strawberries form (pale green, recognised by shape).
4. **Ripening:** the fruit changes colour from green to bright red.
