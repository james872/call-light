/*
  Call Light enclosure for Raspberry Pi Zero / Zero W

  Print `base` and `lid` separately.  All dimensions are millimetres.
  The small end face is intended for a bulkhead pushbutton (19 mm panel hole)
  and an 8 mm bulkhead LED.  Measure the threaded body of the parts
  before printing: the holes are deliberately adjustable below.

  CLI examples (OpenSCAD):
    openscad -D 'part="base"' -o call-light-base.stl call-light-case.scad
    openscad -D 'part="lid"'  -o call-light-lid.stl  call-light-case.scad
*/

$fn = 64;

// Choose the printable case geometry: "base", "lid", or "both".
part = "both";

// Show Pi and selected bulkhead reference parts with the chosen case geometry.
// Keep this false when exporting a printable STL.
fit_check = false;

// Printer and enclosure fit.
wall = 2.4;
floor_thickness = 2.4;
fit_clearance = 0.10;       // clearance on each side of the lid skirt

// Raspberry Pi Zero dimensions.  Pi Zero, Zero W and Zero 2 W use this PCB.
pi_length = 65;
pi_width = 30;
pi_thickness = 5;
sd_card_overhang = 3.5;
camera_header_height = 2.5;
pi_clearance = 2;
pi_mount_hole_diameter = 2.75;
pi_mount_x = 3.5;           // mounting-hole centre from the board's short edge
pi_mount_y = 3.5;           // mounting-hole centre from the board's long edge
pi_mount_spacing_x = 58;
pi_mount_spacing_y = 23;

// Overall case.  The 25 mm control bay at the right clears the Pi and gives
// the bulkhead switch body and wiring room behind the small end face.
case_length = 102;
case_width = 48;
// 35 mm gives the 25 mm fastening nut and wiring clearance above the Pi.
base_height = 35;
lid_thickness = 2.8;
corner_radius = 4;          // radius of the four vertical outside corners
edge_radius = 1;            // radius on the remaining outside edges

// Position the Pi in the tray.  The board's x=0 is the mini-HDMI end and its
// y=0 is the long edge containing the mini-HDMI and micro-USB connectors.
// Leave room for the SD card, which projects from the end opposite PWR IN.
pi_x = 7;
pi_y = 6;
standoff_height = 2;
standoff_diameter = 5.5;
peg_diameter = 2.6;         // light fit in the Pi's nominal 2.75 mm mounting hole
peg_height = 3.5;

// USB-power entrance in the long y=0 wall.  On Pi Zero boards, PWR IN is the
// right-most micro-USB connector when the GPIO header is at the top.
power_port_center_x = pi_x + 54;
power_port_width = 11;  //default 12
power_port_height = 7.5;  // default 8
power_port_bottom_z = standoff_height + 1;  //default 0.5

// Optional bulkhead hardware.  Remove any name from this list to omit its hole
// and its lid-skirt clearance.  Valid names: "LED", "Pushbutton",
// "Footswitch", and "Stand mount".
bulkhead_components = ["LED", "Pushbutton", "Footswitch", "Stand mount"];
bulkhead_clearance = 0.5;

// Pushbutton and LED are on the x=case_length end face.  Y is across the face,
// Z is vertical, and X depth is measured inwards from that face.
button_internal_nut_diameter = 25;
button_external_flange_diameter = 22;
button_internal_clearance_depth = 25;
button_face_y = 18;
button_face_z = 17.5;
button_hole_diameter = 20;

led_internal_nut_diameter = 11.5;
led_internal_clearance_depth = 8;
led_external_flange_diameter = 10;
led_face_y = 37.5;
led_face_z = 26.5;
led_hole_diameter = 8.5;

// Footswitch jack is on the opposite x=0 end face.  Its internal envelope is
// a 12 mm square section extending 32 mm into the case.
footswitch_internal_clearance_width = 17;
footswitch_internal_clearance_height = 17;
footswitch_internal_clearance_depth = 32;
footswitch_external_flange_diameter = 12.5;
footswitch_face_y = case_width / 2;
footswitch_face_z = 18;
footswitch_hole_diameter = 12.5;

// Stand mount / mic-clip is on the long y=case_width side, opposite PWR IN.
// Its nut diameter and depth are separate parameters to suit the chosen mount.
stand_mount_internal_nut_diameter = 28;
stand_mount_internal_clearance_depth = 5;
stand_mount_external_flange_diameter = 28;
stand_mount_face_x = case_length / 2;
stand_mount_face_z = base_height / 2;
stand_mount_hole_diameter = 16.5;

// Retaining lid skirt.  It fits just inside the base instead of relying on
// screws, leaving the lid removable for SD-card and wiring access.
skirt_height = 10;
skirt_wall = 1.5;
split_skirt_corners = true;
skirt_corner_gap = 1;

// Lid branding — Option A: wordmark, radiating light, and raspberry mark.
// Set logo_depth to 0 to leave the lid plain.
logo_depth = 0.8;
logo_text_size = 10;
logo_center_y = case_width / 2;

// The SD card projects from the Pi's left-hand end; the control bay is to the
// right of the board and remains clear of the button's internal nut.
sd_card_end_clearance = pi_x - sd_card_overhang - wall;
control_bay_depth = case_length - wall - (pi_x + pi_length);
camera_header_clearance = base_height -
    (floor_thickness + standoff_height + pi_thickness + camera_header_height);
button_led_nut_clearance =
    sqrt(pow(led_face_y - button_face_y, 2) +
         pow(led_face_z - button_face_z, 2)) -
    (button_internal_nut_diameter + led_internal_nut_diameter) / 2;

// Fail early if enabled hardware would clash with an outside radius or another
// enabled component.  Clearances use the actual internal fastening envelope.
function has_bulkhead(component) =
    len([for (entry = bulkhead_components) if (entry == component) entry]) > 0;

if (has_bulkhead("Pushbutton")) {
    assert(button_face_y - button_internal_nut_diameter / 2 > corner_radius);
    assert(case_width - button_face_y - button_internal_nut_diameter / 2 > corner_radius);
    assert(button_face_z - button_internal_nut_diameter / 2 > edge_radius);
    assert(base_height - button_face_z - button_internal_nut_diameter / 2 > edge_radius);
}
if (has_bulkhead("LED")) {
    assert(led_face_y - led_internal_nut_diameter / 2 > corner_radius);
    assert(case_width - led_face_y - led_internal_nut_diameter / 2 > corner_radius);
    assert(led_face_z - led_internal_nut_diameter / 2 > edge_radius);
    assert(base_height - led_face_z - led_internal_nut_diameter / 2 > edge_radius);
}
if (has_bulkhead("Pushbutton") && has_bulkhead("LED"))
    assert(button_led_nut_clearance > 0);
if (has_bulkhead("Footswitch")) {
    assert(footswitch_face_y - footswitch_internal_clearance_width / 2 > corner_radius);
    assert(case_width - footswitch_face_y - footswitch_internal_clearance_width / 2 > corner_radius);
    assert(footswitch_face_z - footswitch_internal_clearance_height / 2 > edge_radius);
    assert(base_height - footswitch_face_z - footswitch_internal_clearance_height / 2 > edge_radius);
}
if (has_bulkhead("Stand mount")) {
    assert(stand_mount_face_x - stand_mount_internal_nut_diameter / 2 > corner_radius);
    assert(case_length - stand_mount_face_x - stand_mount_internal_nut_diameter / 2 > corner_radius);
    assert(stand_mount_face_z - stand_mount_internal_nut_diameter / 2 > edge_radius);
    assert(base_height - stand_mount_face_z - stand_mount_internal_nut_diameter / 2 > edge_radius);
}
assert(control_bay_depth >= button_internal_clearance_depth);
assert(sd_card_end_clearance >= 1);
assert(camera_header_clearance >= 5);

module rounded_prism(size, radius) {
    translate([radius, radius, 0])
        linear_extrude(height = size[2])
            offset(r = radius)
                square([size[0] - 2 * radius, size[1] - 2 * radius]);
}

// Keeps a printer-friendly flat central area while rounding exposed outside
// edges by edge_radius.  The top and/or bottom can be kept square where parts
// need to mate precisely.
module filleted_rounded_prism(size, corner_radius, edge_radius,
                              square_bottom = false, square_top = false) {
    union() {
        minkowski() {
            translate([edge_radius, edge_radius, edge_radius])
                rounded_prism([size[0] - 2 * edge_radius,
                               size[1] - 2 * edge_radius,
                               size[2] - 2 * edge_radius],
                              corner_radius - edge_radius);
            sphere(r = edge_radius);
        }

        // These short square sections replace a fillet only at a mating edge.
        if (square_bottom)
            rounded_prism([size[0], size[1], edge_radius], corner_radius);
        if (square_top)
            translate([0, 0, size[2] - edge_radius])
                rounded_prism([size[0], size[1], edge_radius], corner_radius);
    }
}

module pi_standoff(x, y) {
    translate([x, y, floor_thickness]) {
        cylinder(h = standoff_height, d = standoff_diameter);
        translate([0, 0, standoff_height])
            cylinder(h = peg_height, d = peg_diameter);
    }
}

// A rectangular internal clearance with radiused corners, extruded along X.
module rounded_clearance_x(depth, width, height, radius) {
    hull()
        for (y = [-width / 2 + radius, width / 2 - radius])
            for (z = [-height / 2 + radius, height / 2 - radius])
                translate([0, y, z])
                    rotate([0, 90, 0]) cylinder(h = depth, r = radius);
}

// A thin diagonal slit through a skirt corner. Its width is exactly the
// diagonal separation between the internal corners of two adjacent sides.
module diagonal_skirt_gap(x, y, angle) {
    translate([x, y, skirt_height / 2])
        rotate([0, 0, angle])
            cube([2 * (corner_radius + skirt_wall) + 2,
                  skirt_corner_gap, skirt_height + 0.2], center = true);
}

// All selected hardware removes its fastening envelope from the lid skirt.
// These cuts stop at the lid body, retaining the outside cosmetic surface.
module bulkhead_skirt_clearances() {
    if (has_bulkhead("Pushbutton"))
        translate([case_length - wall - fit_clearance -
                   button_internal_clearance_depth, button_face_y, button_face_z])
            rotate([0, 90, 0])
                cylinder(h = button_internal_clearance_depth + wall + fit_clearance + 0.2,
                         d = button_internal_nut_diameter + 2 * bulkhead_clearance);

    if (has_bulkhead("LED"))
        translate([case_length - wall - fit_clearance -
                   led_internal_clearance_depth,
                   led_face_y, led_face_z])
            rotate([0, 90, 0])
                cylinder(h = led_internal_clearance_depth + wall + fit_clearance + 0.2,
                         d = led_internal_nut_diameter + 2 * bulkhead_clearance);

    if (has_bulkhead("Footswitch"))
        translate([wall + fit_clearance - 0.1, footswitch_face_y, footswitch_face_z])
            rounded_clearance_x(footswitch_internal_clearance_depth,
                                footswitch_internal_clearance_width + 2 * bulkhead_clearance,
                                footswitch_internal_clearance_height + 2 * bulkhead_clearance,
                                2);

    if (has_bulkhead("Stand mount"))
        translate([stand_mount_face_x, case_width - wall - fit_clearance + 0.1,
                   stand_mount_face_z])
            rotate([90, 0, 0])
                cylinder(h = stand_mount_internal_clearance_depth + wall + fit_clearance + 0.2,
                         d = stand_mount_internal_nut_diameter + 2 * bulkhead_clearance);
}

module lid_skirt() {
    skirt_outer_x = wall + fit_clearance;
    skirt_outer_y = wall + fit_clearance;
    skirt_outer_length = case_length - 2 * (wall + fit_clearance);
    skirt_outer_width = case_width - 2 * (wall + fit_clearance);
    difference() {
        rounded_prism([skirt_outer_length, skirt_outer_width, skirt_height],
                      corner_radius - wall - fit_clearance);
        translate([skirt_wall, skirt_wall, -0.1])
            rounded_prism([skirt_outer_length - 2 * skirt_wall,
                           skirt_outer_width - 2 * skirt_wall, skirt_height + 0.2],
                          max(0.1, corner_radius - wall - fit_clearance - skirt_wall));

        if (split_skirt_corners)
            // Each slit is centred on an inside corner and has the same
            // diagonal width: skirt_corner_gap.
            diagonal_skirt_gap(skirt_wall, skirt_wall, 45);
            diagonal_skirt_gap(skirt_outer_length - skirt_wall, skirt_wall, -45);
            diagonal_skirt_gap(skirt_outer_length - skirt_wall,
                               skirt_outer_width - skirt_wall, 45);
            diagonal_skirt_gap(skirt_wall, skirt_outer_width - skirt_wall, -45);

        // Convert world-space clearance cuts to the local skirt coordinate system.
        translate([-skirt_outer_x, -skirt_outer_y,
                   -(base_height - skirt_height)])
            bulkhead_skirt_clearances();
    }
}

// Simplified fit-check representation, not intended for printing.  It shows
// the PCB, the protruding SD card, long-edge USB connectors, and CSI connector.
module pi_mockup() {
    pi_board_z = floor_thickness + standoff_height;
    color([0.08, 0.45, 0.16]) {
        translate([pi_x, pi_y, pi_board_z])
            cube([pi_length, pi_width, 1.6]);

        // SD card projects 3.5 mm from the end opposite the PWR IN connector.
        color([0.75, 0.7, 0.55])
            translate([pi_x - sd_card_overhang, pi_y + 7, pi_board_z + 0.2])
                cube([sd_card_overhang, 16, 0.8]);

        // PWR IN and USB-OTG connector blocks on the Pi's long edge.
        color([0.7, 0.7, 0.72]) {
            translate([pi_x + 54 - 3.5, pi_y - 1.5, pi_board_z])
                cube([7, 3.5, 3.2]);
            translate([pi_x + 41.4 - 3.5, pi_y - 1.5, pi_board_z])
                cube([7, 3.5, 3.2]);
        }

        // CSI camera connector on the board's top face.
        color([0.12, 0.12, 0.12])
            translate([pi_x + 21, pi_y + pi_width - 3, pi_board_z + 1.6])
                cube([11.5, 3, camera_header_height]);
    }
}

// Reference-only representations of selected bulkhead hardware.  This module
// intentionally uses the same include list and envelope parameters as the
// manufactured case so the fit_check preview cannot get out of sync.
module bulkhead_mockups() {
    if (has_bulkhead("Pushbutton")) {
        color([0.18, 0.35, 0.75])
            translate([case_length - 0.1, button_face_y, button_face_z])
                rotate([0, 90, 0])
                    cylinder(h = 3, d = button_external_flange_diameter);
        color([0.08, 0.12, 0.22])
            translate([case_length - wall + 0.1, button_face_y, button_face_z])
                rotate([0, -90, 0])
                    cylinder(h = button_internal_clearance_depth,
                             d = button_internal_nut_diameter);
    }

    if (has_bulkhead("LED")) {
        color([0.95, 0.15, 0.12])
            translate([case_length - 0.1, led_face_y, led_face_z])
                rotate([0, 90, 0])
                    cylinder(h = 2, d = led_external_flange_diameter);
        color([0.55, 0.05, 0.04])
            translate([case_length - wall + 0.1, led_face_y, led_face_z])
                rotate([0, -90, 0])
                    cylinder(h = led_internal_clearance_depth,
                             d = led_internal_nut_diameter);
    }

    if (has_bulkhead("Footswitch")) {
        color([0.78, 0.55, 0.12])
            translate([0.1, footswitch_face_y, footswitch_face_z])
                rotate([0, -90, 0])
                    cylinder(h = 3, d = footswitch_external_flange_diameter);
        color([0.38, 0.22, 0.04])
            translate([wall - 0.1, footswitch_face_y, footswitch_face_z])
                rounded_clearance_x(footswitch_internal_clearance_depth,
                                    footswitch_internal_clearance_width,
                                    footswitch_internal_clearance_height, 2);
    }

    if (has_bulkhead("Stand mount")) {
        color([0.35, 0.35, 0.38])
            translate([stand_mount_face_x, case_width - 0.1, stand_mount_face_z])
                rotate([-90, 0, 0])
                    cylinder(h = 4, d = stand_mount_external_flange_diameter);
        color([0.16, 0.16, 0.18])
            translate([stand_mount_face_x, case_width - wall + 0.1,
                       stand_mount_face_z])
                rotate([90, 0, 0])
                    cylinder(h = stand_mount_internal_clearance_depth,
                             d = stand_mount_internal_nut_diameter);
    }
}

module logo_ray(x, y, length, angle) {
    translate([x, y])
        rotate(angle)
            square([length, 1.2], center = true);
}

// A compact, engraving-friendly raspberry mark.  Its simple separated berry
// forms remain legible at a 0.6 mm engraved depth on an FDM print.
module raspberry_mark_2d() {
    union() {
        translate([-2.5, -2.2]) circle(r = 2.0);
        translate([0, -2.8]) circle(r = 2.0);
        translate([2.5, -2.2]) circle(r = 2.0);
        translate([-2.5, 0.3]) circle(r = 2.0);
        translate([0, 0]) circle(r = 2.0);
        translate([2.5, 0.3]) circle(r = 2.0);
        translate([-1.3, 2.5]) circle(r = 1.8);
        translate([1.3, 2.5]) circle(r = 1.8);
        polygon(points = [[-3.7, 4.2], [-0.3, 3.6], [-2.4, 6.5]]);
        polygon(points = [[0.3, 3.6], [3.7, 4.2], [2.4, 6.5]]);
    }
}

module lid_logo_engraving() {
    if (logo_depth > 0)
        translate([0, 0, base_height + lid_thickness - logo_depth])
            linear_extrude(height = logo_depth + 0.1)
                union() {
                    // Option A wordmark, centred across the flat lid surface.
                    translate([21, logo_center_y])
                        text("Call Light", size = logo_text_size,
                             font = "Liberation Sans:style=Bold",
                             halign = "left", valign = "center");

                    // Light rays at the start of the wordmark.
                    logo_ray(12, logo_center_y, 7, 0);
                    logo_ray(14, logo_center_y + 7, 6, 55);
                    logo_ray(14, logo_center_y - 7, 6, -55);

                    // Raspberry Pi companion mark at the right of the name.
                    translate([89, logo_center_y - 1]) raspberry_mark_2d();
                };
}

module base() {
    difference() {
        filleted_rounded_prism([case_length, case_width, base_height],
                               corner_radius, edge_radius, square_top = true);

        // Main cavity.
        translate([wall, wall, floor_thickness])
            rounded_prism([case_length - 2 * wall, case_width - 2 * wall,
                           base_height - floor_thickness + 0.1],
                          corner_radius - wall);

        // Micro-USB power-cable entrance on the Pi's long connector edge.
        translate([power_port_center_x - power_port_width / 2, -0.1,
                   power_port_bottom_z])
            cube([power_port_width, wall + 0.2, power_port_height]);

        // Small 5 mm x 2 mm finger notch makes the friction-fit lid liftable.
        translate([case_length / 2 - 2.5, -0.1, base_height - 2])
            cube([5, wall + 0.2, 2.1]);

        // Bulkhead mounting holes, included only when named in the list.
        if (has_bulkhead("Pushbutton"))
            translate([case_length - wall - 0.1, button_face_y, button_face_z])
                rotate([0, 90, 0])
                    cylinder(h = wall + 0.2, d = button_hole_diameter);
        if (has_bulkhead("LED"))
            translate([case_length - wall - 0.1, led_face_y, led_face_z])
                rotate([0, 90, 0])
                    cylinder(h = wall + 0.2, d = led_hole_diameter);
        if (has_bulkhead("Footswitch"))
            translate([-0.1, footswitch_face_y, footswitch_face_z])
                rotate([0, 90, 0])
                    cylinder(h = wall + 0.2, d = footswitch_hole_diameter);
        if (has_bulkhead("Stand mount"))
            // Start outside the wall; the 90° rotation drills toward -Y.
            translate([stand_mount_face_x, case_width + 0.1,
                       stand_mount_face_z])
                rotate([90, 0, 0])
                    cylinder(h = wall + 0.2, d = stand_mount_hole_diameter);
    }

    // Pi Zero's four PCB mounting points.  The small pegs prevent movement;
    // use a little tape instead if the board variant has no mounting holes.
    pi_standoff(pi_x + pi_mount_x, pi_y + pi_mount_y);
    pi_standoff(pi_x + pi_mount_x + pi_mount_spacing_x, pi_y + pi_mount_y);
    pi_standoff(pi_x + pi_mount_x, pi_y + pi_mount_y + pi_mount_spacing_y);
    pi_standoff(pi_x + pi_mount_x + pi_mount_spacing_x,
                pi_y + pi_mount_y + pi_mount_spacing_y);
}

module lid() {
    difference() {
        union() {
            // Flat external control panel.
            translate([0, 0, base_height])
                filleted_rounded_prism([case_length, case_width, lid_thickness],
                                       corner_radius, edge_radius, square_bottom = true);

            // The inner skirt gives a repeatable, snug friction fit.
            translate([wall + fit_clearance, wall + fit_clearance,
                       base_height - skirt_height])
                lid_skirt();
        }

        // Shallow top-face engraving; all elements remain clear of the rim.
        lid_logo_engraving();
    }
}

if (part == "base")
    base();
else if (part == "lid")
    lid();
else if (part == "both") {
    base();
    translate([0, 0, 0.15]) lid();
}
else
    assert(false, "part must be \"base\", \"lid\", or \"both\"");

if (fit_check) {
    pi_mockup();
    bulkhead_mockups();
}
