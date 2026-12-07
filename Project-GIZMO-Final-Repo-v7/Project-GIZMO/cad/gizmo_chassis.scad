// Project GIZMO Main Chassis Plate (OpenSCAD)
$fn = 32;
difference() {
    cube([260, 180, 4], center=true);
    // Front wheel cutouts
    translate([85, 78, 0]) cube([55, 30, 10], center=true);
    translate([85, -78, 0]) cube([55, 30, 10], center=true);
    // Cable routing slot
    translate([0, 0, 0]) cube([30, 18, 10], center=true);
}
