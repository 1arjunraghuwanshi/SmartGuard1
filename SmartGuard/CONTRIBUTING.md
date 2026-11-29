# Contributing to Beacon Guard

Contributions to firmware reliability, enclosure ergonomics, power optimization, and companion app features are welcome.

## Guidelines

1. Fork the repository and create a descriptive feature branch.
2. Keep hardware pinout changes synchronized across:
   - `firmware/beacon_guard/beacon_guard.ino`
   - `hardware/PINOUT.md`
3. Keep enclosure dimension changes synchronized across:
   - `cad/enclosure.py` (`EnclosureConfig`)
   - `cad/dimensions.md`
4. Open a pull request describing what changed and how it was tested on hardware or in simulation.
