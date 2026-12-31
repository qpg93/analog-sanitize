# Independent SG13G2 example. All drawing coordinates below are in nanometers.
proc rect {layer x1 y1 x2 y2} {
    box values ${x1}nm ${y1}nm ${x2}nm ${y2}nm
    paint $layer
    puts "RECT $layer $x1 $y1 $x2 $y2"
}
proc contact {layer x y} {
    rect $layer [expr {$x-200}] [expr {$y-200}] [expr {$x+200}] [expr {$y+200}]
}
proc pin {name x y index} {
    box values ${x}nm ${y}nm ${x}nm ${y}nm
    label $name center m1
    port make $index
}
proc finger {x} {
    rect poly [expr {$x-150}] -1000 [expr {$x+150}] 1400
    rect poly [expr {$x-300}] -1100 [expr {$x+300}] -500
    contact pc $x -800
}
proc pair_half {x} {
    # Shared center drain; the two outer source contacts rise to a common bus.
    rect ndiff [expr {$x-1500}] 0 [expr {$x+1500}] 1000
    foreach side {-1 1} {
        set gate [expr {$x+600*$side}]
        set src [expr {$x+1200*$side}]
        finger $gate
        contact ndc $src 500
        rect m1 [expr {$src-200}] 500 [expr {$src+200}] 2800
    }
    rect m1 [expr {$x-600}] -1000 [expr {$x+600}] -600
    contact ndc $x 500
    rect m1 [expr {$x-200}] 500 [expr {$x+200}] 1800
}
proc dummy {x} {
    rect ndiff [expr {$x-900}] 0 [expr {$x+900}] 1000
    finger $x
    # Dummy gates and outside diffusions return to the substrate ring.
    set outer [expr {$x > 0 ? $x+600 : $x-600}]
    set inner [expr {2*$x-$outer}]
    contact ndc $outer 500
    contact ndc $inner 500
    rect m1 [expr {$inner-200}] 500 [expr {$inner+200}] 2800
    rect m1 [expr {$outer-200}] -2700 [expr {$outer+200}] 500
    rect m1 [expr {min($x,$outer)}] -1000 [expr {max($x,$outer)}] -600
}

if {[tech name] ne "ihp-sg13g2"} {error "Wrong technology"}
drc off
load pair -silent
pair_half -2000
pair_half 2000
dummy -5500
dummy 5500
rect m1 -6300 2600 6300 3000
# Continuous substrate ring with four ties, on a net distinct from the sources.
foreach layer {psd m1} {
    rect $layer -8200 -3000 8200 -2400
    rect $layer -8200 4400 8200 5000
    rect $layer -8200 -2400 -7600 4400
    rect $layer 7600 -2400 8200 4400
}
contact psc 0 -2700
contact psc 0 4700
contact psc -7900 1000
contact psc 7900 1000
pin DA -2000 1500 1
pin DB 2000 1500 2
pin GA -2000 -800 3
pin GB 2000 -800 4
pin S 0 2800 5
pin BULK 0 -2700 6

select top cell
expand
box grow c 2um
drc style drc(full)
drc on
drc check
drc catchup
puts "STYLE [drc list style]"
puts "VIOLATIONS [drc listall why]"
extract style ngspice()
extract warn all
extract all
puts "FEEDBACK [feedback count]"
ext2spice lvs
ext2spice -o pair.spice
ext2spice cthresh 0
ext2spice -o parasitic.spice
puts "COMPLETE [tech name]"
quit -noprompt
