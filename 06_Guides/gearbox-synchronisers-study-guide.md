# Gearbox Synchronisers: How They Work and How to Design Them

Sep 26, 2026 · Project guide (standalone; to be merged into Revision B Part III — this copy is frozen)

Errata applied in Revision B, not here: "free flight" (sections 3, 9, 12) becomes "free travel"; the chamfer friction symbol μ_D becomes μ_z and the cone friction μ becomes μ_c in the compendium's notation table (Appendix A). The equations are unchanged.

## 1. Why gearboxes need synchronisers

A synchroniser is a small oil-lubricated cone brake with a mechanical lock. It matches the speed of the gear being selected to its shaft, and only then lets the dog teeth engage. Hoerbiger, a major synchroniser supplier, describes synchronisers as cone brakes that brake or accelerate the gearbox input side ([Hoerbiger, *Basics of Synchronizers*, 2013](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

**The speed-mismatch problem.** In a constant-mesh gearbox every gear pair is always in mesh. The selectable gears spin freely on bearings, and a sliding sleeve with internal dog teeth locks the chosen one to its shaft ([Wikipedia: Manual transmission](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)). At the moment of a shift, the new gear and its shaft turn at different speeds, and dog teeth cannot mesh across a large speed difference.

A concrete case (the worked example in section 8 reuses these numbers): 1st gear 3.5:1, 2nd gear 2.0:1, upshift at 5,000 rpm.

- Output shaft: 5,000 ÷ 3.5 = 1,429 rpm. Road speed sets this, and it barely changes during a quick shift.
- The 2nd-gear wheel is still driven from the input side: 5,000 ÷ 2.0 = 2,500 rpm.
- Mismatch at the synchroniser: about 1,071 rpm. The whole input side must slow until the input shaft turns at 1,428.6 × 2.0 = 2,857 rpm.

**Before synchronisers, drivers matched speeds themselves.** Double-declutching a downshift means: clutch down, select neutral, clutch up, blip the throttle to spin up the layshaft, clutch down, select the lower gear, clutch up ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)). Sliding-mesh gearboxes that needed this were nicknamed "crash boxes".

**What a synchroniser adds** (with the clutch pedal down, so the engine is disconnected):

1. **Friction.** A cone clutch between a ring and the gear speeds up or slows down the input-side inertia (clutch driven plate, input shaft, countershaft and free gears) until the speeds match.
2. **Blocking.** The same friction torque holds a blocker ring (also called a baulk ring) in the sleeve's path, so the dog teeth cannot engage until the speeds are equal.

**A short history.** Sources disagree on which car first had synchromesh on every forward gear, and on when that became standard, so the table keeps to milestones confirmed by the maker or by a detailed history.

| Year | Milestone |
| --- | --- |
| 1953 | ZF S 6-55, with ZF's blocking "A-synchronisation": the first fully synchronised commercial-vehicle gearbox ([ZF heritage timeline](https://www.zf.com/mobile/en/company/strategy/heritage_zf/heritage.html)) |
| 1952 | ZF introduces its blocking synchroniser, "A-synchronisation", in the S 4-15 car gearbox ([ZF](https://www.zf.com/mobile/en/company/strategy/heritage_zf/heritage.html)) |
| 1947 | Porsche patents its split-ring synchroniser ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)) |
| 1934 | ZF's "Allsynchron" car gearbox synchronises all gears, using synchroniser cones ([ZF](https://www.zf.com/mobile/en/company/strategy/heritage_zf/heritage.html)) |
| 1930 | ZF adds multi-plate ("lamella") synchronisation to its Aphon gearbox ([ZF](https://www.zf.com/mobile/en/company/strategy/heritage_zf/heritage.html)) |
| Aug 1928 | Cadillac starts production of Earl A. Thompson's "Synchro-Mesh" for all 1929 Cadillac and LaSalle models: 2nd and 3rd gear only, metal-to-metal cones, engagement timed by hydraulic plungers ([Curbside Classic](https://www.curbsideclassic.com/blog/tech/1929-cadillac-lasalle-synchro-mesh-transmission-shifting-is-made-simple-and-clashing-of-gears-is-ended/)) |
| 1918–1922 | Thompson files (1918) and is granted (1922) US patent 1,435,430 ([Curbside Classic](https://www.curbsideclassic.com/blog/tech/1929-cadillac-lasalle-synchro-mesh-transmission-shifting-is-made-simple-and-clashing-of-gears-is-ended/)) |

Naunheimer et al.'s history tables give different dates for two of the ZF items (a lock synchroniser in 1938, the S 6-55 in 1957); the dates above are ZF's own. The 1928 Cadillac unit timed the shift instead of blocking it. The blocker ring, which physically holds the sleeve back until speeds match, is what stops a driver forcing the sleeve through too early.

## 2. Anatomy of a synchroniser

Nearly every car synchroniser today is a blocker-ring unit (the "Borg-Warner" or "ZF-B" design) built from the nine parts below. Schaeffler calls this cone-type blocking synchroniser the current standard for mechanical manual transmissions ([Schaeffler, *Intermediate Rings for Multi-Cone Synchronizer Systems*, 2007](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)).

[Drawing in the live guide: blocker-ring synchroniser · upper half-section, parts 1–9]

The hub turns with the shaft and the engagement ring turns with the gear. The sleeve bridges the two only after the blocker ring lets it through.

| No. | Part | Also called | What it does |
| --- | --- | --- | --- |
| 1 | Shaft | output shaft, main shaft | Carries the hub on splines; the free gears turn on it on bearings |
| 2 | Hub | synchroniser body | Splined to the shaft. Guides the sleeve, holds the struts, and has three notches that let the blocker ring turn only through a small clearance |
| 3 | Sleeve | shift sleeve, sliding sleeve, collar | Slides axially on the hub; its internal teeth have roof-shaped (chamfered) ends |
| 4 | Struts (usually three) | detents, keys, thrust pieces | Spring-loaded. They centre the sleeve in neutral and press the blocker ring onto the cone as a shift starts; Hoerbiger quotes 50–100 N for this detent force |
| 5 | Blocker ring | baulk ring, synchroniser ring | Internal friction cone with oil-clearing grooves; external teeth with roof-shaped chamfers that block the sleeve until speeds match |
| 6 | Engagement ring | clutch body, gear cone body | Steel ring fixed to the gear (laser-welded in Schaeffler's example); carries the mating friction cone and the chamfered dog (engagement) teeth |
| 7 | Free gear | constant-mesh gear, loose gear | Always in mesh with its partner; turns freely until the sleeve locks it to the shaft |
| 8 | Needle bearing | needle roller bearing | Lets the free gear turn on the shaft |
| 9 | Shift fork | selector fork | Rides in the sleeve groove and pushes it; its neutral position sets the rings' running clearance |

Sources for the table: [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf) for the parts and their functions; [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger) for the detent force and the fork's role.

Three details matter later in the design sections:

- **Wear gap.** The axial clearance between the blocker ring and the engagement ring is the wear reserve. As the cones wear, the ring creeps toward the gear; once the gap closes, the flat faces take the axial load, the cone loses its wedge action and most of its torque, and the synchroniser clashes ([Stockinger et al., 2020](https://d-nb.info/1216791449/34)).
- **Back taper.** The sleeve teeth and engagement teeth carry back tapers that stop the sleeve walking out of gear under load ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).
- **Extra cones.** Double- and triple-cone units add an inner ring, locked to the blocker ring by lugs, and an intermediate ring, locked to the gear. Each extra cone surface adds friction torque for the same sleeve force ([Stockinger et al.](https://d-nb.info/1216791449/34)).

## 3. How a shift happens, phase by phase

A synchronised shift has two jobs in a fixed order: the cone brakes the speed difference to zero while the blocker ring holds the sleeve back, and only then does the sleeve pass through and mesh with the dog teeth. The table follows the sleeve from neutral into gear, combining the descriptions from [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf), [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger) and [Li et al., 2017](https://doi.org/10.1177/1687814017691410).

| # | Phase | What happens | Shift force |
| --- | --- | --- | --- |
| 1 | Free travel | The fork moves the sleeve off neutral, carrying the struts with it | Low |
| 2 | Pre-synchronisation | The struts press the blocker ring onto the cone and start squeezing out the oil. The small friction torque turns the ring within its hub-notch clearance until its chamfers sit in front of the sleeve chamfers ("indexing") | Detent force only (Hoerbiger: 50–100 N) |
| 3 | Main synchronisation (blocking) | Sleeve chamfers press on ring chamfers, so the full shift force now loads the cone. Cone torque exceeds the chamfers' turning torque, so the ring stays in the way while the speed difference falls to zero | Highest; the first force peak and the longest phase |
| 4 | Unblocking (ring turn-back) | At zero slip the friction torque vanishes. The chamfer force turns the ring, and the free gear with it, back; the sleeve teeth pass through the ring's tooth gaps | Drops quickly |
| 5 | Second free travel | The sleeve moves on toward the engagement teeth. Drag torque can open up a small new speed difference here | Low |
| 6 | Second bump | Sleeve chamfers meet the engagement-tooth chamfers and must rotate the gear to line teeth up with gaps | A second, shorter peak; felt at the knob if large |
| 7 | Engaged | The sleeve slides fully onto the engagement teeth; back tapers hold it in gear under load | Falls to zero |

Lovas et al. (2006) split the same process into eight phases; Li et al. use eight stages for a self-energising unit, which adds a boost-force stage between phases 2 and 3 ([Li et al.](https://doi.org/10.1177/1687814017691410)).

Three effects run through the whole sequence:

- **The cone does not grip at once.** The oil film has to be squeezed out first, so friction passes through viscous, mixed and dry (boundary) stages ([Li et al.](https://doi.org/10.1177/1687814017691410), after Paffoni et al.). The threads and axial grooves on the cone exist to speed this up: the sooner the oil leaves, the sooner torque builds ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)).
- **Drag torque never switches off.** Oil churning and most bearing friction try to slow the input side; clutch drag and the free gears' own bearings can act differently, so measure the net drag at the synchroniser. Net slowing drag helps an upshift, which needs the input side to slow down, and fights a downshift, which needs it to speed up ([Li et al.](https://doi.org/10.1177/1687814017691410); [Wazir, 2013](http://rspublication.com/ijst/aug%2013/43.pdf)).
- **The driver feels two peaks.** The long synchronisation peak is the effort of braking or speeding up the inertia; the second bump is the effort of lining up the dog teeth. Designers try to keep the second one small ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

## 4. The physics

Five relations govern a cone synchroniser: cone torque, the self-locking limit, the blocking condition, synchronisation time and friction energy. The torque and blocking equations appear in the Schaeffler and Hoerbiger design guides and in the FZG (TU Munich) research cited below; Hoerbiger also gives the friction-work and lining-load formulas.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| F_a | Axial force from the sleeve on the blocker ring | N |
| α | Cone angle, between the cone surface and the axis | ° |
| μ | Dynamic friction coefficient on the cone | – |
| d_m | Mean cone diameter | m |
| n | Number of friction cones | – |
| β | Chamfer (roof) angle: included angle between the two flanks of a blocker tooth tip | ° |
| μ_D | Friction coefficient on the chamfers | – |
| d_D | Pitch diameter of the blocker teeth | m |
| J | Inertia to be synchronised, reflected to the synchroniser | kg·m² |
| Δω | Speed difference at the synchroniser | rad/s |
| T_d | Drag torque, reflected to the synchroniser | N·m |
| t_R | Slip (synchronisation) time | s |
| A | Total friction area | mm² |

### 4.1 Cone torque: the wedge that multiplies force

The cone is a wedge. Pushing the ring axially with F_a presses the surfaces together with a much larger normal force, and friction acts at the mean radius:

F_N = F_a/sin α; T_c = n μ F_a d_m/(2 sin α)

This is the friction torque formula used by [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf), [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger) and [Stockinger et al.](https://d-nb.info/1216791449/34). For multi-cone units whose cones differ, Schaeffler sums one d·μ/sin α term per cone. At α = 7.5°, 1/sin α = 7.66, so every newton at the sleeve presses the cones together with about 7.7 N.

### 4.2 Self-locking: why the angle cannot be smaller

The wedge that multiplies force can also jam. If the static friction coefficient exceeds tan α, self-locking can occur: the ring can stick on the cone after synchronisation ([Stockinger et al.](https://d-nb.info/1216791449/34)). Hoerbiger lists this self-locking as a cause of 1st or reverse refusing to engage at standstill.

μ_static < tan α

| Cone angle α | Force multiplication 1/sin α | Self-locking limit tan α |
| --- | --- | --- |
| 6° | 9.57 | 0.105 |
| 6.5° | 8.83 | 0.114 |
| 7° | 8.21 | 0.123 |
| 7.5° | 7.66 | 0.132 |
| 10° | 5.76 | 0.176 |
| 12° | 4.81 | 0.213 |

The trade-off is direct: a smaller angle gives more torque but less margin against jamming. Schaeffler puts the standard single-cone angle at 6°–7°, "slightly above" self-locking, and multi-cone angles typically at 7°–12°, where several cones share the torque.

### 4.3 Blocking: the heart of the design

The chamfers turn the sleeve's axial force into a torque that tries to rotate the blocker ring out of the way. Hoerbiger calls it the blocking release torque; it is also called the index torque:

T_z = F_a (d_D/2) · (1 − μ_D tan(β/2))/(μ_D + tan(β/2))

Blocking holds while the cone torque exceeds it, T_c > T_z. Dividing both sides by F_a gives the minimum friction coefficient the cone must keep ([Stockinger et al.](https://d-nb.info/1216791449/34), citing the German edition of Naunheimer et al.):

μ > μ_lock = (d_D/(n d_m)) sin α · (1 − μ_D tan(β/2))/(μ_D + tan(β/2))

Three consequences follow:

- **F_a cancels.** Blocking depends only on geometry and friction, so pushing harder cannot force a correctly designed synchroniser through before the speeds match.
- **Friction is the weak point.** If μ falls below μ_lock (hot or wrong oil, a degraded lining), the ring releases early and the gear clashes. Chamfer friction works the other way: it resists the ring turning back, so a low μ_D is a worst case too. For the FZG test units, Stockinger et al. calculated μ_lock = 0.083 (single cone), 0.069 (double) and 0.049 (triple).
- **The chamfer angle is the tuning knob.** A larger β flattens the tooth tips, lowers T_z and raises blocking safety. A smaller β gives more turning force to swing the ring back promptly once speeds match ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf); [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

### 4.4 Synchronisation time and reflected inertia

The cone torque, helped or hindered by drag, changes the speed of the input-side inertia. With the output speed treated as constant during the short slip:

upshift: t_R = J Δω/(T_c + T_d); downshift: t_R = J Δω/(T_c − T_d)

J is every rotating part of the input side referred to the speed ω_s of the gear being synchronised. Each part counts with the square of its speed ratio, as in [Wazir's overview](http://rspublication.com/ijst/aug%2013/43.pdf):

J = Σ_k J_k (ω_k/ω_s)²; J = J_in i² (synchroniser on the output shaft)

Here J_in is the whole input side (clutch driven plate, input shaft, countershaft, free gears) referred to the input shaft, and i is the ratio of the gear being engaged. The square matters: the same input side looks four times heavier to a 2.0:1 gear's synchroniser than to a direct-drive one.

### 4.5 Friction energy and the loads on the lining

The cone turns the energy of the relative motion into heat. With constant torques the slip speed falls linearly, so W = T_c · Δω · t_R / 2; substituting t_R gives Hoerbiger's formula, which includes drag. With drag neglected it reduces to ½ J Δω², the kinetic energy of J spinning at the slip speed:

W = ½ (J Δω ∓ T_d t_R) Δω ≈ ½ J Δω² (− upshift, + downshift)

This heat is not the input side's whole change in kinetic energy: the rest passes to or from the output shaft through the hub. In the worked example (section 8) the input side loses about 739 J, but only 201 J becomes heat in the cone; the other 537 J goes to the output.

The lining is then judged on four specific loads, all per unit friction area ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)):

q_A = W/A; P_mA = q_A/t_R; p_m = T_c/(μ (d_m/2) A); v_max = π d_max Δn/60; P_max,A = p_m v_max μ

q_A is the specific friction work (J/mm²), P_mA the mean specific friction power (W/mm²), p_m the mean contact pressure (N/mm²), v_max the peak sliding speed (m/s, with Δn in rpm) and P_max,A the peak specific power at the start of the slip. Each has a limit that depends on the lining and the oil (section 6).

**Wear uses the same wedge.** Schaeffler gives the axial wear path as V_ax = V_rad / sin α: at 7.5°, 0.1 mm of radial cone wear moves the ring 0.77 mm axially, eating into the wear gap from section 2. V_rad here is the wear depth normal to the cone surface, almost radial at these angles, and wear on the ring and on the gear cone adds up.

## 5. Types of synchroniser

The strut-type blocker-ring synchroniser dominates passenger cars; the other types trade cost, size and shift feel against capacity. Wazir's overview groups blocker-ring units into strut and pin types, with multi-cone units as a strut-type variant ([Wazir, 2013](http://rspublication.com/ijst/aug%2013/43.pdf)).

| Type | How it works | Typical use | Trade-offs |
| --- | --- | --- | --- |
| Constant-load | A spring or ball detent loads the cone; nothing blocks the sleeve | The earliest automotive form | The driver can overpower the detent and engage before speeds match ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Blocker ring, strut type (single cone) | Sections 2–4 of this doc | Passenger cars and light trucks; Schaeffler calls it the standard unit | Sharp engagement, low noise, good service history, tolerant of tolerance stack-up; limited capacity in a tight space ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Multi-cone (double, triple; quadruple in isolated cases) | Intermediate and inner rings add cone surfaces | Mainly 1st and 2nd gear, where speed differences and shift forces are highest | In Schaeffler's comparison a triple cone cut shift force by about 40% versus a single cone; costs more and can raise drag ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf); [Stockinger et al.](https://d-nb.info/1216791449/34)) |
| Pin type | Chamfered blocker pins hold the sliding member off until the cone torque falls away | Medium-duty trucks | High capacity for the space and cheap to service; less positive feel, some engagement "click", may need shimming ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Disc (multi-plate) | Friction discs and plates replace the cone | High-performance gearboxes (per Schaeffler); ZF added multi-plate (lamella) synchronisation to its Aphon gearbox in 1930, per ZF | Almost instantaneous synchronisation and large inertia capacity; needs a wider case ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf); [Naunheimer et al.](https://doi.org/10.1007/978-3-642-16214-5)) |
| Porsche split ring | A split ring expands under the synchronising torque, raising its own contact pressure, and releases once speeds match | Porsche patented it in 1947 (per Wikipedia) | Very powerful; sensitive to material variation and dimensional accuracy ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Self-energising (servo) cone | A mechanism turns part of the friction torque into extra axial force; in Li et al.'s unit a claw plate compresses a disc spring | High-effort gearboxes; Li et al. model one in a 14-speed manual gearbox | In Li et al.'s multibody simulation: 843 N peak shift force and 0.28 s synchronisation, versus 1,686 N and 0.44 s for a modelled variant without the mechanism ([Li et al.](https://doi.org/10.1177/1687814017691410)) |
| None (plain dog clutch) | Speeds are matched by the driver or by electronic control | Motorcycles and racing cars; many heavy trucks; some electric drives | Lighter and simpler; needs skill, or a controller that can drive the speeds together (electric drives: Tian et al.; Wazir) ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)) |

**Why multi-cone units help.** The cone torques add, so torque grows with the number of cones for the same sleeve force. For identical cone diameters and chamfers, μ_lock falls by the same factor, so blocking also becomes safer (section 4.3). Real inner cones are smaller and chamfers often differ, so the gain is smaller: the FZG single, double and triple units have μ_lock of 0.083, 0.069 and 0.049. The costs are extra parts, higher cost and more drag ([Stockinger et al.](https://d-nb.info/1216791449/34)).

## 6. Friction materials and lubrication

The friction pair and the oil decide whether the design numbers survive the gearbox's life, because blocking only works while μ stays above μ_lock (section 4.3). Schaeffler states the conflict plainly: blocking needs a sufficiently high sliding friction coefficient throughout the slip, while shift comfort favours a low one ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)).

The mating cone on the gear side is almost always case-hardened steel at about 60 HRC ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)). The ring side is where the choices are:

| Ring material or lining | Typical use | Notes |
| --- | --- | --- |
| Special brass or bronze, thread-cut cone | Passenger-car single cones | Standard and low-cost. Common alloys: manganese bronze (usually forged, high strength), aluminium bronze (usually die cast, good wear), silicon-manganese bronze ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf); [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)) |
| Steel ring with a thick molybdenum layer | Commercial-vehicle single cones | A hard but brittle coating with generally good friction ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf); [Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Sintered bronze-based layer | Commercial vehicles and multi-cone units | Schaeffler lists scatter-sintered bronze layers; Hoerbiger offers sinter linings as a more wear-resistant replacement for molybdenum-coated brass rings |
| Carbon lining | High-load and high-performance units | Tolerates higher pressure, friction work and power than other linings, but conducts heat poorly, so small multi-cone units are expected to run hot; in the FZG tests, though, the single-cone units deteriorated more, because their blocker rings deformed more and ran hotter locally ([Stockinger et al.](https://d-nb.info/1216791449/34)); cost keeps it mostly in high-performance gearboxes ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)) |
| Filled fluorocarbon or organic composite coatings | Thin friction layers on a strong ring | Good friction and good resistance to jamming ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)) |
| Hardened steel intermediate ring, ground and honed | The middle ring of multi-cone units | Uniform wall thickness gives even cone contact; some carry a thin molybdenum layer ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)) |

**The cone surface is engineered, not just smooth.** Threads and axial grooves cut through the oil film so torque builds quickly. Schaeffler quotes about 40 grooves per inch on brass or bronze cones and about 20 on lined ones, and warns that too many grooves make the ring clamp prematurely. In its single-cone example, roughness fell from Ra 0.5 µm new to 0.35 µm after run-in and 0.25 µm after the cycle test, and malfunctions began from Ra 0.2 µm.

**The oil is part of the friction pair.**

- Synchroniser cones run in boundary friction: the surfaces are separated only by a thin film of chemical reaction layers and lubricant molecules. Friction-modifier (FM), anti-wear (AW) and extreme-pressure (EP) additives therefore change μ ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)).
- Suppliers screen each customer oil with each lining to find its friction level, and viscosity sets the drag torque that shapes shift quality ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).
- Cold, thick oil takes longer to clear from the cone and raises drag, which can cause "cold clash" ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger); [Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)).
- Heat shortens life: in FZG carbon-lining tests, raising the oil temperature from 80 °C to 95 °C cut the cycles to failure by a factor of four (double-cone unit, one load stage). Häggström reported hot spots above 200 °C on a carbon-fibre lining, with degradation and heavy wear from about 230–250 °C ([Stockinger et al.](https://d-nb.info/1216791449/34)).

**Published load levels, for orientation only.** Real limits depend on the lining and the oil, so take them from the lining supplier's data sheets, measured in your oil ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

| Source | Context | Mean pressure p | Specific friction work q |
| --- | --- | --- | --- |
| Sinterstahl patent [EP0716247A1](https://patents.google.com/patent/EP0716247A1/en), 1996 | "Typical to high" loads in vehicle gearboxes | 3–4.5 N/mm² | 0.3–0.45 J/mm² |
| [Stockinger et al.](https://d-nb.info/1216791449/34), 2020 | Deliberate overload tests on carbon-lined car synchronisers, sliding speeds 4.5–8.0 m/s | 4.0 N/mm² | 0.7–1.1 J/mm² |

## 7. Designing a synchroniser, step by step

Sizing a synchroniser means finding the smallest, cheapest friction system that meets the target time and shift force in every load case, keeps blocking safe at the worst-case friction coefficient, and stays inside the lining's load limits. The steps follow the calculation basics published by [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger) and [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf); steps 4–8 usually take several passes.

1. **Collect the inputs.** Hoerbiger's list: installation space, inertia to be synchronised, speed differences, torque to be transmitted, the transmission oil, the customer's targets (synchronisation time, shift travel, shift force, drag torque, load cycles), the interfaces (spline data, gear clearances, sleeve groove) and the validation tests.
2. **Define the load cases.** For each cone list every upshift and downshift that uses it, skip shifts, cold-oil shifts and credible misuse. Capacity has a downside too: Schaeffler notes that a strong multi-cone unit synchronises a mistaken 3rd-to-1st change at 80 km/h in about 0.2 s, which can damage the clutch lining.
3. **Compute inertia and speed differences.** Refer every input-side part to the synchroniser, J = J_in · i² for an output-shaft synchroniser, and get Δω from the ratios and shift speed (section 4.4). Take inertias from the CAD model: the clutch driven plate plus everything geared to the input shaft.
4. **Find the cone torque the target time needs.** T_c = J · Δω / t_R − T_d for an upshift, or + T_d for a downshift.
5. **Choose the friction system and size the cone.** Pick the lining and a design μ from supplier data measured in your oil. Set α just above self-locking (6°–7° single cone, 7°–12° multi-cone), d_m as large as the package allows, and the number of cones n. Then F_a = 2 · sin α · T_c / (n · μ · d_m). If that force is too high for the driver's hand through the lever ratio, or for the actuator in an AMT or DCT, Hoerbiger's remedies are a larger d_m, more cones, a higher μ, or a smaller α while keeping μ < tan α.
6. **Check blocking at the worst-case friction coefficient.** Choose the chamfer angle β and pitch diameter d_D so that μ_min stays above μ_lock with margin (section 4.3). μ_min must cover degradation of lining and oil over the life and cold oil that is slow to clear from the cone (Hoerbiger's clash causes), plus faster deterioration at high oil temperature (Stockinger et al.). Pair it with the lowest credible chamfer friction μ_D, since chamfer friction helps blocking. Wear is handled separately, by the wear gap.
7. **Check release.** The highest static friction coefficient must stay below tan α.
8. **Check the lining loads and wear.** Compute q_A, P_mA, p_m, v_max and P_max,A for every load case and compare them with the lining limits. For high-energy cases, check surface temperature as well, since peak temperature drives lining damage ([Stockinger et al.](https://d-nb.info/1216791449/34)). Size the wear gap for the life using V_ax = V_rad / sin α.
9. **Design the engagement side.** Chamfer the engagement teeth to keep the second bump small, add back taper against jump-out, and check the torque capacity of sleeve, hub and engagement ring; Hoerbiger uses FEM for these parts.
10. **Set pre-synchronisation and interfaces.** Choose the detent force (Hoerbiger: 50–100 N) and guide the struts well; Schaeffler warns that badly centred struts can keep pre-loading a ring, wearing it prematurely. Hoerbiger recommends keeping the fork's neutral position within ±0.35 mm and the hub-to-gear clearance at 0.4 mm or less.
11. **Validate.** Test on a component rig such as the ZF/FZG SSP-180, then in a transmission rig and in the vehicle with shift-quality measurement (section 10).

## 8. Worked example: sizing a 2nd-gear synchroniser

A single-cone 2nd-gear synchroniser with a realistic cone meets a 0.25 s target for the 1→2 upshift at 5,000 rpm with 519 N of sleeve force. Its blocking margin at worst-case friction is thin until the chamfer angle goes from 120° to 125°, and its lining loads stay below published "typical to high" levels. A double cone would cut the force to 268 N and make blocking robust. Every number below was computed in code from these inputs. Values marked "assumed" are illustrative round numbers; replace them with your own.

| Input | Value | Basis |
| --- | --- | --- |
| Gear ratios | 1st 3.5:1, 2nd 2.0:1 (3rd 1.4:1 for the downshift check) | Assumed |
| Shift speed | 5,000 rpm in 1st | Assumed |
| Input-side inertia at the input shaft, J_in | 0.008 kg·m² | Assumed; take yours from CAD |
| Target synchronisation time | 0.25 s | Assumed |
| Cone: mean diameter d_m, width b, angle α | 72.3 mm, 8.0 mm, 7.5° | FZG single-cone test synchroniser EK73 ([Stockinger et al.](https://d-nb.info/1216791449/34)) |
| Double-cone alternative: mean cone diameters | 73.0 and 66.9 mm, same 7.5° angle | FZG double-cone test synchroniser DK73 ([Stockinger et al.](https://d-nb.info/1216791449/34)) |
| Cone friction: design μ and worst case μ_min | 0.10 and 0.08 | Assumed |
| Chamfer friction: nominal μ_D and worst case | 0.10 and 0.05 | Assumed |
| Blocker-tooth pitch diameter d_D; chamfer angle β | 84 mm; 120° as a first try | Assumed, not the EK73's own chamfers: for the real EK73, Stockinger et al. calculate μ_lock = 0.083 |
| Drag torque at the input shaft | 1.0 N·m | Assumed |

1. **Speed difference.** From section 1, the 2nd-gear wheel must fall from 2,500 rpm to the output speed of 1,428.6 rpm. Δn = 1,071.4 rpm, so Δω = 1,071.4 × 2π/60 = 112.2 rad/s.
2. **Reflected inertia.** J = J_in × i² = 0.008 × 2.0² = 0.032 kg·m².
3. **Cone torque**, ignoring drag for now: T_c = J × Δω / t_R = 0.032 × 112.2 / 0.25 = 14.36 N·m. Cross-check at the input shaft: 0.008 × 224.4 / 0.25 = 7.18 N·m, which is 14.36 ÷ 2.0.
4. **Sleeve force.** F_a = 2 × sin α × T_c / (n × μ × d_m) = 2 × 0.13053 × 14.362 / (1 × 0.10 × 0.0723) = 518.6 N, about 519 N. The cones see a normal force of 518.6 ÷ 0.13053 = 3,973 N. The double cone replaces n × d_m with the sum of its diameters, 0.0730 + 0.0669 m, and needs 268 N.
5. **Blocking, nominal.** With μ = 0.10 and μ_D = 0.10, the cone gives 0.10 × 72.3 / (2 × 0.13053) = 27.70 N·mm of torque per newton of sleeve force, and the chamfers 42 × (1 − 0.1 × tan 60°) / (0.1 + tan 60°) = 42 × 0.4513 = 18.95 N·mm per newton. Blocking safety is 27.70 / 18.95 = 1.46.
6. **Blocking, worst case.** Chamfer friction resists the ring turning back, so the worst case pairs μ_min = 0.08 with the lowest credible chamfer friction, μ_D = 0.05. The chamfer factor rises to 0.5126 and μ_lock = (84 / 72.3) × 0.13053 × 0.5126 = 0.0777: a margin of only 0.08 / 0.0777 = 1.03. With no chamfer friction at all, blocking would be lost (μ_lock = 0.0876). Raising β to 125° lowers the worst-case μ_lock to 0.0696, a margin of 1.15, and lifts the nominal safety to 1.65. The double cone reaches μ_lock = 0.040 even at 120°, a margin of 1.99.
7. **Release.** tan 7.5° = 0.132, which is 1.32 times the design μ. The static μ at the end of the slip must stay below 0.132.
8. **Lining loads.** The friction area is A = π × 72.3 × 8.0 = 1,817 mm²; grooves reduce the true contact area, so use whichever area definition your supplier's limits assume.
   - W = ½ × 0.032 × 112.2² = 201.4 J
   - q_A = 201.4 / 1,817 = 0.1108 J/mm²
   - P_mA = 0.1108 / 0.25 = 0.443 W/mm²
   - p_m = 3,973 / 1,817 = 2.19 N/mm²
   - v_max = 112.2 × 0.0733 / 2 = 4.11 m/s, at the largest cone diameter 72.3 + 8.0 × sin 7.5° = 73.3 mm
   - P_max,A = 2.19 × 4.11 × 0.10 = 0.90 W/mm²

   q_A is about 37% of the lower "typical to high" figure of 0.3 J/mm² in section 6, and p_m about 73% of 3 N/mm². Misuse cases will be far higher.
9. **Drag.** 1.0 N·m at the input shaft is 2.0 N·m at the synchroniser. For this upshift it helps: with the same 519 N the slip shortens to 0.219 s and the friction work falls to 177 J. The same drag opposing the slip would stretch it to 0.290 s.
10. **Downshift check.** A 3→2 downshift ending at 5,000 rpm in 2nd must speed the 2nd-gear wheel up from 1,750 to 2,500 rpm, so Δω = 78.5 rad/s; with 519 N it takes 0.203 s and 115 J. For the same 0.25 s target it needs 435 N once drag is counted, against 446 N for the upshift, so the upshift is only just the sizing case. Above about 1.08 N·m of input-side drag, as with cold oil, the downshift would need more force.
11. **Wear reserve.** At 7.5°, each 0.1 mm of cone wear depth moves the ring 0.77 mm axially, so the wear gap must absorb the lifetime wear at that rate.

[Chart in the live guide: computed from the worked-example inputs · β 90°–140°]

With worst-case chamfer friction, a single cone needs β ≥ 118.7° just to block at μ_min = 0.08, β ≥ 123.1° for a 10% margin and β ≥ 126.9° for 20%; that is why the example moves from 120° to 125°. The double cone, with its nested 73.0 and 66.9 mm cones, stays below 0.08 at every angle shown. A larger β has a cost: less turning force to swing the ring back once speeds match (section 4.3).

## 9. Shift quality and failure modes

Most synchroniser complaints trace back to one of the relations in section 4: blocking lost (clash), torque short of demand (hard shift), a messy tooth engagement (second bump), a bad tooth or cone geometry (jump-out, self-locking), or a lining that has worn or overheated. The table collects the causes, and the fixes where given, named by [Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger), [Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf), [Stockinger et al.](https://d-nb.info/1216791449/34) and [Wazir](http://rspublication.com/ijst/aug%2013/43.pdf).

| Symptom | What is happening | Common causes | Typical fixes |
| --- | --- | --- | --- |
| Clash or grinding ("upshift scratching", "cold clash") | The sleeve reaches the engagement teeth while a speed difference remains, because blocking was lost | Cone μ too low for the design or falling over life (lining or oil degradation); cold, thick oil; wear has closed the wear gap; overheating from misuse such as shifting against a closed clutch; chamfers worn; drag re-opening a speed difference after release; weak pre-synchronisation | Raise blocking safety (chamfer angle, cone angle, lining); better groove geometry for cold clash; more detent force; a larger wear gap; tighter clearances; a detent that centres the sleeve |
| Hard shift | The cone cannot deliver the torque the shift needs in the time the driver expects | Design torque not reached, through a malfunction or an undersized design; cold oil and drag | Larger d_m, more cones, higher μ or a smaller α, keeping μ < tan α |
| Second bump ("double bump") | After the ring releases, the sleeve must turn the gear to find tooth gaps; a speed difference opened up in free flight makes this worse | High drag torque, especially when cold; high friction torque exciting driveline oscillation; friction in the shift linkage; clutch not fully open | Lower-viscosity oil, low-friction bearings, a smaller chamfer angle as long as blocking safety holds, a lower-friction shift linkage |
| Jump-out | The sleeve walks off the engagement teeth under load | Back-taper angle too small; the sleeve wobbling because of run-out in connected parts | Larger back taper; control run-out |
| 1st or reverse will not engage at standstill | The sleeve is held back even though nothing is turning | Self-locking (μ > tan α); double engagement; detent not released; clutch not fully open | Larger cone angle or lower static friction; check interlock, detent and clutch release |
| Constant drag, premature cone wear | A ring stays loaded when it should be free | Badly centred struts keep pre-synchronising a ring; too little running clearance (Hoerbiger: in extreme cases the lining overheats and is destroyed) | Better strut guidance; fork neutral position within ±0.35 mm |
| Grooves worn into the cone | Uneven or abrasive wear; shoulders on the grooves can stop the cones touching after an axial shift | Hard particles, such as silicon dispersions in high-strength brass or dirty oil; poor ring geometry | Match the materials, keep the oil clean, correct the ring geometry |

Where a source names a cause without a fix (jump-out, a blocked 1st or reverse), the fix shown simply reverses the cause. Schaeffler reports annular tracks about 20 µm deep after 2,500 cycles from abrasive silicon dispersions in high-strength brass. In the FZG carbon-lining tests, every synchroniser failed the same way: μ at the start of engagement fell too low, and axial wear stayed under 0.4 mm, so wear was not the cause ([Stockinger et al.](https://d-nb.info/1216791449/34)).

**How to diagnose.** Record shift-force-against-travel curves in the vehicle or on a rig before changing anything, as Hoerbiger advises. Clash shows up as the sleeve reaching the engagement teeth while the speed difference is still non-zero; a second bump shows as a second force peak after the synchronisation peak. Test candidate fixes in a simulation model before building prototypes ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

## 10. Testing and validation

Synchronisers are proven on component rigs that repeat thousands of shifts under controlled oil, inertia and force, then in the transmission and the vehicle. The standard component rig in the FZG research is the ZF/FZG SSP-180 ([Stockinger et al.](https://d-nb.info/1216791449/34)).

**How the SSP-180 works** ([Stockinger et al.](https://d-nb.info/1216791449/34)):

1. Two synchronisers are mounted, one on each side of a single sliding sleeve. On side A the gear is held still; on side B the gear and a flywheel spin at constant speed.
2. The hub shaft carries a second flywheel whose size sets the friction work per shift. Engaging side A brakes that shaft to standstill; engaging side B spins it back up. Friction is measured on side A.
3. Oil is sprayed onto the synchroniser at a controlled temperature and flow (80 °C and 5 l/min in these tests). Each test starts with 50 running-in cycles at half the axial force and speed.
4. The test runs until a vibration monitor detects a clash.

**What gets measured.** The friction coefficient through each engagement, as an average and a minimum over set ranges of sliding speed, and how those drift over the cycles; cycles to failure; axial wear ([Stockinger et al.](https://d-nb.info/1216791449/34)). Schaeffler's rig criteria add shift force, speed, temperature, the inertia to be synchronised and the test cycle, and its tests track friction coefficient, locking behaviour and wear ([Schaeffler](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf)).

**Life tests are deliberately harsh.** The FZG load stages were set well above typical lifetime conditions to force overload and misuse failures. In those tests the peak friction-surface temperature drove the deterioration of carbon linings, and the authors note that Häggström et al. found focal temperature rise a good failure predictor for molybdenum synchronisers ([Stockinger et al.](https://d-nb.info/1216791449/34)).

**Other tools.** Hoerbiger's development set includes a tribometer, its own µ-comp synchroniser rig, the ZF SSP-180, torsional and linear pulsers, transmission and drivetrain rigs, and in-vehicle shift-quality measurement. Oil screening tests fix the friction level of each lining in each customer's oil ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)).

**Shift-quality numbers.** Beyond force-against-travel curves, Li et al. compare synchronisation period, total shift time, maximum shift force and the "time synchronisation integral", the integral of shift force over time during the synchronisation period ([Li et al.](https://doi.org/10.1177/1687814017691410)).

## 11. Synchronisers in modern drivetrains

Synchronisers remain the key shift elements in manual, automated manual (AMT) and dual-clutch (DCT) gearboxes ([Hoerbiger](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger)), while heavy trucks, motorcycles and electric drives often do without them.

- **AMT and DCT.** An actuator replaces the driver's hand, so the shift force and its timing become controlled quantities. A DCT drives the odd and even gears through separate clutches and can pre-select the next gear on the idle side while the other side carries the load ([Wikipedia: Dual-clutch transmission](https://en.wikipedia.org/wiki/Dual-clutch_transmission)); synchronisers perform those engagements ([Li et al.](https://doi.org/10.1177/1687814017691410)).
- **Heavy trucks.** Many heavy-duty gearboxes have no synchromesh; drivers match speeds themselves, sometimes by float shifting without the clutch ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)). ZF's S 6-55 of 1953 was, by ZF's own account, the first fully synchronised commercial-vehicle gearbox, and automated manual gearboxes have since spread through European heavy trucks ([Naunheimer et al.](https://doi.org/10.1007/978-3-642-16214-5)). Gearboxes with many ratios can face much larger inertias: Li et al.'s 14-speed manual gearbox reflects 0.666 kg·m² onto the synchronised gear, about 20 times the 0.032 kg·m² of the worked example. Hence the molybdenum and sintered linings used in commercial vehicles, pin-type designs and self-energising mechanisms (sections 5 and 6).
- **Motorcycles and racing cars.** Sequential gearboxes with plain dog clutches are common, to withstand the forces involved or to shift faster ([Wikipedia](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>)).
- **Electric and hybrid drives.** An electric machine can match the speeds itself, moving the synchroniser's job into software ([Wazir](http://rspublication.com/ijst/aug%2013/43.pdf)). Tian et al. controlled motor torque to reach zero speed difference and zero angle difference between sleeve and gear; in vehicle tests the power interruption fell below 300 ms. They describe synchroniser-free designs as efficient, compact and cheap, but note that speed matching can be slow and cause shift shock ([Tian et al., 2020](https://jst.tsinghuajournals.com/EN/10.16511/j.cnki.qhdxxb.2019.22.032)).

## 12. Glossary

| Term | Meaning |
| --- | --- |
| Back taper | A slight taper on the sleeve and engagement teeth that holds them together under load and prevents jump-out |
| Blocker ring (baulk ring) | The synchroniser ring with an internal friction cone and external chamfered teeth; it blocks the sleeve until speeds match |
| Blocking safety | Cone torque divided by index torque, T_c / T_z; it must stay above 1 at the worst-case friction coefficient |
| Chamfer (roof) angle β | The included angle between the two flanks of a blocker tooth tip |
| Clash | Dog teeth striking while a speed difference remains; the sign that blocking was lost |
| Cone angle α | The angle between the friction cone surface and the axis |
| Cone torque T_c | The friction torque the cones generate, n·μ·F_a·d_m / (2 sin α) |
| Constant-mesh gearbox | A gearbox whose gear pairs are always in mesh; gears are selected by locking free gears to their shafts |
| Detent (strut) | A spring-loaded element that centres the sleeve in neutral and starts pre-synchronisation |
| Dog clutch | A toothed coupling that locks by positive engagement rather than friction |
| Double-declutching | Matching speeds by hand, with two clutch operations and a throttle blip, on gearboxes without synchronisers |
| Drag torque | Oil-churning and bearing losses acting on the input side; the net drag usually helps upshifts and hinders downshifts |
| Engagement ring (clutch body) | The ring on the gear that carries the mating friction cone and the engagement (dog) teeth |
| Free flight | Sleeve travel with little resistance, before pre-synchronisation and after unblocking (Revision B: "free travel") |
| Index torque T_z | The torque the sleeve chamfers exert to turn the blocker ring aside; also called blocking release torque |
| Indexing | The small rotation of the blocker ring that puts its chamfers in the sleeve's path, and later turns them out of it |
| μ_lock | The cone friction coefficient below which blocking fails |
| Multi-cone synchroniser | A double, triple or quadruple cone unit whose extra rings add friction surfaces |
| Pre-synchronisation | The start of the shift, when detent force alone loads the cone and indexes the ring |
| Reflected inertia | All input-side inertia referred to the speed of the gear being synchronised |
| Second bump (double bump) | The second shift-force peak, when the sleeve meets the engagement teeth |
| Self-locking | The ring sticking on the cone after synchronisation, when static μ ≥ tan α |
| Sleeve | The sliding member, splined to the hub, that finally locks the gear to the shaft |
| Specific friction work and power | Friction energy (q_A, J/mm²) and mean friction power (P_mA, W/mm²) per unit friction area |
| Wear gap | The axial clearance between the blocker ring and the engagement ring, used up as the cones wear |

## 13. Sources and further reading

**Sources opened for this document**

- Back, O. (HOERBIGER Antriebstechnik), [*Basics of Synchronizers*](https://www.yumpu.com/en/document/view/9100329/2013-basics-of-synchronizers-hoerbiger), January 2013.
- Schaeffler KG (INA), [*Intermediate Rings for Multi-Cone Synchronizer Systems*](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/api/downloads_13/api06_de_en.pdf), Automotive Product Information API 06, 2007.
- Stockinger, U., Schneider, T., Pflaum, H., Stahl, K. (FZG, TU München), ["Single vs. multi-cone synchronizers with carbon friction lining — a comparison of load limits and deterioration behavior"](https://d-nb.info/1216791449/34), *Forschung im Ingenieurwesen*, 2020, open access.
- Li, J., Feng, X., Jiang, M., Zhang, Y., Wan, L., ["Modelling and simulation of synchronization and engagement for self-energizing synchronizer with multibody dynamics"](https://doi.org/10.1177/1687814017691410), *Advances in Mechanical Engineering*, 2017, open access.
- Wazir, U., ["Manual gearbox synchronizers – an overview"](http://rspublication.com/ijst/aug%2013/43.pdf), *International Journal of Emerging Trends in Engineering and Development*, Vol. 5, Issue 3, September 2013.
- ZF Friedrichshafen AG, ["The ZF History" heritage timeline](https://www.zf.com/mobile/en/company/strategy/heritage_zf/heritage.html), for the 1930, 1934, 1952 and 1953 milestones.
- Naunheimer, H., Bertsche, B., Ryborz, J., Novak, W., [*Automotive Transmissions: Fundamentals, Selection, Design and Application*](https://doi.org/10.1007/978-3-642-16214-5), 2nd ed., Springer, 2011. Section 9.2 covers synchroniser layout and design.
- Severson, A., ["1929 Synchro-Mesh Transmission: How An Engineer From Oregon Took The Clash Out of Shifting Gears"](https://www.curbsideclassic.com/blog/tech/1929-cadillac-lasalle-synchro-mesh-transmission-shifting-is-made-simple-and-clashing-of-gears-is-ended/), *Curbside Classic*, 2025.
- Sinterstahl GmbH, [patent EP0716247A1](https://patents.google.com/patent/EP0716247A1/en), "Synchronizing ring with sinter-bronze friction surface", published 1996.
- Tian, F. et al., ["Active synchronizing control of transmission shifting without a synchronizer for electric vehicles"](https://jst.tsinghuajournals.com/EN/10.16511/j.cnki.qhdxxb.2019.22.032), *Journal of Tsinghua University (Science and Technology)*, 60(2), 2020.
- Wikipedia, ["Manual transmission"](<https://en.wikipedia.org/wiki/Synchronizer_(automotive)>) (synchromesh section) and ["Dual-clutch transmission"](https://en.wikipedia.org/wiki/Dual-clutch_transmission).

**Further reading** (cited by the sources above, not opened here)

- Socin, R. J., Walters, L. K., ["Manual Transmission Synchronizers"](https://doi.org/10.4271/680008), SAE Technical Paper 680008, 1968: the classic paper on synchroniser theory.
- Lovas, L., Play, D., Márialigeti, J., et al., "Mechanical behaviour simulation for synchromesh mechanism improvements", *Proc. IMechE Part D*, 220 (2006), 919–945: the eight-phase model, stick-slip and the second bump.
- Abdel-Halim, N. A., Barton, D. C., Crolla, D. A., et al., "Performance of multicone synchronizers for manual transmissions", *Proc. IMechE Part D*, 214 (2000), 55–65.
- Paffoni, B., Progri, R., Gras, R., "The mixed phase of gearbox synchromesh operation", *Proc. IMechE Part J*, 214 (2000), 157–165: how the oil film clears from the cone.
- Häggström, D., *Towards model-based development of heavy truck synchronizers*, doctoral thesis, KTH Royal Institute of Technology, 2018: source of the carbon-lining temperature figures in section 6.
- Häggström, D., Sellgren, U., Björklund, S., "Evaluation of synchronizer loading parameters and their ability to predict failure", *Proc. IMechE Part J*, 232(9) (2018), 1093–1104.
