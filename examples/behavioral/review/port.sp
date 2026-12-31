* Linear small-excursion port approximation. Internal voltages are scaled states.
.subckt portfit p n y top ref
Bstate z ref I=1m*(v(z,ref)-165*(v(p,n)-0.005941))
Efeedback t ref y ref -4.6
Cstate z t 233p
Bdrive y ref I=7.8u*(v(y,ref)-0.5*v(top,ref)+0.005941)-147u*v(z,ref)
Efeed u ref z ref -0.2
Cport y u 1.2p
.ends portfit
