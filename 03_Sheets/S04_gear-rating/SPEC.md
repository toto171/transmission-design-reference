# S04 · Gear rating — specification

Version 0.2.3 · 2026-11-07 · Stage 4 · Gate G3 · rulings round 5 applied [E] · rulings round 6 applied [E] · rulings round 9 applied [E]

v0.2.3 (BACKLOG 218, 194 (Fable 218, RULINGS_2026-11-07_fable.md; RULINGS_2026-11-07_round9.md 'Lane E, per spec'; applied by lane E 2026-11-07)): the §10 tab line lists the built workbook (`Scuffing` added); tab lists compare as sets; local-use line (§166, §194(c)), which gains U, W for the EHL groups (global U_EHL, W_EHL).

v0.2.2 (rulings 2026-11-02 round 6, RULINGS_2026-11-02_round6.md §137(a)–(d), §122(a)–(d), §128(e); applied by lane E): §137(a) CAL_S04_Ktau_per 0.45 (replaces 0.4) and CAL_S04_Kmaterial 1.0, basis L05-017 Fig. 5 with Table 1 (τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium); §137(b) step 6: Y_β,2019 = (1 − ε_β β/120)/cos³β with ε_β ≤ 1, β ≤ 30° (source L07-008 Fig. 5), the 2006 form 1 − ε_β β/120 under iso_edition = 2006, both printed, default-run difference 0.988 vs 0.850 at β 18°; §137(c) the + 0.04 (L05-017 eq. 1) is kept, §9 says L07-079 eq. 8 omits it; §137(d) μ_m is evaluated once at the pitch point C, a local μ_m(path) is an option, off by default; §122(a) the iso_edition switch covers only Y_β; §122(b) Z_β = 1/√cos β is the ISO form in 2006 and 2019 (DIN 3990's √cos β is the other), not an edition difference (round 5 §118(2) corrected on this point, ERRATA 24 stands); §122(c) step 2 states Z_NT = (5 × 10⁷/N)^(1/13.2) with the end points as anchors; §122(d) the θ_S derivation is kept as information, scuffing NOT_RUN without CAL_S04_theta_S; §128(e) S04 receives f_ma,rss for the rating and f_ma,wc for the static/overload check.

v0.2.1 (rulings 2026-11-02 round 5, RULINGS_2026-11-02_round5.md §118, §119(a)–(d), §114(c), §93; applied by lane E): §118 f_pb in K_Hα is max(f_pb, f_fα) per ISO 6336-1:2006 §8.3.4 with F_tH = F_t K_A K_v K_Hβ (reproduces L07-009 at +0.4 %), and the sheet carries an `iso_edition` switch (2019 forms by default where the library holds them, 2006 forms for the L07-009 benchmark; the 2006 differences are listed in step 6); §119(a) θ_S has no default, CAL_S04_theta_S is supplied by the user from the oil's FZG test and the scuffing screen is NOT_RUN without it; §119(b) CAL_S04_Ktau_per 0.4 and CAL_S04_Kmaterial 1.0 as unsourced defaults (basis "ISO/TS 6336-4 values as remembered by the spec owner — unverified"), lane D to correct or confirm from L05-017 eqs. 4–9 and L07-079; §119(c) μ_m of the Schlenk/ISO 14179-2 form uses the sum velocity v_ΣC, L07-043 eq. 10 is not used; §119(d) α_p(θ) from the S20 fluid record when given, else constant with the note; §114(c) history clause deleted; §93 symbols of the method text have rows in the symbol table (§4a).

v0.2 (ruling 2026-11-01, lane B/D findings, DECISION_LOG): K_Fβ exponent N_F = (b/h)²/[1 + b/h + (b/h)²]; partial-contact K_Hβ = √(2x); flank-fracture exposure carries + 0.04 and K_material. σ_FP/σ_HP are permissible stresses in MPa (NOTATION: not an S24 class).

## 1 Purpose

Rates every gear pair against the load spectrum for the five flank and root failure modes a production gearbox is signed off on: tooth bending fatigue, pitting, scuffing, micropitting and tooth flank fracture, plus a static strength check at the overload events. Follows the ISO 6336 family with the AGMA 2101 form as a cross-check. Reports safety factors, Miner damage sums and the governing failure mode per gear.

## 2 Position in the chain

Inputs from: S03 (geometry, forces, v_t), S02 (spectrum per gear and overload events), S05 (mesh misalignment and K_Hβ input, tip relief), S20 (oil viscosity, film parameter), S24 (material class, allowable stresses, hardness, case depth, quality grade, surface roughness).
Outputs to: gate G3 (safety factors), S05 (load for micro-geometry design), S24 (steel/process demands), S25 (margins), S26 (torque density evidence), book ch. on gear rating.

## 3 Inputs

| Symbol | Name | Unit | Typical | From |
| --- | --- | --- | --- | --- |
| geometry | full pair geometry | — | — | S03 |
| spectrum | (T, n, N) bins per gear, overload events | — | — | S02 |
| σ_H,lim, σ_F,lim (σ_FE) | allowable stress numbers per ISO 6336-5 quality (ML/MQ/ME) | MPa | Eh MQ: ≈1,500; σ_FE ≈ 850–920 (σ_F,lim ≈ 425–460 with Y_ST = 2) | S24 |
| HV_surf, HV_core, CHD | surface/core hardness, case depth at 550 HV | HV, HV, mm | 700–780; 350–450; 0.6–1.2 | S24 |
| Q, R_a, R_z | accuracy grade, roughness | –, µm | 5–7; 0.4–0.8 / 3–5 | S24 |
| f_Hβ, f_pt, f_pb, f_fα | tolerance values from Q (ISO 1328) | µm | per grade | S24/S23 |
| f_ma,rss, f_ma,wc, f_sh | manufacturing misalignment in two forms, f_ma,rss (root-sum-square; used for the rating, steps 4–10) and f_ma,wc (worst case; used for the static/overload check, step 11); shaft-deflection misalignment | µm | 5–30 | S05 (f_ma from S23)/S06 |
| C_β, C_a | lead crown and tip relief applied | µm | 5–20; 5–25 | S05 |
| ν_40, ν_100 | oil kinematic viscosities | mm²/s | 25–75 / 5–11 | S20 |
| FZG scuffing load stage, GFT class | oil test results | –, – | ≥ 12; GFT-high | S20 `CALIBRATE` |
| θ_S (`CAL_S04_theta_S`) | ISO/TS 6336-20 scuffing temperature from the oil's FZG stage; no default, the scuffing screen is NOT_RUN without it | °C | — | user, from the oil's FZG test |
| K_τ,per, K_material (`CAL_S04_Ktau_per`, `CAL_S04_Kmaterial`) | permissible-shear and material factors of the flank-fracture screen | –, – | 0.45; 1.0 | `CALIBRATE` defaults (L05-017 Fig. 5 with Table 1, Medium) |
| α_p(θ) | pressure–viscosity coefficient of the oil at temperature θ (G_M of step 9) | mm²/N | — | S20 fluid record (oil card); constant if not given |
| iso_edition | edition of the ISO 6336 Y_β form: 2019 or 2006 (the switch covers only Y_β) | – | 2019 (default); 2006 for the L07-009 benchmark | user / benchmark |
| S_Hmin, S_Fmin | required safety factors at the spectrum | – | 1.0–1.2 / 1.2–1.5 | user (programme rule) |
| K_A | application factor (1.0 when a spectrum is used) | – | 1.0 | rule |

Local use (RULINGS_2026-11-02_round7.md §166; RULINGS_2026-11-07_round9.md §194(c)): this sheet writes N_i (global N_L,i), W_t (W_t,AGMA), Z_R (Z_R,AGMA), and U, W for the EHL speed and load groups (global U_EHL, W_EHL).

## 4 Outputs

| Symbol | Name | Unit | Consumed by |
| --- | --- | --- | --- |
| S_H, S_F | pitting and bending safety at the spectrum (via Miner, as equivalent safety) | – | gate G3 |
| D_H, D_F | Miner damage sums over the spectrum | – | gate G3, S25 |
| S_S (θ_B /θ_S), S_λ (λ_GF/λ_GFP) | scuffing and micropitting safety | – | gate G3, S20 |
| A_FF | flank-fracture material exposure | – | gate G3, S24 |
| S_static | static root strength at overload events | – | gate G3 |
| governing | failure mode with the lowest margin per gear | — | report |
| K_v, K_Hβ, K_Hα, K_Fβ, K_Fα | the factors actually used | – | S05, report |

## 4a Symbols used in the method text

Symbols of §5 that are not rows of §3 or §4.

| Symbol | Name | Unit | Typical / source |
| --- | --- | --- | --- |
| F_t | nominal tangential force at the reference circle | N | — (S03) |
| b | face width | mm | — (S03) |
| m_n | normal module | mm | — (S03) |
| u | gear ratio z_2/z_1 | – | — (S03) |
| d_1, d_w1 | pinion reference and working pitch diameter | mm | — (S03) |
| z_1 | pinion tooth count | – | — (S03) |
| n_1 | pinion speed | rpm | — |
| σ_F0, σ_F | nominal and calculated tooth-root stress | MPa | — |
| σ_H0, σ_H | nominal and calculated contact stress | MPa | — |
| σ_FP, σ_HP | permissible root and contact stress | MPa | — |
| σ_FP,static, σ_HP,static | permissible stresses at the overload events | MPa | — |
| Y_F, Y_S | tooth form and stress-correction factors | – | — |
| Y_β, Y_B, Y_DT | helix, rim-thickness and deep-tooth factors | – | — |
| Y_β,2019, Y_β,2006 | helix factor in the 2019 and 2006 forms (S04.4, S04.5) | – | 0.988 / 0.850 at β 18° (default run) |
| ε_β, β | overlap ratio (ε_β ≤ 1 in Y_β); helix angle (β ≤ 30° in Y_β) | –, ° | S03 |
| Y_Sg | grinding-notch stress-correction term | – | — |
| Y_ST, Y_NT, Y_δrelT, Y_RrelT, Y_X | stress-correction, life, relative notch-sensitivity, relative surface and size factors (root) | – | Y_ST = 2.0 |
| Y_M | reversed-bending factor (planetary gears, idlers) | – | 0.7 |
| Z_H, Z_ε, Z_β, Z_B,D | zone, contact-ratio, helix and single-pair-contact factors | – | — |
| Z_E | elasticity factor | √MPa | 189.8 steel–steel |
| Z_NT, Z_L, Z_v, Z_R, Z_W, Z_X | life, lubricant, velocity, roughness, work-hardening and size factors (contact) | – | Z_NT = (5·10⁷/N)^(1/13.2): 1.6 at 10⁵ → 1.0 at 5·10⁷ (Eh) |
| S_F, S_H | safety factors against root and pitting failure | – | — |
| S_F,static | required static root safety | – | — |
| K_v, K_Hβ, K_Hα, K_Fβ, K_Fα | dynamic, face and transverse load factors | – | K_Hα 1.0–1.1 for Q ≤ 6 |
| F_tH | determinant tangential load for K_Hα: F_t K_A K_v K_Hβ | N | — |
| N (Z_NT) | number of load cycles | – | — |
| N (K_v) | resonance ratio n_1/n_E1 | – | — |
| n_E1 | resonance speed of the pinion | rpm | — |
| c_γα, c_γβ | mesh stiffness (transverse; face) | N/(mm·µm) | — |
| m_red | reduced mass of the pair | kg/mm | — |
| B_p, B_f, B_k | dynamic-factor parameters (pitch, profile form, tip relief) | – | — |
| K (in K_v) | dynamic-factor sum of B_p f_pb,eff, B_f f_fα,eff, B_k C_a terms | – | — |
| f_pb, f_pb,eff | base-pitch deviation and its effective value | µm | per Q (ISO 1328) |
| f_fα,eff | effective profile-form deviation | µm | — |
| F_βx, F_βy | initial and running-in-reduced equivalent misalignment | µm | — |
| B_1, B_2 | misalignment-weighting factors (crowning) | – | 0.5 crowned |
| y_β | running-in allowance of the misalignment | µm | — |
| F_m | mean tangential load F_t K_A K_v | N | — |
| N_F, b/h | exponent of K_Fβ; face width to tooth height ratio | – | — |
| x | load-carrying width fraction in partial contact | – | — |
| s_Fn, h_Fe, ρ_F | root chord, bending arm, root radius at the critical section | mm | — |
| D, N_i, N_i,perm, D_max | Miner sum; cycles in bin i; permissible cycles; limit | – | D_max 0.7 / 0.8 |
| θ_B, θ_M, θ_oil, θ_S | contact, bulk, oil and permissible scuffing temperature | °C | θ_S: no default |
| θ_fl, θ_fl,max, θ_fl,int | flash temperature, its maximum and its integral mean | K | — |
| μ_m | mean coefficient of friction (Schlenk / ISO 14179-2), evaluated once at the pitch point C | – | — |
| μ_m(path) | local coefficient of friction along the path of contact; option, off by default | – | — |
| v_ΣC | sum velocity at the pitch point | m/s | — |
| X_M, X_B, X_α, X_Γ, X_S, X_mp | scuffing temperature factors (geometry, material, load sharing, multiple-mesh) | – | — |
| θ_M,T, X_W,relT, θ_fl,max,T | test-gear bulk temperature, relative welding factor, maximum flash temperature (FZG test) | °C, –, K | standard's table |
| h (film), ρ_n, G_M, U, W, S_GF | minimum film thickness; normal radius of relative curvature; material, speed and load parameters; sliding parameter | µm, mm, –, –, –, – | — |
| α_p(θ) | pressure–viscosity coefficient at temperature θ (in G_M) | mm²/N | S20 fluid record; else constant |
| λ_GF, λ_GFP, λ_GFT, W_W | film parameter, permissible, test value, structure factor | – | λ_GFT 0.14 (GFT-high) |
| A_FF, τ_eff, τ_per, y | flank-fracture exposure; effective and permissible shear stress; depth | –, MPa, MPa, mm | A_FF,max ≤ 0.8 |
| K_τ,per, K_material | permissible-shear and material factors | – | 0.45; 1.0 (L05-017 Fig. 5, Table 1) |
| HV(y) | hardness profile over depth | HV | — (S24) |
| s_t, s_c | AGMA bending and contact stress | MPa | — |
| W_t, K_o, K_s, K_H, K_B, Y_J, Z_R, Z_I, m_t | AGMA tangential load, overload, size, load-distribution, rim-thickness, geometry (bending, pitting) factors; transverse module | N, –, mm | — |

## 5 Method

The sheet implements ISO 6336-1/-2/-3:2019 Method B throughout (the standard's own general method), with the `iso_edition` switch (2019 by default; 2006 for the L07-009 benchmark run). The switch covers only Y_β (S04.4 against S04.5, step 6); no other 2006/2019 difference is switched. Z_β = 1/√cos β is the ISO form in both editions. The equations are as published in open summaries, the KISSsoft and MESYS documentation, and the NASA/AGMA literature. Equation-level page references are resolved by the builder to library IDs; the standard itself is cited, not copied.

1. **Nominal stresses.** Bending (ISO 6336-3): σ_F0 = (F_t /(b m_n)) Y_F Y_S Y_β Y_B Y_DT; σ_F = σ_F0 K_A K_v K_Fβ K_Fα. Contact (ISO 6336-2): σ_H0 = Z_H Z_E Z_ε Z_β √[(F_t /(d_1 b)) (u+1)/u]; σ_H = Z_B,D σ_H0 √(K_A K_v K_Hβ K_Hα). Z_E = 189.8 √MPa for steel–steel. *Confidence High.*

   (S04.1) σ_F = (F_t/(b m_n)) Y_F Y_S Y_β Y_B Y_DT · K_A K_v K_Fβ K_Fα
   (S04.2) σ_H = Z_B Z_H Z_E Z_ε Z_β √[F_t (u+1)/(d_1 b u)] · √(K_A K_v K_Hβ K_Hα)

2. **Permissible stresses.** σ_FP = σ_F,lim Y_ST Y_NT Y_δrelT Y_RrelT Y_X /S_Fmin (Y_ST = 2.0); σ_HP = σ_H,lim Z_NT Z_L Z_v Z_R Z_W Z_X /S_Hmin. Safety: S_F = σ_FP S_Fmin /σ_F etc. Life factors Y_NT, Z_NT from the ISO 6336-6 S-N curves per material class (Eh: Y_NT = 2.5 at 10³ cycles → 1.0 at 3·10⁶; Z_NT = (5·10⁷/N)^(1/13.2) between the anchors 1.6 at 10⁵ and 1.0 at 5·10⁷, with the optional long-life decline to 0.85 at 10¹⁰ when pitting is not permitted). *Confidence High (method), Medium-high (transcribed curve points — verify).*

3. **Dynamic factor K_v** (Method B): resonance ratio N = n_1 /n_E1 with n_E1 = (30,000/(π z_1)) √(c_γα /m_red) from the mesh stiffness c_γα and the reduced mass m_red of the pair; subcritical/ main-resonance/ supercritical branches with B_p, B_f, B_k from the profile-form deviation and tip relief. Automotive layshaft gears at v_t ≤ 20 m/s are almost always subcritical: K_v = 1 + N K (K from B_p f_pb,eff, B_f f_fα,eff, B_k C_a). *Confidence High.*

4. **Face load factors K_Hβ, K_Fβ** (Method B/C): effective misalignment F_βx = 1.33 B_1 f_sh + B_2 f_ma,rss (with f_sh from S06 and f_ma,rss from manufacturing tolerances, S05/S23; the worst-case form f_ma,wc is used only in the static/overload check, step 11), reduced by running-in y_β; K_Hβ = 1 + F_βy c_γβ /(2 F_m/b) if the load is carried over the full width, else √(2 F_βy c_γβ /(F_m/b)) — the standard's two branches, continuous at F_βy c_γβ/(2 F_m/b) = 1 where both give 2; crowning enters through B_1, B_2 (= 0.5 for appropriately crowned gears). K_Fβ = K_Hβ^N_F with N_F = (b/h)²/[1 + b/h + (b/h)²] (ISO 6336-1). *Confidence High.*

5. **Transverse load factors K_Hα, K_Fα**: from f_pb, running-in, c_γα and the total load, with F_tH = F_t K_A K_v K_Hβ and f_pb replaced by max(f_pb, f_fα) (ISO 6336-1:2006 §8.3.4: the larger profile-form deviation replaces the base-pitch deviation when larger); for Q ≤ 6 automotive gears typically 1.0–1.1. *Confidence High.*

6. **Form, stress-correction and helix factors**: Y_F, Y_S from the 30° tangent root fillet of the generated profile (the standard's Method B algorithm for the critical section s_Fn, bending arm h_Fe, root radius ρ_F — implemented numerically from the rack parameters, including protuberance and grinding notch Y_Sg); Y_β by (S04.4) under `iso_edition` 2019 and by (S04.5) under `iso_edition` 2006 (source of S04.4: L07-008 Fig. 5, which it reproduces including the plateaus); Y_B rim thickness; Y_DT deep-tooth; Z_H, Z_ε, Z_β, Z_B/Z_D per the standard, Z_β = 1/√cos β (the ISO form in 2006 and 2019; DIN 3990's √cos β is the other, not an edition difference); Z_L, Z_v, Z_R lubricant/velocity/roughness for σ_H,lim ≥ 1,200 MPa (nearly 1.0 for case-hardened gears with ν_40 ≥ 50 and R_z ≤ 4); Z_W = 1 for equal-hardness pairs; Y_X, Z_X size factors (1.0 at m_n ≤ 5). *Confidence High.*

   (S04.4) Y_β,2019 = (1 − ε_β β/120)/cos³β, ε_β ≤ 1, β ≤ 30° (β in degrees in the bracket)
   (S04.5) Y_β,2006 = 1 − ε_β β/120, bounded (`iso_edition` = 2006)

   The default runs differ by this factor alone: Y_β = 0.988 (S04.4) against 0.850 (S04.5) at β 18°.

7. **Spectrum and Miner (ISO 6336-6).** For each bin i, compute σ_F,i, σ_H,i; find the permissible cycles N_i,perm on the S-N curve (through Y_NT, Z_NT as functions of N); damage D = Σ N_i /N_i,perm ≤ 1 (programme rule: ≤ 0.5–0.8 to hold a safety margin — set via S_min). Report the equivalent safety factor as the factor by which all torques would have to be scaled to make D = 1. For gears in planetary sets (and idlers) use alternating bending Y_M = 0.7 on σ_F,lim (ISO 6336-3 reversed-loading factor) and count both flanks. *Confidence High.*

   (S04.3) D = Σ_i N_i /N_perm(σ_i) ≤ D_max

8. **Scuffing (ISO/TS 6336-20, flash temperature).** Contact temperature θ_B = θ_M + θ_fl,max along the path of contact with θ_fl = μ_m X_M X_B X_α X_Γ (…) in the standard's form; mean coefficient of friction μ_m by the Schlenk / ISO 14179-2 form with the sum velocity v_ΣC, evaluated once at the pitch point C (ISO 14179-2 defines it there; a local μ_m(path) along the path of contact is an option, off by default; L07-043 eq. 10 is a different fit and is not used); bulk temperature θ_M = θ_oil + 0.47 X_S X_mp θ_fl,int (approx.). The permissible θ_S (ISO/TS 6336-20, from the oil's FZG scuffing load stage A/8.3/90, θ_S = θ_M,T + X_W,relT θ_fl,max,T with the test-gear values from the standard's table; this derivation is kept as information) has no default: it is supplied by the user as `CAL_S04_theta_S` from the oil's FZG test, and the scuffing screen is NOT_RUN without it; safety S_S = (θ_S − θ_oil)/(θ_B − θ_oil) ≥ 1.5–2. Cross-check with the integral temperature method (6336-21). *Confidence High (method), θ_S of the actual oil is a user-supplied `CALIBRATE` input.*

9. **Micropitting (ISO/TS 6336-22).** Minimum specific film thickness λ_GF,min over the path of contact from the Hamrock-Dowson-type film h = 1,600 ρ_n^0.8 G_M^0.6 U^0.7 W^−0.13 S_GF^0.22 (standard's form; G_M uses α_p(θ) from the S20 fluid record when the oil card gives it, else a constant α_p, noted in the report), against λ_GFP = W_W λ_GFT with λ_GFT from the FVA 54 micropitting test (GFT-high ≈ 0.14 at the reference conditions; the oil's actual value is `CALIBRATE`). S_λ ≥ 1.0–1.4. *Confidence High (method), Medium (λ_GFT transcription).*

10. **Tooth flank fracture (ISO/TS 6336-4).** Material exposure A_FF(y) = τ_eff(y)/τ_per(y) + 0.04 along the depth below the contact, with τ_per(y) = K_τ,per · K_material · HV(y) from the hardness profile and τ_eff including the residual-stress terms (the ISO/TS 6336-4 / Witzig form as reproduced in L05-017 eqs. 1–3; the + 0.04 is L05-017 eq. 1; K_τ,per = 0.45 and K_material = 1.0 as `CAL_S04_Ktau_per` and `CAL_S04_Kmaterial`, basis L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium); A_FF,max ≤ 0.8 (programme rule). Needs the case-depth and hardness profile from S24; where only CHD is known, build the profile with the standard's generic curve. *Confidence Medium-high.*

11. **Static strength.** At each overload event from S02 (peak torque, few cycles): σ_F ≤ σ_FP,static = σ_F,lim Y_ST Y_NT(10³) /S_F,static (Y_NT = 2.5 for case-hardened) and no tip/flank yielding: σ_H ≤ σ_HP,static (Z_NT = 1.6). The face load factors of this check use the worst-case manufacturing misalignment f_ma,wc from S05. *Confidence High.*

12. **AGMA 2101 cross-check** (optional column): s_t = W_t K_o K_v K_s (1/(b m_t)) (K_H K_B /Y_J) and s_c = Z_E √(W_t K_o K_v K_s K_H /(d_w1 b) · Z_R /Z_I). A difference of more than 15 % in safety factor between ISO and AGMA on the same pair is flagged for review (they differ systematically in K_v and root geometry; the flag is a sanity check, not a failure). *Confidence High.*

## 6 Calibration marks

| Placeholder | Default | Basis | Test that fills it |
| --- | --- | --- | --- |
| `CAL_S04_sigmaHlim_Eh` | 1,500 MPa (MQ) | ISO 6336-5 class values as transcribed in open sources | FZG pitting test of the actual steel/process; OEMs often qualify ME (1,650) or above |
| `CAL_S04_sigmaFE_Eh` | 920 MPa (MQ, core ≥ 30 HRC) | ISO 6336-5 | pulsator test; shot peening typically adds 15–30 % (separate factor `CAL_S04_peen_factor`, default 1.0) |
| `CAL_S04_peen_factor` | 1.0 | — | pulsator comparison peened vs unpeened |
| `CAL_S04_FZG_stage` | 12 | typical GL-4/ATF/DCTF results | FZG A/8.3/90 of the programme oil |
| `CAL_S04_lambda_GFT` | 0.14 (GFT-high at 90 °C) | FVA 54 class | FVA 54 micropitting test of the oil |
| `CAL_S04_theta_S` | none (no default; scuffing screen NOT_RUN without it) | supplied by the user from the oil's FZG test (ISO/TS 6336-20) | FZG scuffing test of the oil |
| `CAL_S04_Ktau_per` | 0.45 | L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium | open reproduction of the ISO/TS 6336-4 factor table and of K_pH,σRS,max (library) → cheap sweep |
| `CAL_S04_Kmaterial` | 1.0 | L05-017 Fig. 5 with Table 1: τ_per 315 N/mm² at 700 HV, 199 N/mm² at 440 HV; Medium | open reproduction of the ISO/TS 6336-4 factor table and of K_pH,σRS,max (library) → cheap sweep |
| `CAL_S04_AFF_perm` | 0.8 | ISO/TS 6336-4 guidance | flank-fracture test history |
| `CAL_S04_D_max` | 0.7 bending, 0.8 pitting | programme practice | field return correlation |
| `CAL_S04_Smin` | S_F 1.3, S_H 1.1 at the spectrum | common automotive values | programme rule |

## 7 Benchmark case

Two checks. (a) Reproduction of a published ISO 6336 worked example (an open KISSsoft verification case, a NASA RP-1152/AGMA example, or a thesis in collection 07 that tabulates all factors): every factor and both safety factors within 1 % of the published values. (b) Plausibility on B1 or B2: with the pack's torque rating and the S03 geometry (public tooth counts) and the S02 default spectrum, S_H and S_F at the spectrum should come out in 1.0–1.6 for the most-loaded pair with MQ allowables; a result outside 0.8–2.0 indicates a wrong input or a wrong factor and is logged.

## 8 Acceptance tests

- Worked-example reproduction (a) as the primary test.
- Each factor function tested against at least one tabulated point (Y_F/Y_S for a standard rack at z = 20, x = 0; K_v subcritical branch; K_Hβ both branches; Z_NT and Y_NT endpoints).
- Miner sum with a one-bin spectrum equals the single-point safety relation.
- Planetary/idler reversed bending applies Y_M.
- Workbook and module agree on the benchmark to 4 significant figures.

## 9 Pitfalls and source conflicts

- K_A = 1.0 with a spectrum; using K_A = 1.25–1.5 on top of a spectrum double-counts. The sheet refuses K_A ≠ 1 when a spectrum is attached, unless a flag is set.
- σ_F,lim vs σ_FE: ISO 6336-5 tabulates σ_FE (with Y_ST = 2 included). Entering σ_FE where σ_F,lim is expected doubles the bending allowable — the most common error in home-built sheets. The sheet names the input `sigma_FE` and divides internally.
- Root geometry by the 30° tangent method must use the actual rack (protuberance, grinding stock); a shaved vs a ground root differs in Y_S by up to 10 %.
- ISO and AGMA K_v definitions are inverse in form (AGMA's K_v ≥ 1 multiplies load; older AGMA used division). Keep the 2101 convention.
- The long-life decline of Z_NT (0.85 at 10¹⁰) is optional in the standard; OEM practice typically keeps Z_NT = 1.0 beyond 5·10⁷ with "pitting not permitted" — adopted here; logged as a decision.
- L07-079 eq. 8 omits the + 0.04 of L05-017 eq. 1; the sheet keeps + 0.04.
- Flank fracture needs residual-stress profiles that are rarely public; the default profile is a placeholder and the exposure is reported as "indicative" until S24 supplies measured data.

## 10 Build notes

Module `s04_gear_rating.py`: `factors/` sub-package (one function per factor with docstring citing the clause), `rating.py` with `rate_pair(pair, spectrum, material, oil, options) -> RatingResult`, `miner()`, `scuffing()`, `micropitting()`, `flank_fracture()`, `static_check()`, `agma_crosscheck()`. The S-N curves are data tables in `sn_curves.json` with their source. Workbook: `Cover`, `Inputs`, `Material`, `Oil`, one `Pair_<k>` sheet with all factors visible (a reviewer must be able to follow every number), `Spectrum`, `Summary`, `Scuffing`, `Benchmark`, `Calibrations`.
