# Analyze a synthetic current-scaling cell

Explain when the output sink current should track the reference, and which terminal voltage limits that relationship. Name the missing data needed to predict the error quantitatively.

```spice
.SUBCKT CELL REF OUT VSS
M1 REF REF VSS VSS N_GENERIC W={WU} L={LU}
M2 OUT REF VSS VSS N_GENERIC W={WU} L={LU} M=3
.ENDS CELL
```

Both devices have the same positive unit dimensions. A positive reference current is injected into `REF`. `VSS` is the reference rail. The device class and multiplicity are disclosed; absolute sizes, biases and process models are not. Treat this as a connectivity fragment, not a runnable deck. Separate ideal reasoning from model-dependent conclusions.
