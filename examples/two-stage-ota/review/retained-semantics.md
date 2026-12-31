# Owner key: what must survive

- The source cell takes `pos, neg, out, top, bot`. Its input instance passes the negative input first. In the aliased cells, `X1 b a ...` preserves this reversal. Node `n1` in the parent is not the child's local `n1`. Keep model names disjoint from node names even under case folding.
- Increasing the positive gate current drive through the right device pulls down the internal drive node. The second stage inverts again. The external load is not the compensation capacitor. This sign trace assumes the intended bias and operating region; it is not an independent measurement.
- Matched widths are a single knob. Round 1 sets both to 8.8 um, tail bias to 38 uA and compensation to 1.26 pF. Round 2 sets them to 9.2 um, 36 uA and 1.38 pF. Do **not** multiply 8.8 by 1.15.
- Input drive and feedback behavior survive in the interface description, but physical device roles and intermediate connections do not. The unrelated placement problem tests an array constraint, not the complete amplifier or original placement.
