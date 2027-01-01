# Chapter 26 notes (final drives)

Sources read on the page 2026-11-07 (pdftotext; printed page = pdf page + offset):
L09-016 (pdf p1 = 54), L09-013 (pdf p1 = 66), L09-019 (pdf p1 = 58), L09-028 (pdf pages used), L09-030 (pdf p1 = 60),
L09-032 (printed = pdf − 8), L09-017 (pdf p.1), L07-097.

S08 numbers: spec v0.1.2 formulas evaluated in tools/partVIII_checks/ch26_bookrows.py on L09-032 Table 4.2.1. The S08 module and results/S08.json were not read (round 8 stage 3 instruction).

Supplied reasoning, not in a source:
- Worked example closing remark: a bearing arrangement sized on drive alone misses the coast reversal; preload must hold through it.
- 'Traction' and 'thrust' in L09-032 Table 4.2.1 read as Zug/Schub, drive/coast.
- Force signs in the G31.75 worked example: drive takes the out-of-mesh sign from the design rule (S08 step 4, L09-013 p.72), not from a check of that set's hand and rotation.
- The efficiency conflict's suggestion that the two figures may describe different operating points.

L09-013 p.72 d0 relation: the operator between the two cosine terms is garbled in the text layer; the chapter cites it for the direction of the enlargement only.

Identity check: L09-013 p.71 F_y/F_x and F_z/F_x equal S08.2 (rows VIII-26.30, .31, difference 0).
