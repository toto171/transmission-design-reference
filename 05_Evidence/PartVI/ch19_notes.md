# Chapter 19 (Controlling the variator): writer notes

Lane B writer, Round 5, 2026-11-02. Chapter file `01_Book/RevB/chapters/ch19_controlling-the-variator.tex`, label `ch:cvtcontrol`, section prefix `cvc`. Rebuilt from Revision A Part IV chapter 12 (text lines 1150-2085). Check scripts `01_Book/RevB/tools/partVI_checks/ch19_recompute.py` (VI-19.01-VI-19.71, Revision A's numbers) and `ch19_bookrows.py` (VI-19.90-VI-19.189, new numbers). Both import cleanly with `python3 -I`.

Test build (scratch wrapper, pdflatex twice): 17 pages, no LaTeX errors, no undefined control sequences, no `ID?`. The unresolved references are all to other chapters: ch:beltvariator, ch:hydraulics, ch:toroidal, sec:hydsol, sec:hydpump, sec:hydshifttime, eq:hydcompliance.

Marker counts: `\pend` 30 (S15 14, S16 16); `\calib` 10 (CAL_S15_eta_vol ×2, CAL_S15_eta_mech ×2, CAL_S15_beta_eff, CAL_S15_p_min, CAL_S16_mu_eff, CAL_S16_S_clamp ×2, CAL_S16_kappa_map); `\rc` 98; `\nosrc` 6; `\std` 1 (no number).

## Sources read (ID, printed pages) and what they support

Page offsets used: Bonsen printed = pdf - 11; van der Meulen = pdf - 9; Vroemen = pdf - 11; Aladagli = pdf - 10.

- **L03-109** van der Meulen 2010 PhD (label `van der Meulen`). pp.18-19: P811 rig, Rexroth servo valves, 50 bar accumulator, 20/38 bar limits, eq.1.1. pp.79-82: WFC280 circuit (five spools, two solenoids, primary fed from secondary), bandwidth needs (15/25/1 Hz), eq.3.1 bulk modulus (E 1e9 Pa, r_V 0.005, kappa 1.4), 30 ms solenoid delay. pp.92-98: eq.3.31 cylinder dynamics with deformation capacitance, eq.3.37, 24 states. p.95: WFC280 is Mercedes-Benz. p.104: validation (<2 Hz good; rig limited to 10 Hz). pp.108, 134: interaction "quite severe". p.119: 40 bar. p.121: 6 Hz design bandwidth. Table 4.2 p.129: 6.14/3.57, 7.98/4.09. pp.138-145: no slip sensor, slip definition eq.5.5, safety strategies eqs.5.7-5.9, 1.3 production value, speed-ratio maximum (130/105 %, 145/143 %, 96.6/95.2, 99.7/98.7). pp.149-152: ESC scheme eqs.5.20-5.27, alpha_m 0.7, f_m 3 Hz, I 250, convergence about 100 s; phase-shift option. pp.156-157, 166-167: feedforward eq.5.33, torque fuse at about 1.3 % slip, rig inertias 3×/16×, pot-hole remark. pp.180-183: torque ratio eq.6.7, kappa map Fig.6.3, Ide eq.6.10, sigma Fig.6.5, pressure constraints (1 bar floor, 38 bar relief). pp.184-189: eqs.6.11, 6.13, 6.16-6.23, ESC 9 Hz / 1250. p.193 Table 6.1, pp.200-201: 0.6-1.8 Hz, GM 2.2, PM 45 deg, ||S|| < 5 dB. pp.206-214: modified EUDC test, tracking error 0.02/0.03, chattering 112-132 s, 358-361 s, switch at 29.262 s, 3.7 % quote of van der Noll. p.68 eq.2.84: dr_g/dF_s. p.77: 40 %/36 % NEDC loss split (quoted). Tables A.1 p.224, A.2 pp.225-226: P811 and WFC280 parameters.
- **L03-097** Bonsen 2006 PhD (label `Bonsen`). pp.7-10: 2500 N m reaction, at least 30 % over-clamping, 80 % average efficiency, half-crankshaft torque rise, Fig.1.7 energy flows, 69/82/87 % ladder. p.64 eq.3.40 (M_0 is an intercept). pp.73-77: Figs.4.4-4.6 (traction curves read), Fig.4.7 loss breakdown (read), Fig.4.8, Fig.4.9 and the 516.5 g fuel / 6.6 L/100 km text, p.77 optimum near the traction peak. pp.80-84: classic clamping, eqs.5.1-5.5, safety torque 30-50 N m, Fig.5.1 (read), eq.5.7, eq.5.9, CK2 actuation 5 Hz / 180 deg at 8 Hz. pp.86-89: obstacle and throttle-step simulations, Figs.5.7-5.9. p.91: beltbox P811 (A_p 259.8, A_s 124.0 cm2, 1-50 bar). p.93: centrifugal compensation. p.94: PI gains 5000 N, 8000 N/s; 1.5 Hz. p.96: slip peaks 2-6 %, 3 bar limit. p.99: CK2 content. pp.106-109: gain-scheduled PI, 4/12 dB, 1000 N m driveshaft (185 N m at secondary pulley), setpoints 1.5 %/3 %, up to 30 % and about 4 % efficiency gain, 0.66 MPa floor. pp.111, 115: Primera test car, belt wear under aggressive driving. pp.138-142: OOL strategy, stepped option, rate limiter.
- **L03-105** Vroemen 2001 PhD (label `TUe-Vroemen`). p.15: Kluger and Long 84.6 % / 88.4 %. p.78: binary roller-vane pump. p.85: pump floor 6 bar, 4 bar feasible. pp.102-105: conditional anti-windup, cascade structure, secondary feedforward for primary flow eqs.7.5-7.6, logarithmic ratio error, hand-over of ratio control to secondary.
- **L03-096** Aladagli 2016 PhD (label `Aladagli 2016`, alias already in build_citations.py). p.10: hydro-mechanical torque sensor robust but inefficient. pp.56-58: slip control not adopted in industry, sensor problems, Faust (20-70 Hz) and van der Noll (3 Hz) methods. pp.63-64: torque-sensor flow demand, 90 deg phase in micro-slip. p.105: shift speeds ±0.1-0.5 1/s.
- **L03-007** van der Sluis et al. 2013 (label `JSAE-Key-Technologies`). pp.2-3: loss split 42/29/15/8/6 %, mu_est 0.09 -> 0.10 (10 %), pressure plot with p_min 2 bar, pump switching 10-20 %, e-pump about 35 %, efficiency gain 0.3-0.6 % in OD, slip control as an option.
- **L03-047** Fuchs et al. (JTEKT) (label `JTEKT`). pp.25-27: ratio-controlled vs torque-controlled CVT; loading cam or model-based estimate as the only torque information.
- **L03-119** van Drogen and van der Laan 2004 (label `van Drogen 2004`, alias already in build_citations.py). pp.1, 13-14: macro slip acceptable to an extent, F-v adhesive-wear limit, Low more critical, fuel potential up to 5 %.
- **L03-054** Fu et al. 2022 Sensors (new label `Fu 2022`). pp.1, 15-17: 3.71 vs 3.41 %, Table 6 (79.77/82.84 %, 46.21/49.37 %, 15.87/14.90 kWh), Tables 7-8.
- **L02-057** Olivi 2013 (label `Olivi 2013`). p.57: bulk-modulus reduction factors vs air fraction (for the S15 conflict).
- **L01-006** Li and Sunden 2016 (existing alias), p.18: stall torque ratio about 2. Taken as cited in Rev B ch.11, not re-opened.
- **Benchmark pack B7** (datasheet.md, data.json): JF016E ratios 2.631-0.378 and coverage 7.0, reverse 0.745, two-tier valve body with 8 spools and a small-discharge pump (B7-S04, S05), Toyota launch gear, spread 7.5, +15 %, 9 deg belt, -40 % pulley inertia, +20 % shift speed, +6 % fuel economy (B7-S01, S02), Jatco -40 % friction (B7-S03). The pack has no pump displacement, pressures or clamping logic.

Also opened and not used for numbers: L03-117 (Stefanopoulou, control structure; no RGA), L03-118 (van der Laan 2004, companion of L03-119).

## New citation labels

| Label | Library ID | Note |
| --- | --- | --- |
| `Fu 2022` | L03-054 | Fu, Zhu, Liu, Hu, Sensors 22 (2022) 2131 |

`Aladagli 2016` (L03-096) and `van Drogen 2004` (L03-119) are already in build_citations.py ALIASES and citations.tex. All other labels used (`Bonsen`, `van der Meulen`, `TUe-Vroemen`, `JSAE-Key-Technologies`, `JTEKT`, `Olivi 2013`, `Li and Sunden 2016`) resolve now.

## Reasoning supplied without a printed source (`\nosrc`, and unmarked inferences)

1. §cvcthree: published CVT economy and driveability seldom describe the same calibration (`\nosrc`).
2. §cvcratio keyidea: the driveability reading of 1 Hz, i.e. rise times comparable to a stepped downshift and the preference for pre-planned ramps (`\nosrc`).
3. §cvcratio: computing an RGA would show how close a design is to failure of decentralised control (`\nosrc`).
4. §cvcesc keyidea: extremum seeking as a motorway feature (`\nosrc`).
5. §cvclaunch WE: the tan 11/tan 9 geometric argument as consistent with Toyota's +20 % shift speed (`\nosrc`).
6. §cvclaunch: ratio-return countermeasures and the hill-start failure (`\nosrc`).
7. Unmarked inferences: (a) the pump-limited ratio rate in the two worked examples combines WFC280 hydraulics with P811 Ide gains, flagged in the text as an order of magnitude; (b) the car-like inertias in the slip example are derived from van der Meulen's 3×/16× statement; (c) at the ESC dither, the actuator lag cancels because both signals are measured. That last is my reading of eqs.5.20-5.24, not a statement in the thesis.
8. Values read off plots, flagged "(read)" in the text: Bonsen Figs.4.5, 4.7, 5.1, 5.9; van der Meulen Figs.3.18, 6.3, 6.5.

## Revision A errors found (erratum box at the chapter end)

1. WFC280 called a Jatco circuit; it is Mercedes-Benz (L03-109 p.95, p.225).
2. Table 12.1 gave the WFC280 column the P811 rig's 20/38 bar limits, servo valves and 50 bar accumulator (L03-109 pp.18-19).
3. The 5 Hz rolloff / 180 deg at 8 Hz belong to the Jatco CK2 (L03-097 p.84); the 3 bar limit to Bonsen's beltbox (p.96); the 6 Hz figure is a design target on the rig (L03-109 p.121). Rev A merged all three into one "frequency response".
4. "Linear controller synthesised against the twenty-four-state model": the 24-state model is of the WFC280. The ratio controller was shaped on FRFs of the P811 rig (L03-109 pp.193-201).
5. The 7.98 -> 4.09 robust-design result is for the pressure loop, not the ratio loop, and the nominal side (6.14 -> 3.57) is reported (Table 4.2 p.129).
6. Supervisor: there is no release threshold of 0.02 (0.02 is the conventional tracking error, p.209). The 29.262 s switch happened once. The chattering is the pulley-allocation switch (p.211). The run is a ~400 s modified EUDC, not an 1180 s NEDC, so 23 s is 5.8 % of it, not 2 % (VI-19.22, VI-19.129).
7. "Raising the safety factor from 1.0 to 2.5 takes efficiency from 87 % to 69 %": 69/82/87 % is the whole-CVT part-load ladder (L03-097 pp.9-10); the S_f sweep runs about 0.85 -> 0.62-0.67 (Fig.5.1 p.82).
8. M_0 in K M_0 > -F_0 M_nu was defined as dmu/dF_s; Bonsen's M_0 is the intercept of the traction model (eq.3.40 p.64). Rev A's comparison of P = 5000 N with -F_0 M_nu dropped M_0, so the "chosen to sit at the boundary" argument is invalid.
9. Divergence times 46-66 ms came from slopes read off Rev A's own sketch; Bonsen's measured falling branch gives about 630 ms (VI-19.145).
10. "Slip setpoints are quoted, sources for them are not": the source is L03-097 p.108.
11. One "15 cm pothole ... 1000 N m ... 2500 N m" event is three statements: an obstacle simulation (pp.86, 89), a bench disc-brake test (pp.108-109) and the normal driveshaft reaction torque (p.7).
12. The "robustness margins" of 30 % (Low) and 5 % (High) are clamping-force distances between the speed-ratio and efficiency maxima (L03-109 pp.144, 156), not margins against disturbances. The factor-of-six explanation and the 29 % overload comparison are withdrawn.
13. The ESC phase warning applied the CK2's 8 Hz lag to a servo-valve rig. The demodulation also uses the measured pressure (eqs.5.20, 5.24), so actuator lag is common to both signals.
14. Launch sizing ignored the thrust ratio and the safety factor; it used stall ratio 1.9 and mixed Bonsen's 124.0 cm2 beltbox area with van der Meulen's 97.19 cm2. Corrected result: about 75 N m engine (VI-19.164) against Rev A's 108-138 N m.
15. Centrifugal head of 12 bar at 6000 rpm used assumed 30-90 mm radii. Van der Meulen's measured coefficients give 1.7 bar (secondary) and 6.3 bar (primary) equivalents.
16. "Erratum in the literature: 516.5 g CO2 is really fuel mass": Bonsen labels it total fuel consumption and converts it to 6.6 L/100 km himself (Fig.4.9, p.76). Rev A's erratum was itself an error.
17. Van der Noll's 3.7 % was "against a conventional automatic"; per the quote it is against conventional clamping control (p.214).
18. Bonsen's 6.6 L/100 km (NEDC simulation) was compared as -5.7 %/-25 % against Nissan's highway/combined figures, which are not like for like.
19. "Sheave bending shifts the ratio map by up to 20 %" used a 30 kN swing outside the measured 0-6 kN range; measured it is about 1.9 % (VI-19.131-132).
20. "Every point of variator efficiency is worth a point and a quarter": 40/33.25 = 1.20 (VI-19.71).
21. Arithmetic deviations above 0.5 %, otherwise harmless: VI-19.10-12 (2.0 kN / 20 N m / 13 % against 1.94 / 19.3 / 12.5), VI-19.23 (0.5 % against 0.54 %), VI-19.56 (1.3 against 1.34 bar).

## Spec items (for BACKLOG)

| Sheet | Step | Defect | Evidence |
| --- | --- | --- | --- |
| S16 v0.1 | 3 | Thrust-ratio range "0.6-2.0" is not supported by the held map (0.57-1.75). The default kappa map needs its source named (L03-109 Fig.6.3). | L03-109 p.181 |
| S16 v0.1 | 3 | No ratio-rate model: the sheet turns dr/dt into Q_shift but has nothing that turns a force imbalance into dr/dt. Add Ide's model r' = sigma(r) |omega_p| (F_p - kappa F_s) with a CAL mark for sigma (P811 map L03-109 Fig.6.5). | L03-109 eq.6.10 pp.181-183; L03-097 pp.42-43 |
| S16 v0.1 | 2, outputs | p_sec, p_pri are outputs but the method has no centrifugal term c omega^2 and no spring preload; F = A p + c omega^2 (+ spring) is needed to compute pressures. | L03-109 eq.6.11 p.184; L03-097 p.93 |
| S16 v0.1 | 2, §6 | No minimum-pressure (floor) mark for the variator; the floor (2-6.6 bar in sources) caps overdrive savings. Suggest CAL_S16_p_min. | L03-007 Fig.5; L03-097 pp.96, 109; L03-105 p.85 |
| S16 v0.1 | 2, §6 | "Modern slip-controlled CVTs run S_clamp 1.05-1.15" and the default 1.08: no held evidence of production slip control; 1.3 is the stated production value. | L03-096 p.56; L03-109 p.142 |
| S16 v0.1 | 2 | No torque feedforward or engine-torque-estimate uncertainty term; the sources treat feedforward as primary protection. | L03-097 Fig.5.9; L03-109 eq.5.33 |
| S16 v0.1 | 1, 5 | Body text "usually the secondary at low ratio?" is an unresolved question; at Low the primary (smallest radius) is critical. | S16.2 with P811 radii |
| S16 v0.1 | 1, 3 | Ratio convention i_var = r_s/r_p is the inverse of the control literature's r_g = r_p/r_s; kappa maps and Ide gains are tabulated against r_g/r_omega. The sheet should say which convention its kappa map uses. | L03-109 p.140 |
| S15 v0.3.1 | §6 CAL_S15_beta_eff | The air term x_air/(p n) omits the air's own compression (Jelali-Kroll form, factor (p0/p)^(1/n)), overstating it by about 11.6× at 30 bar gauge. Also gauge vs absolute p is unstated. | L03-109 eq.3.1 p.81 |
| S15 v0.3.1 | 4 (S15.3) | No structural (deformation) compliance term; for a CVT pulley cylinder it is about 15× the oil compliance at 30 bar. | L03-109 eq.3.31 p.92, Table A.2 |
| S15 v0.3.1 | 6 | CAL_S15_p_min 4.5 bar basis "practice" does not cover a variator circuit. | as above |

## Library defects

- None found in the files opened. Manifest pages match for L03-097 (172), L03-109 (261), L03-105 (223), L03-096 (161).
- Device-side: the session disk (/sessions) was full and the device VM restarted mid-task, clearing /tmp scratch. Extraction was redone from staged copies in the container. Nothing was written outside the four permitted files apart from scratch, and nothing of mine is left under $HOME.

## Not verified / open

- Bonsen Fig.4.5 slopes, Fig.4.7 values, Fig.5.1 range, Fig.5.9 peak (about 9 %), and van der Meulen Figs.3.18, 6.3, 6.5 are read off plots (two significant figures).
- The slip unit of Bonsen's P = 5000 N, I = 8000 N/s is not stated; the comparison with the stability bound is left open in the text.
- van der Sluis et al. 2006 (40 %/36 % NEDC loss split) and van der Noll et al. 2009 (3.7 %) are quoted second-hand from L03-109; neither is in the library (candidates for TO_SOURCE).
- No held source gives a hydro-mechanical torque sensor's gain, hysteresis or flow; no production clamping pressure for B7 units.
- Li and Sunden 2016 p.18 (stall ratio about 2) is taken from Rev B ch.11, not re-read.
- The ref names into ch18 (ch:beltvariator) and ch20 (ch:toroidal) assume the labels in WRITER_BRIEF; sections of ch18 are referred to by chapter only.
