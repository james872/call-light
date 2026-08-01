# Call Light enclosure

`call-light-case.scad` is a two-piece, FDM-printable enclosure for a Raspberry
Pi Zero, Zero W, or Zero 2 W.  It uses the Pi's four mounting holes and a
removable friction-fit lid.  All four outside plan-view corners have a 4 mm
radius, and every remaining external edge has a 1 mm radius.
The base's top rim and the lid's underside are deliberately square for a
reliable fit.

The small end face has these panel cutouts:

- 19 mm for the bulkhead pushbutton
- 8 mm for the bulkhead LED

The short end face is 48 mm wide by 35 mm high.  The components are diagonal
to each other and were checked against their supplied outside dimensions:

| Component | Internal fastening nut | External flange | Clearance |
| --- | ---: | ---: | --- |
| Pushbutton | 25 mm | 22 mm | At least 1.5 mm from a rounded face edge; 27.6 mm depth before the Pi |
| LED | 12 mm | 10 mm | At least 2.5 mm from an outside edge |

The two internal nuts have about 3.0 mm of clearance between their edges.  The
model includes OpenSCAD assertions so an incompatible position or case size
will fail during rendering rather than silently produce an unsuitable panel.

## Lid logo

The lid includes Option A: a `Call Light` wordmark, three radiating light rays,
and a compact raspberry companion mark.  It is a 0.6 mm recessed engraving,
kept inside the flat top surface.  Change `logo_depth` to `0` in the SCAD file
to omit it, or increase it slightly for a more pronounced print.

The long edge below the Pi's USB connectors has a 12 mm wide by 9 mm high
micro-USB power-cable entrance.  Its position is exposed as
`power_port_center_x` near the top of the SCAD file.  The model uses the Pi
Zero PWR IN connector's nominal centre (54 mm from the left board edge).

## Export

Open `call-light-case.scad` in OpenSCAD.  Change `part` to `"base"`, render
(F6), then export STL.  Repeat with `part = "lid"`.  From a shell with
OpenSCAD installed:

```sh
openscad -D 'part="base"' -o call-light-base.stl call-light-case.scad
openscad -D 'part="lid"' -o call-light-lid.stl call-light-case.scad
```

## Print and assembly

- Print both parts with the large flat face down: base on its bottom; lid with
  its outer face on the print bed.  Neither part needs supports.
- Use 0.2 mm layers, three or more perimeters, and 15–25% infill.
- Test-fit the Pi before attaching wiring.  The 2.25 mm locating pegs are
  intentionally small; lightly ream them or remove their tips if your printer
  produces a tighter fit than desired.
- Insert the button and LED from outside the small end face, then tighten their
  supplied nuts inside.  They are diagonally positioned to maximise clearance
  around the 19 mm button hole.  The 27.6 mm control bay keeps the specified
25 mm switch clearance clear of the Pi; verify the depth of your particular
components before final wiring.

## Pi, SD-card, and camera-header clearance

The case length is 102 mm.  The SD card projects 3.5 mm from the Pi end
opposite PWR IN and has 1.1 mm clearance to the inside of that case end.  The
other end of the Pi has 27.6 mm before the inside of the control face, which
satisfies the pushbutton's 25 mm internal clearance requirement with 2.6 mm
remaining.

The model also includes a 2.5 mm-high CSI camera connector.  Its top has
22.1 mm clearance to the lid underside, so the connector itself comfortably
fits.  A camera ribbon cable is not modelled; route it sideways before closing
the lid if used.

Set `part = "fit_check"` (the default) and use OpenSCAD Preview (F5) to see a
wireframe case with a coloured Pi, the SD card, USB connectors, and camera
connector.  Set `part = "pi_mockup"` to view only that reference part.  These
modes are visual aids, not printable objects.
- Route the button and LED wires around the edges of the Pi and connect them to
  the GPIO pins used by the project (BCM 17 for the button and BCM 27 for the
  LED).

All main clearances and component positions are parameters at the top of the
model, so you can adjust for a particular button, LED bezel, cable, or printer.
