* Synthetic Project Sandlark. No foundry data.
.model toy_n nmos (level=1 vto=0.40 kp=100u lambda=0.04)
.model toy_p pmos (level=1 vto=-0.40 kp=50u lambda=0.06)
.subckt EmberPair neg pos node top bot params: wi=8u tail=40u
M31 ref neg src bot toy_n W={wi} L=1u
M32 node pos src bot toy_n W={wi} L=1u
M33 ref ref top top toy_p W=16u L=1u
M34 node ref top top toy_p W=16u L=1u
Itail src bot {tail}
.ends EmberPair
.subckt EmberOTA pos neg out top bot params: width=8u bias=40u comp=1.2p
Xfront neg pos drive top bot EmberPair
+ wi={width} tail={bias}
M41 out drive bot bot toy_n W=32u L=1u
M42 out vb top top toy_p W=64u L=1u
M43 vb vb top top toy_p W=16u L=1u
Iref vb bot 20u
Cnode drive bot 100f
Cstab drive out {comp}
.ends EmberOTA
