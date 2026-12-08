---
id: SRC-VIDEO-DCS-FULL-MOTION-RIG-2026
type: youtube
title: "DCS Full Motion Flight Sim Rig Build (TheFlightDoc)"
url: https://youtu.be/09Oplx-2Pa0
captured_at: 2026-12-08
status: captured
bot: ForgeBot
created: 2026-12-08
version: v1
sources:
  - https://youtu.be/09Oplx-2Pa0 (video transcript and creator's parts list)
  - qubicsystem.com/product/qs-210/
  - sim-lab.eu/en-gb/products/p1x-pro-sim-racing-cockpit-int
  - simtorque.co.uk/collections/qubic-system
  - gtomega.co.uk/collections/racing-seats
---

# Video: DCS Full Motion Flight Sim Rig Build

## Core answer

The sub-£1,000 figure is the **cockpit frame only**. The Sim-Lab P1X Pro is a static
aluminium extrusion rig with wheel deck, pedal deck, integrated Vario monitor mount and
seat brackets. It contains no actuators and no motion of any kind.

Motion is a separate purchase: the Qubic System QS-210, a set of linear actuators that
bolt to the rig and move it. So yes, the reading is correct: the frame is the cheap part
and the DoF system is the expensive part.

## The build in the video

Creator's own parts list (from the video description):

| Part | Notes |
|---|---|
| Sim-Lab P1X Pro rig | The frame. Motion-ready (accepts actuators), no motion included |
| GT Omega seat | Mounted to the frame (P1X Pro includes seat brackets, not the seat) |
| Qubic QS-210 motion system | 3 DoF version: 4 actuators, 60mm stroke, heave + pitch + roll |
| Qubic BT-1 belt tensioner | Motor-driven harness tension for g-force sensation, up to 9g |
| WinWing Orion 2 HOTAS (F-18) | Stick + throttle + F-18 grips |
| WinWing Orion 2 rudder pedals | Damped rudder action |
| WinWing TOP GUN MIP | F-18 cockpit panel |
| Asus PG48UQ 48in 4K OLED | The "splash some bogeys" display |
| PC | 4080 Super, i9 14900K, 64GB DDR5, 3TB SSD, 1300W PSU, Coolermaster AIO |

The video was a DCS flight sim walkthrough and first flight, not a build tutorial.

## Prices (checked 8 Dec 2026, UK)

### Frame only

| Source | Price | Note |
|---|---|---|
| sim-lab.eu (en-GB) | £666 sale | Was £1,046 regular, VAT included, ex seat |
| simracewebshop.co.uk | £668 | Ex seat, out of stock |
| ratherace.co.uk | £927.60 | VAT included, in stock, UK seller |
| sim-lab.us | $789 sale | Was $849 |
| Micro Center (US) | $699.99 | In-store pickup |

### Motion systems (Qubic System)

The QS-210 sells in configurations. Manufacturer prices are net, tax and duty excluded.

| Configuration | Parts | Manufacturer net | UK (simtorque, VAT + delivery included) |
|---|---|---|---|
| 2 DoF "Intro" | 2 actuators + power cabinet + QS-MC6 controller | €3,515 | from £3,750 |
| 2.5 DoF "Pivot" | + QS-Pivot rocker beam | €3,865 | from £4,100 |
| 3 DoF | 4 actuators + 2 power cabinets + controller | €6,680 | from £6,250 |
| 5 DoF | 3 DoF + QS-CH2 (surge and yaw) | (as 3DOF + QS-CH2) | from £16,975 |
| 6 DoF (QS-S25 spider / QS-S35) | Full hexapod | (distributor quote) | from £29,945 / £61,545 |

The video uses the **3 DoF** configuration. Actuator pairs: QS-210 €3,165 net each pair,
QS-220 (100mm stroke) €4,265 net each pair.

### Other parts

| Part | UK price |
|---|---|
| Qubic QS-BT1 belt tensioner | £1,100 to £1,560 depending on seller |
| GT Omega XL RS seat | £179.95 to £229.95 |
| GT Omega INERTIA bucket seat | £229.95 |
| WinWing Orion 2 HOTAS | roughly £380 to £515 |
| WinWing Orion 2 rudder pedals | £261 to £349 |
| WinWing TOP GUN MIP 2 | roughly £487 to £800 |
| Asus PG48UQ 48in OLED | not price-checked |

## Rough build cost (UK, mid-range, VAT included)

| Stage | Cost |
|---|---|
| Frame + seat | about £900 to £1,150 |
| Motion, 2 DoF entry | about £3,750 |
| Motion, 3 DoF (the video's build) | about £6,250 |
| Belt tensioner | about £1,300 |
| Flight controls and panels | about £1,200 to £1,700 |
| Display, PC, monitor | not price-checked |
| **Rig + 3 DoF motion, before peripherals and PC** | **about £8,500 to £9,000** |

So the frame at £666 to £928 is roughly 10% of a real motion rig. The motion system alone
is 7 to 9 times the frame price.

## Things worth knowing before buying

- **Bracket compatibility is solved.** The QS-210 ships with brackets and flat-face
  profile adapters for aluminium-profile cockpits, which covers the P1X Pro.
- **Upgrade path is modular.** Start at 2 DoF, add the QS-Pivot for 2.5 DoF, add a second
  actuator pair and power cabinet for 3 DoF (no extra computer connection needed), then
  add QS-CH2 for surge and yaw at 5 DoF. Original hardware stays in the chain.
- **Payload is 250 kg** for the QS-210, 350 kg in heavy duty mode for the QS-220.
  System latency is under 8ms for both.
- **Pay-per-use vs own rig.** Turnkey 3 DoF racing sims from integrators land around
  £16,500 to £26,000 (Velocity Pro Sims examples include Sim-Lab P1X Pro plus 3DOF
  actuators, seat, triple screens and racing PC). Building from parts is cheaper and
  upgradable, which is what the video does.
- **The flight-vs-drive split matters.** The P1X Pro is a driving cockpit, so for DCS
  flight use the pedals are replaced by rudder pedals and the wheel by a HOTAS. The
  frame still works; it is just not using its racing features.
- **UK pricing has VAT handled differently per seller.** sim-lab.eu quotes VAT-inclusive
  ex-seat prices with no import fees for UK customers; manufacturer distributor prices
  (racegear.eu, simtorque) are ex-works net, so delivery, duty and VAT are extra on top.

## Version history

| Version | Date | Change |
|---|---|---|
| v1 | 2026-12-08 | Initial capture from video plus UK price check |