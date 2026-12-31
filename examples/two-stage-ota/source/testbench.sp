Synthetic OTA follower: nominal operating point and AC return ratio
.include circuit.sp
.temp 27
Vrail vp 0 1.8
Vin stim 0 dc 0.9 ac 1
Xdut stim y y vp 0 EmberOTA width=8u bias=40u comp=1.2p
Cload y 0 2p
.control
op
let power_uw = -v(vp)*i(Vrail)*1e6
print power_uw v(y)
ac dec 100 1 10G
let loop = v(y)/(v(stim)-v(y))
let gain_db = db(loop)
let margin_deg = 180 + 180/pi*cph(loop)
meas ac gain find gain_db at=1
meas ac crossover when gain_db=0 fall=1
meas ac phase_margin find margin_deg when gain_db=0 fall=1
quit
.endc
.end
