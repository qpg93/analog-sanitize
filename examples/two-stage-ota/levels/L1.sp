* Identity-only release. Authorized synthetic models and absolute values remain.
.model model_n nmos (level=1 vto=0.40 kp=100u lambda=0.04)
.model model_p pmos (level=1 vto=-0.40 kp=50u lambda=0.06)
.subckt S1 a b c d e params: u1=8u u2=40u
M1 n1 a n2 e model_n W={u1} L=1u
M2 c b n2 e model_n W={u1} L=1u
M3 n1 n1 d d model_p W=16u L=1u
M4 c n1 d d model_p W=16u L=1u
I1 n2 e {u2}
.ends S1
.subckt S2 a b c d e params: k1=8u k2=40u k3=1.2p
X1 b a n1 d e S1
+ u1={k1} u2={k2}
M1 c n1 e e model_n W=32u L=1u
M2 c n2 d d model_p W=64u L=1u
M3 n2 n2 d d model_p W=16u L=1u
I1 n2 e 20u
C1 n1 e 100f
C2 n1 c {k3}
.ends S2
