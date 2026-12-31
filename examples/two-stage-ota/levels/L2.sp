* Connectivity illustration, not executable: generic devices and unbound symbols.
.subckt S1 a b c d e
M1 n1 a n2 e N_GENERIC W={WA} L={LA}
M2 c b n2 e N_GENERIC W={WA} L={LA}
M3 n1 n1 d d P_GENERIC W={WB} L={LB}
M4 c n1 d d P_GENERIC W={WB} L={LB}
I1 n2 e {IA}
.ends S1
.subckt S2 a b c d e
X1 b a n1 d e S1
M1 c n1 e e N_GENERIC W={WC} L={LC}
M2 c n2 d d P_GENERIC W={WD} L={LD}
M3 n2 n2 d d P_GENERIC W={WE} L={LE}
I1 n2 e {IB}
C1 n1 e {CA}
C2 n1 c {CB}
.ends S2
