# Layout tasks

## Decide what the solver must produce

- **Original transistor layout:** requires the actual device graph, legal dimensions, pin assignments and appropriate kit access. Do not promise a drop-in layout if any are replaced. Original LVS cannot be established against an independent proxy.
- **Block placement or routing:** provide approved or regenerated outlines, pin access, layers, interconnect, keep-outs and routing obstructions. This does not test transistor matching inside the blocks.
- **Independent benchmark:** preserve the *kind of layout problem*, not the source graph. Choose an unrelated public or synthetic template. Give the solver a complete proxy circuit or placement problem, not an empty behavioral shell.

## Construct an independent challenge

Select a few coarse demands: unit-count bands, ratio groups, symmetry axes, orientation restrictions, opportunities for shared diffusion, pin access, sensitive routing, power distribution or isolation. Avoid exact source fingerprints. Build new nets and legal devices from the chosen template, using only an approved kit. Keep a local record of which skills the case actually exercises.

For **assistance**, state known matching, shielding and symmetry constraints if allowed. For **evaluation**, decide if inferring constraints is being tested. If so, provide the proxy connectivity and specs but withhold inferred groups, preferred arrangements and golden layout. Do not disguise a solution as a comment or filename.

## Keep an owner-side challenge profile

For each demand record the coarse original challenge, independently chosen proxy rule, evidence of success and omitted effects. For example, test first-order gradient rejection using a new ratio group; compare unit-weighted centroids and relative edge exposure. Keep pin access, sensitive-net shielding and well isolation separate. A grid without wires or layers can ask for routing reasoning, not measure parasitics. Do not conflate missing evidence with a zero error.

Check hard legality before analog quality. Compare multiple legal placements with different matching properties and include an invalid control. For a blind test keep inferred pairs, scores and reference arrangements out of the solver's context. Never equate matching quality with one prescribed permutation.

## Match the claims to the evidence

- For abstract placement, check unit coverage, overlaps, allowed sites, orientation, group geometry and pin accessibility. Mark unmodeled routing or process effects explicitly.
- For a physical layout, require the appropriate kit and verification decks. Check DRC and LVS against the **task's** netlist before comparing area, matched-route parasitics or post-layout specs under the same testbench.
- For transistor proxies record per-finger W/L, multiplicity, gate orientation, shared source/drain identities and dummy terminal ties. Verify guard continuity and substrate contacts, not just bounding boxes. Compare matched access, vias, shielding and extracted couplings. A legal bridge can short two nets, while a legal pad can unbalance a matched route without changing connectivity. Include both as separate negative controls. Distinguish incident capacitance from effective loading or a full RC simulation.
- Do not claim equivalent difficulty from similar counts alone. Compare independent baselines under the same rules and budgets if difficulty calibration matters. Do not transfer a proxy placement back to the private design.
