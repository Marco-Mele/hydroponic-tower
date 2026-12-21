# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.2.0] - 2026-12-21

First public release. The design merges the v1 concept (July 2026) and the v2 review (October 2026).

### Added
- `cad/tower.py`: Fusion 360 script that generates the full tower. It covers modules with keyed joints and TPU gaskets, 45° pot sleeves with locking rings, a closed water circuit, a rotating base, a Z column with camera carriage, and an electronics box. It runs built-in interference checks.
- `viewer/tower-3d.html`: interactive 3D viewer that simulates the automatic scan.
- `DESIGN.md`: specification, technical review, comparison with existing open designs, cost estimate and progress log.
- `docs/diagram.svg`: revised technical diagram.
- Renders of the assembly and its details.
- v1 Inventor model and the original concept text (`docs/concept-v1.md`).

[0.2.0]: https://github.com/Marco-Mele/hydroponic-tower/releases/tag/v0.2.0
