# Interactive Torque Couplings for AWD: How They Work and How to Design Them

Oct 28, 2026 · Project guide (standalone; to be merged into Revision B Part VIII — this copy is frozen)

## 1. Why AWD needs a coupling

An on-demand AWD car drives one axle all the time and feeds the other through a wet clutch, the torque coupling, which a control unit closes only as far as the moment needs. The clutch is there because the two axles almost never turn at exactly the same speed, so they cannot simply be locked together.

**The speed-mismatch problem.** In a turn the front axle follows a larger circle than the rear. With no tyre slip, the front axle's path radius is R_f = √(R_r² + L²), where R_r is the rear axle's radius and L the wheelbase. A concrete case, reused in section 5: wheelbase 2.70 m, rear axle on a 6 m radius.

- Front axle radius √(6.0² + 2.70²) = 6.58 m, so the front axle turns 9.7% faster than the rear.
- On a 20 m radius the difference falls to 0.9%; in a straight line it is zero.
- A temporary spare 3% smaller in rolling radius spins its own wheel about 3% faster. The axle's differential case runs at the mean of its two wheels, so that axle runs about 1.5% fast, all the time.

A rigid connection, as in part-time 4WD, forces both axles to one speed. On a firm surface the front tyres then scrub and brake while the rears push, the driveline winds up, and the car resists turning ("tight-corner braking"). There are three ways out:

| Solution | How it handles the mismatch | Early examples |
| --- | --- | --- |
| Centre differential | Lets the axles turn at different speeds and splits torque in a fixed ratio; a limited-slip device stops one axle spinning | Jensen FF, Lancia Delta HF 4WD |
| Passive coupling | A viscous unit or a pump-applied clutch that transmits torque only once a speed difference appears | VW Golf Syncro, Honda Real Time 4WD |
| Electronically controlled coupling | A wet multi-plate clutch whose clamp force a control unit sets, whatever the speed difference | Nissan ATTESA E-TS, Haldex, JTEKT ITCC, BorgWarner ITM |

**What "interactive" adds.** A passive coupling only reacts: torque reaches the second axle after the first has started to slip. An electronically controlled coupling takes its command from the vehicle network (wheel speeds, throttle, steering, ESC), so it can preload the rear axle before any slip and back off when the brakes or ESC need it. BorgWarner says its Generation V coupling works independently of the front-to-rear speed difference and can apply full locking torque at any speed ([BorgWarner, 2014](https://borgwarner.com/newsroom/press-releases/2014/12/16/borgwarner-supplies-all-wheel-drive-technology-for-the-new-lamborghini-huracan)). Section 4 lists the names suppliers give these units, including BorgWarner's "Interactive Torque Management".

**A short history**, newest first. Several dates rest on secondary sources; those rows say so.

| Year | Milestone |
| --- | --- |
| 2019 | Toyota RAV4 Dynamic Torque Vectoring AWD launches in Japan on 10 April: twin rear clutches for left/right vectoring, plus ratchet-type dog clutches that disconnect the driveline; Toyota claims both as firsts ([Toyota](https://global.toyota/en/newsroom/toyota/27541875.html)) |
| 2016 | Ford Focus RS with GKN's Twinster twin-clutch rear drive: up to 70% of torque rearward, and up to 100% of that to one rear wheel ([carsales](https://www.carsales.com.au/editorial/details/ford-focus-rs-full-tech-details-100948)); the Range Rover Evoque used Twinster first ([GKN](https://gknautomotive.com/de/Utilities/Focus-RS-torque-vectoring)) |
| 2014 | AAM EcoTrac on the Jeep Cherokee, billed as the first disconnecting AWD: the power take-off unit and rear drive module both disconnect, so the propshaft stops ([Automotive World](https://www.automotiveworld.com/news-releases/aam-introduces-industry-first-ecotractm-disconnecting-wheel-drive/)) |
| 2012–13 | Haldex Generation V: an electric pump with a centrifugal pump-bypass replaces the accumulator and valves; over a million had been built in Landskrona by September 2015 ([BorgWarner](https://borgwarner.com/newsroom/press-releases/2015/09/13/borgwarner-has-produced-over-one-million-genv-all-wheel-drive-couplings-in-sweden)) |
| 2011 | BorgWarner completes its purchase of Haldex Traction in January ([SEC filing](https://www.sec.gov/Archives/edgar/data/0000908255/000090825511000030/pressrelease.htm)) |
| 2004 | Honda announces SH-AWD for the Acura RL and Legend: two electromagnetic multi-plate clutches vary the split from 70:30 to 30:70 front to rear, and 0–100% between the rear wheels ([Honda](https://global.honda/en/newsroom/news/2004/4040401a-eng.html)) |
| 2004 | JTEKT's second-generation ITCC, with a DLC coating and synthetic lubricant ([JTEKT Engineering Journal](https://www.jtekt.co.jp/engineering-journal/assets/1011/1011_05.pdf)) |
| 2002 | A BorgWarner on-demand system debuts on the Hyundai Santa Fe; a 2004 report on ITM implies it was the first ITM ([just-auto](https://www.just-auto.com/?p=18044)) |
| 1998 | Toyoda Machine Works (now JTEKT) starts ITCC production ([Toyoda timeline](https://www.omc.co.jp/outreach2019/aecs2020/pdf/3-2.pdf)); Haldex Generation I, its pump driven by the front-to-rear speed difference, is reported on the VW Golf 4Motion and Audi TT (secondary: [FCP Euro](https://www.fcpeuro.com/blog/definitive-guide-to-haldex-all-wheel-drive)) |
| 1995 | Honda CR-V goes on sale in Japan on 12 October with Real Time 4WD "dual pump" ([Honda](https://global.honda/jp/news/1995/4951009.html)) |
| 1989 | Nissan R32 Skyline GT-R with ATTESA E-TS: an electronically controlled, hydraulically applied multi-plate transfer clutch using wheel-speed and lateral-g sensors ([Nissan](https://www.nissan-global.com/EN/HERITAGE/skyline_gt-r_1989.html); [SAE 900556](https://saemobilus.sae.org/content/900556/)) |
| 1985–88 | Porsche 959: an electronically controlled wet multi-plate clutch (PSK) instead of a centre differential, up to 80% of torque to the rear; sources disagree on the year, 1985 debut versus 1987–88 production ([Motor1](https://www.motor1.com/news/63301/kimble-kutaway-porsche-959/); [evo](https://www.evo.co.uk/porsche/959/11376/porsche-959-1987-1988-review-the-ferrari-f40s-high-tech-nemesis)) |
| 1987 | Honda Civic Real Time 4WD: a viscous coupling between the front and rear propshafts, no centre differential ([Honda](https://www.honda.co.jp/factbook/auto/CIVIC/19870909/cv87-022.html)) |
| 1986 | VW Golf Syncro: a viscous coupling between propshaft and rear differential, about 5% of torque to the rear in normal driving ([Motor Sport](https://www.motorsportmagazine.com/archive/page/april-1986/36)) |
| 1974 | Ferguson and GKN file the viscous "control coupling" patent GB1475141A, priority date 9 May 1974 ([Google Patents](https://patents.google.com/patent/GB1475141A/en)) |
| 1966 | Jensen FF with the Ferguson system: a planetary centre differential splitting 37:63, with two ball-ramp one-way clutches that let the front overrun the rear by up to 16.5% and the rear the front by up to 5.5% ([Jensen Museum](https://www.jensenmuseum.org/ferguson-four-wheel-drive-system/)) |

The Jensen FF is often credited with a viscous coupling; it had one-way multi-plate clutches instead, and the viscous patent came eight years later.

## 2. Where the coupling sits

Most AWD crossovers and compact SUVs are front-wheel drive at heart. A power take-off unit (PTU) on the gearbox turns the drive through 90° into a propshaft, and a coupling ahead of the rear drive unit decides how much of it the rear wheels get.

[Drawing in the live guide: FWD-based on-demand AWD · three clutch positions]

The numbered rings are the three places makers put a clutch on this layout. Position 2 is the common one, and it keeps the clutch small: there it carries the rear-axle torque divided by the rear drive unit's ratio (section 5). The table covers the other layouts you will meet.

| Layout | Always-driven axle | Where the clutch sits | Examples |
| --- | --- | --- | --- |
| FWD-based on-demand ("hang-on") | Front | One coupling ahead of the rear drive unit | VW 4MOTION on transverse models ([VW](https://volkswagen.com.au/en/technology/4motion.html)); Kia Sportage and Sorento with Magna's Dynamax ([Magna](https://www.magna.com/company/newsroom/releases/release/2015/05/19/news-release---magna-expands-all-wheel-drive-leadership-by-supplying-dynamax-on-new-kia-sorento)); Suzuki Grand Vitara ALLGRIP Select ([Autocar India](https://www.autocarindia.com/car-news/maruti%20suzuki%20grand%20vitara%20allgrip%20awd%20tech%20explained-425096)) |
| FWD-based, clutch in the rear axle | Front | Inside the rear axle, next to the differential | Mercedes compact 4MATIC: electro-hydraulic multi-disc clutch from 2012 ([Mercedes-Benz](https://www.automotiveworld.com/news-releases/mercedes-benz-newly-developed-4matic-all-wheel-drive-for-the-cla-all-wheel-drive-for-all/)), electro-mechanically actuated in the current GLA 35 ([Mercedes-AMG](https://www.automotiveworld.com/news/compact-all-rounder-as-an-entry-to-the-mercedes-amg-world-the-new-mercedes-amg-gla-35-4matic-2/)) |
| FWD-based with disconnect | Front | A clutch at one end of the propshaft and a dog clutch at the other, so the propshaft stops in 2WD | AAM EcoTrac on the 2014 Jeep Cherokee ([Automotive World](https://www.automotiveworld.com/news-releases/aam-introduces-industry-first-ecotractm-disconnecting-wheel-drive/)); Jeep Compass Active Drive ([Stellantis](https://www.media.stellantis.com/me-en/jeep-archive/press/new-jeep-compass-engineered-to-deliver-premium-on-road-performance-with-legendary-jeep-off-road-capability)); Audi quattro ultra ([Audi](https://www.audi-technology-portal.de//en/drivetrain/quattro_en/audi-quattro-with-ultra-technology-en)) |
| FWD-based twin-clutch (torque vectoring) | Front | Two clutches replace the rear differential, one per rear wheel | Ford Focus RS with GKN Twinster ([GKN](https://gknautomotive.com/de/Utilities/Focus-RS-torque-vectoring)); Honda SH-AWD ([Honda](https://global.honda/en/newsroom/news/2004/4040401a-eng.html)); Toyota RAV4 Dynamic Torque Vectoring AWD ([Toyota](https://global.toyota/en/newsroom/toyota/27541875.html)) |
| RWD-based on-demand | Rear | A multi-plate clutch in the transfer case feeds the front axle | BMW xDrive on longitudinal cars, clutch opens or closes in about 100 ms ([BMW](https://www.press.bmwgroup.com/south-africa/article/detail/T0063400EN/xdrive%3A-bmw-s-new-all-wheel-drive-system)); Hyundai Genesis HTRAC with Magna's active transfer case ([AMS](https://automotivemanufacturingsolutions.com/magna-supplies-hyundai-genesis/33517.article)); Mazda CX-60 with JTEKT's first ITCC for rear-drive layouts ([JTEKT](https://www.jtekt.co.jp/e/news/2022/000479.html)) |
| Part-time 4WD | Rear | No coupling: the transfer case locks front to rear, for loose surfaces only | Mahindra Scorpio-N 4XPLOR, shift-on-the-fly 4H and 4L ([Mahindra](https://www.mahindra.com/news-room/press-release/en/mahindra-announces-the-introductory-prices-for-the-automatic-and-4wd-variants-of-the-scorpio-n-bookings-to-commence-from-30th-july)) |
| Electric AWD | Either | No mechanical link: a second motor drives the other axle | Toyota E-Four, from 2001 ([Toyota](https://global.toyota/detail/203866)); Tata Harrier.ev QWD ([Autocar Pro](https://www.autocarpro.in/analysis/review-tata-motors-powers-up-harrier-appeal-with-new-electric-variant-127885)) |

On a rear-drive-based car the roles swap: the rear axle always drives and the transfer-case clutch meters torque to the front. The physics in sections 4 and 5 is the same either way.

## 3. Anatomy of an electronically controlled coupling

Every electronically controlled coupling is a wet multi-plate clutch between the propshaft and the rear drive pinion, plus an actuator that turns a small electrical command into a large axial clamp force. The table uses JTEKT's ITCC as the reference design, because JTEKT publishes its internals; section 4 shows what the other families use for parts 4–7.

In the ITCC the chain runs: control unit sets coil current → the magnet pulls in an armature → the armature closes a small pilot clutch → the pilot clutch's torque turns a ball cam → the cam pushes the main clutch pack together. Output torque is roughly proportional to coil current, and the front-to-rear split varies continuously from 100:0 to 50:50 ([Koyo ITCC catalogue](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf); [JTEKT Engineering Journal 1013E](https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf)).

| No. | Part | What it does | Detail from JTEKT's development |
| --- | --- | --- | --- |
| 1 | Input housing (case) | Bolted to the propshaft; carries the outer clutch plates on internal splines |  |
| 2 | Output shaft (inner hub) | Splined to the rear drive unit's pinion; carries the inner plates |  |
| 3 | Main clutch pack | Alternating inner and outer plates running in oil; clamping them passes torque from housing to shaft | Gen 3 crowns the inner plates by a few tens of µm and micro-grooves the outer plates to cut drag ([1013E](https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf)) |
| 4 | Electromagnet (coil) | Its current is the command; the flux pulls the armature in |  |
| 5 | Armature | Pressed by the magnet onto the pilot clutch |  |
| 6 | Pilot (control) clutch | A small clutch whose friction torque drives the cam | Gen 2 (2004) gave it a DLC coating, which improved durability enough to allow fewer plates ([1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf)) |
| 7 | Ball cam (main cam, control cam, balls) | Converts the pilot clutch's torque into axial thrust on the main pack | A larger cam-groove angle was one of the changes in the high-response ITCC ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)) |
| 8 | Return spring | Opens the pack when the command drops | The low-drag ITCC adds a spring that cancels leftover cam thrust ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)) |
| 9 | Thrust bearings | Carry the clamp force so it stays inside the unit |  |
| 10 | Fluid and lubrication features | Cools the plates and sets their friction | Gen 2 moved to a dedicated synthetic-base fluid; the low-drag ITCC adds a catch tank and a spiral-grooved input shaft to stop churning ([1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf); [1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)) |
| 11 | Control unit and sensors | Sets coil current from vehicle data | The 2022 ITCC for rear-drive layouts adds a temperature sensor for torque accuracy ([JTEKT](https://www.jtekt.co.jp/e/news/2022/000479.html)); BorgWarner's GenV and GenVI couplings carry their control unit on the coupling ([BorgWarner](https://www.borgwarner.com/docs/default-source/default-document-library/next-generation-awd-actuators.pdf)) |

Three details matter later in the design sections:

- **Torque follows clamp force, not slip.** While the pack slips, it passes a torque set by the actuator, whatever the speed difference. A viscous coupling is the opposite: its torque is set by the slip itself (section 4).
- **An open clutch still drags.** Oil sheared between the plates passes a small torque even at zero command. The cam multiplies the pilot clutch's drag too: JTEKT found the pilot clutch alone makes about 5% of the coupling's drag but over 80% once amplified (its paper gives both 83% and 88%) ([1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf)).
- **Temperature moves everything.** Cold oil raises drag and shifts the current-to-torque relation. JTEKT's Gen 3 cut drag below 0 °C by about 50% against Gen 2 and made control torque about 85% less sensitive to temperature at −40 °C ([1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf)).

## 4. Actuation families

Couplings differ almost entirely in the actuator: how a command becomes clamp force. Three families take a command from the control unit and can act before any wheel slips; two older ones only react once the axles already turn at different speeds.

[Drawing in the live guide: actuator families · command to clamp force]

| Family | How torque is set | Response, where published | Examples |
| --- | --- | --- | --- |
| Electro-hydraulic | An electric pump makes pressure on a piston. Haldex Gen IV used an accumulator charged to about 30 bar and a metering valve; Gen V dropped both for a six-piston pump with centrifugal flyweight valves; GenVI drives it with a brushless motor and is about 15% lighter ([BorgWarner paper](https://www.borgwarner.com/docs/default-source/default-document-library/next-generation-awd-actuators.pdf); [VW Gen IV](https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf); [BorgWarner GenVI](https://www.borgwarner.com/newsroom/press-releases/2019/08/22/brushless-dc-motor-brings-amazing-performance-to-borgwarner-s-new-awd-coupling)) | VW says Gen V engages the rear in fractions of a second ([VW](https://volkswagen-newsroom.com/en/the-new-golf-r-2432/4motion-all-wheel-drive-in-the-golf-r-2451)); no millisecond figure published | Haldex/BorgWarner Gen IV–VI; Magna Dynamax (Kia); Mercedes compact 4MATIC; Honda i-VTM4, whose 2023 version handles 3,000 N·m ([Honda](https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive)) |
| Electromagnetic pilot | Coil current closes a pilot clutch; a ball cam multiplies its torque into thrust on the main pack; torque roughly proportional to current ([Koyo](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf)) | JTEKT's high-response design cut actuation time by 54%; an integrated differential unit went from 80 ms to 45 ms ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)) | JTEKT ITCC since 1998; BorgWarner ITM 3e, described as electromagnetic ([SAE 2007-01-0661](https://saemobilus.sae.org/content/2007-01-0661)) |
| Direct electromagnetic | The magnet clamps the plates itself, no cam | Not published | Honda SH-AWD (2004), two clutches with planetary step-up gears ([Honda](https://global.honda/en/newsroom/news/2004/4040401a-eng.html)) |
| Electromechanical | A motor and gear train turn a ball ramp or a spindle | Magna Actimax: up to 100% of torque moved in about 0.10 s, with spin losses over 30% below pump types ([SAE Mobility Engineering](https://www.mobilityengineeringtech.com/component/content/article/52154-getting-a-grip-on-awd-efficiency)) | GKN ETM ([SAE 2004-01-0866](https://saemobilus.sae.org/content/2004-01-0866)); Magna Actimax and Flex4, the basis of Audi quattro ultra, closed by a motor-driven spindle ([Audi](https://www.audi-technology-portal.de//en/drivetrain/quattro_en/audi-quattro-with-ultra-technology-en)) |
| Speed-difference pump (passive) | Slip between the axles drives a pump; a valve sets pressure. Torque exists only while there is slip ([Lund thesis](https://lup.lub.lu.se/student-papers/record/8848420)) | Haldex Gen I–II engaged within about 90° of wheel slip ([Volvo guide](https://automotivetechinfo.com/wp-content/uploads/2018/04/Volvo-DEM-and-Haldex.pdf)) | Haldex Gen I (1998) and II; Honda Real Time 4WD dual pump ([Machine Design](https://www.machinedesign.com/archive/article/21813914/tried-and-true)) |
| Viscous coupling (passive) | Interleaved perforated and slotted plates in silicone fluid of 45,000–60,000 cSt; little torque at small slip, high torque when an axle spins ([US3760922](https://patents.google.com/patent/US3760922)) | Depends on slip and fluid temperature | VW Golf Syncro, Honda Civic Real Time 4WD (section 1) |

A viscous coupling also has a "hump" mode: long slip heats and expands the fluid until the plates touch and the unit partly locks (secondary: [Wikipedia](https://en.wikipedia.org/wiki/Limited-slip_differential)).

**What suppliers call them.** No supplier sells a part called an "interactive torque coupling". The phrase comes from BorgWarner's trademark "InterActive Torque Management" (ITM), used around 2001–09 for a control approach rather than one piece of hardware.

| Name | Who uses it | What it covers |
| --- | --- | --- |
| InterActive Torque Management (ITM), ITM 3e | BorgWarner | Couplings that work with ABS and ESP and pre-load the rear before slip ([2007 release](https://www2020.theautochannel.com/news/2007/02/12/036922.html)); an early concept took wheel speed, yaw rate, steering, throttle, brake and gear inputs ([Transmission Digest](https://www.transmissiondigest.com/?p=26157)). Reported on the Hyundai Santa Fe from 2002; ITM 3e on the 2007 Chrysler Pacifica; also used for the 2008 Kia Mohave transfer case ([FenderBender](https://www.fenderbender.com/news/article/55053320/borgwarner-to-supply-next-generation-torque-management-technology-for-new-kia-mohave)). The Mahindra XUV500 brochure uses the term ([brochure](https://australiancar.reviews/_pdfs/Mahindra_XUV500_W8_Brochure_201604.pdf)) |
| ITCC (Intelligent Torque Controlled Coupling) | JTEKT | Electromagnetic pilot couplings, single and twin |
| Limited Slip Coupling, XWD, Electro-Hydraulic Coupling | Haldex, then BorgWarner | Hydraulic couplings Gen I–VI; BorgWarner also sells electromagnetic and disconnect couplings ([BorgWarner](https://cdn.borgwarner.com/technologies/awd-cross-axle-systems)) |
| ETM, Twinster, "hang-on" AWD | GKN (now Dauch) | Motor-and-ramp couplings; twin-clutch rear drive units ([GKN](https://www.gknautomotive.com/en/products-and-systems/awd-systems/)) |
| Dynamax, Actimax, Flex4, ProActive RDM | Magna | Electro-hydraulic and motor-driven couplings, disconnect systems |
| Real Time AWD, SH-AWD, i-VTM4 | Honda | Pump, electromagnetic and hydraulic twin-clutch systems |
| 4MOTION, 4MATIC, xDrive, quattro ultra, HTRAC, ALL MODE 4x4-i, ALLGRIP Select, Active Drive | Car makers | Brand names; the hardware underneath varies by model |

Searching the literature, "on-demand", "hang-on", "active coupling" and "electronically controlled coupling" find the most.

## 5. The physics

Eight relations govern a coupling: clutch torque, actuator gain, the torque the rear axle can use, the direction torque flows, the speed differences to absorb, slip heat, drag when open, and the friction slope that decides judder. One contrast with a synchroniser helps: there a cone angle multiplies the sleeve force; here flat plates give no wedge, so the number of plate faces and the actuator do that job.

| Symbol | Meaning | Unit |
| --- | --- | --- |
| T_c | Torque the coupling transmits | N·m |
| F_a | Axial clamp force on the plate pack | N |
| μ | Plate friction coefficient | – |
| z | Number of friction interfaces | – |
| r_o, r_i, r_m | Outer, inner and mean friction radius | m |
| T_p, T_cam | Pilot-clutch torque; torque turning the cam | N·m |
| r_b, α | Pitch radius of the ball track; ramp angle | m, ° |
| μ_b | Friction in the ball ramp | – |
| p, A_p | Hydraulic pressure; piston area | Pa, m² |
| i_R, η_R | Rear drive unit ratio and efficiency | – |
| m, L, l_f, h | Vehicle mass; wheelbase; centre of gravity to front axle; centre-of-gravity height | kg, m |
| N_r, μ_r, r_w | Rear axle load; tyre-road friction; wheel rolling radius | N, –, m |
| Δω | Slip speed across the coupling | rad/s |
| R_r, C | Rear axle turning radius; tyre rolling circumference | m |
| η_oil, s | Oil dynamic viscosity; plate clearance | Pa·s, m |
| t_r, ΔF_x | Rear track; difference between left and right rear tractive forces | m, N |

(Notation note for Revision B: the compendium's Appendix A uses θ for the ramp angle and keeps α for the synchroniser cone half-angle; this guide's α is the ramp angle.)

### 5.1 Clutch torque

T_c = z μ F_a r_m, with r_m = (r_o + r_i)/2 (uniform wear) or r_m = (2/3)(r_o³ − r_i³)/(r_o² − r_i²) (uniform pressure).

Uniform wear gives the lower torque for a given force, so it is the safe assumption for a run-in pack ([CodeCogs](https://www.codecogs.com/page/1238/v/3551)). z counts friction interfaces, not plates: NPTEL's worked example needs 8 faces and so 9 discs, because the end discs work on one side only ([NPTEL](https://archive.nptel.ac.in/content/storage2/courses/112106137/pdf/3_6.pdf)).

- Wet clutches run at μ of about 0.07–0.15, against 0.25–0.35 dry; wet-laid "paper" is the most common lining ([STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx)). Carbon linings averaged 0.098–0.120 on the FZG rig ([Springer, 2020](https://link.springer.com/article/10.1007/s10010-020-00436-9)).
- In BorgWarner test data quoted in a Lund thesis, static μ sits below dynamic μ because of oil additives, which keeps the pack from grabbing as slip ends ([Lund thesis](https://lup.lub.lu.se/student-papers/record/9182462/file/9182465.pdf)).
- With no wedge, the clamp force is large: the coupling in the worked example (section 9) needs about 14 kN for 1,600 N·m.

### 5.2 Actuator gain

A ball ramp turns cam torque into axial force. With ball friction μ_b, and in the friction-free limit ([Lund thesis](https://lup.lub.lu.se/student-papers/record/9182462/file/9182465.pdf)):

F_a = (T_cam/r_b) · (1 − μ_b tan α)/(tan α + μ_b) ≈ T_cam/(r_b tan α)

For a motor-driven ramp T_cam is motor torque times gear ratio times gear efficiency. For a pilot-clutch ramp T_cam is the pilot torque, so combining with 5.1 gives the pilot-to-main gain; for a hydraulic piston the force is simply p × A_p:

G = T_c/T_p = z μ r_m/(r_b tan α); T_c = z μ p A_p r_m

Three consequences follow:

- **A small ramp angle buys gain and costs travel and stability.** If a friction face feeds force back into the ramp, the force becomes T_p / (r_b tan α − r_n μ_n), which runs away as the two terms meet; one patent fixes this with a low-friction washer (μ about 0.03–0.05) ([EP1510715](https://patents.google.com/patent/EP1510715)). Another uses a two-stage groove: steep first to close a wide, low-drag plate gap quickly, then shallow to build force ([US8771128](https://patents.google.com/patent/US8771128)).
- **The gain multiplies errors too.** The pilot's drag and friction scatter reach the main pack amplified (section 3), so torque accuracy depends on calibration. BorgWarner lists production variation, component variation and change over life as the error sources, and break-in, calibration and thermal compensation as the remedies ([SAE 2008-01-0303](https://saemobilus.sae.org/papers/approaches-achieving-awd-torque-accuracy-2008-01-0303)).
- **G is rarely published.** JTEKT gives no figure, and an ITCC model in the literature measures the cam's amplification ratio on a rig instead of calculating it ([MDPI Processes, 2019](https://www.mdpi.com/2227-9717/7/9/557/htm)).

### 5.3 How much torque the rear axle can use

Acceleration moves load onto the rear axle, which is why a front-drive car gains so much from a coupling. The coupling sits ahead of the rear drive unit, so it carries the axle torque divided by that ratio ([Linköping lecture](https://fs.isy.liu.se/courses/TSFS02/Lectures/Lecture2.pdf) for the load transfer):

N_r = m g l_f/L + m a h/L; T_r,max = μ_r N_r r_w; T_c,req = T_r,max/(i_R η_R)

The rear share is not a fixed ratio. JTEKT quotes 100:0 to 50:50 for the ITCC ([Koyo](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf)), but with the front wheels on ice the rear share is set by rear traction and the coupling's capacity. For Haldex, sources disagree: up to 50% rear in one ([FCP Euro](https://www.fcpeuro.com/blog/definitive-guide-to-haldex-all-wheel-drive)), 2–85% for Gen IV in another ([Lund thesis](https://www2.iea.lth.se/publications/MS-Theses/Full%20document/5283_full_document.pdf)).

### 5.4 Which way torque flows

A slipping clutch always passes torque from its faster side to its slower side; when both sides turn together it is locked and passes whatever is asked, up to T_c. Everything about coupling behaviour follows from this rule.

- **Accelerating:** the front tyres carry more torque, slip more and turn slightly faster, so the propshaft side of the coupling leads and torque flows rearward.
- **Braking:** the front usually turns slower, so a closed coupling would carry brake torque between the axles and upset ABS. Couplings therefore open: VW's Gen IV sets 0% working pressure under braking ([VW Gen IV](https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf)), and Haldex lowers pressure during ABS and with the handbrake on ([AWDwiki](https://www.awdwiki.com/en/haldex/)).
- **Torque vectoring needs the rear to run fast.** A twin-clutch unit can only drive the outside rear wheel, which turns faster in a corner, if its clutch input turns faster still. So makers gear the rear up: 2% on the Ford Focus RS ([SAE Mobility Engineering](https://www.mobilityengineeringtech.com/component/content/article/42635-sae-ma-01879)), 2.7% on Honda's i-VTM4 ([Honda](https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive)), up to 5% on the 2004 SH-AWD ([Honda](https://hondanews.com/en-US/releases/release-212c8b8dc0cb3eb9feacda004c34c393-2005-acura-rl-introduction)).

### 5.5 Speed differences the coupling must absorb

ω_f/ω_r = √(1 + (L/R_r)²); Δω/ω ≈ ΔC/C

The first relation follows from the turning geometry in [US7258185](https://patents.google.com/patent/US7258185): with L = 2.70 m the front runs 13.6% fast at a 5 m rear radius, 3.6% at 10 m and 0.4% at 30 m. A closed coupling in a tight turn drags the car, so controllers cut torque at small turning radius, large steering angle or low speed; one Magna patent cuts it when turning below 20 mph ([US7125364](https://patents.google.com/patent/US7125364)).

The second covers tyres. Subaru limits the difference in circumference to 6 mm, about 0.26% on a 2.28 m tyre, and warns that an undersized tyre can damage the transfer clutch ([Subaru TechTIPS](https://static.nhtsa.gov/odi/tsbs/2021/MC-10205932-0001.pdf)). One patent puts normal axle-to-axle slip at 1–5% ([US8246520](https://patents.google.com/patent/US8246520)).

### 5.6 Slip power and heat

P = T_c Δω; E = ∫ T_c Δω dt; ΔT ≈ E/Σ_k m_k c_k

A coupling has no cooling of its own beyond its oil, so control units estimate temperature from slip power. Nissan's patent samples it every 20 ms, averages over 640 ms, and lets the estimate climb only while power exceeds the level at which heating and cooling balance ([US6769526](https://patents.google.com/patent/US6769526)). Published thresholds and readings are examples, not general limits:

- One patent enters protection at 130 °C or 10 kW of slip power and leaves it at 110 °C ([US8246520](https://patents.google.com/patent/US8246520)).
- A paper-based pack rose about 70 K during one brake shift ([MDPI Lubricants, 2024](https://www.mdpi.com/2075-4442/12/7/235)); carbon-lined steel plates reached about 250 °C on the FZG rig ([Springer, 2020](https://link.springer.com/article/10.1007/s10010-020-00436-9)).
- The plate surface runs hotter than the bulk oil, and that flash temperature drives oil oxidation and friction change ([SAE 2005-01-3890](https://saemobilus.sae.org/content/2005-01-3890)).

### 5.7 Drag when open

Oil sheared in each plate gap passes torque even at zero command. For a gap full of oil:

T_drag = z π η_oil Δω (r_o⁴ − r_i⁴)/(2 s)

This is the form used in [MDPI Processes, 2019](https://www.mdpi.com/2227-9717/7/9/557/htm), and it matches JTEKT's statement that drag rises with viscosity and relative speed and falls with clearance ([1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf)). The r⁴ term makes diameter expensive: plates 10% larger in both radii drag 46% more. JTEKT's low-drag ITCC cut drag by 94%, worth 1.7% on JTEKT's fuel index in a 2WD highway case ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)).

### 5.8 Judder and the friction slope

Linearising T_c around a slipping point shows the friction slope acting as damping on the driveline:

c_eq = z F_a r_m dμ/d(Δω)

If μ falls as slip speed rises, the clutch adds negative damping and the driveline can shudder in stick-slip. A positive slope is the usual criterion for smooth engagement ([MDPI Lubricants, 2024](https://www.mdpi.com/2075-4442/12/7/235); [STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx)). Glazed plates and oxidised oil both erode it ([Springer Friction, 2020](https://link.springer.com/doi/10.1007/s40544-020-0406-z)). A positive slope is not a guarantee: judder can also come from dither or parametric excitation ([Tentarelli et al., 2023](https://iris.unimore.it/bitstream/11380/1298645/13/1-s2.0-S0888327023001632-main_compressed.pdf)).

### 5.9 Torque vectoring

A left-right difference in rear tractive force makes a yaw moment ([MDPI Vehicles](https://www.mdpi.com/2624-8921/5/2/29)): M_z = ΔF_x t_r/2.

Sending more torque to the outside rear wheel turns the car into the corner and cuts understeer ([Koyo](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf)). Even without vectoring, moving traction from the front to the rear axle reduces understeer ([Chalmers](https://research.chalmers.se/publication/517045/file/517045_Fulltext.pdf)).

## 6. Control

The control unit sets a target torque many times a second from drive demand and measured slip, caps it with protective limits, and converts it into coil current, pump pressure or motor position. The controller, not the hardware, decides whether the car feels front-drive or all-wheel drive.

[Drawing in the live guide: coupling controller structure · from Nissan, Magna and Suzuki descriptions]

**Inputs.** Published examples, all broadly similar:

- JTEKT ITCC: four wheel speeds, throttle, the 4WD mode switch and a road-surface estimate, coordinated with ABS and stability control ([Koyo](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf)). JTEKT's 2022 unit adds an internal temperature sensor ([1019E](https://www.jtekt.co.jp/e/engineering-journal/assets/1019/1019e_11.pdf)).
- Haldex Gen V: wheel speeds and accelerations from the ABS unit, engine torque, steering angle and gearbox data ([Lviv Polytechnic paper](https://science.lpnu.ua/sites/default/files/journal-paper/2017/jun/3509/vnulpdm20147886.pdf)).
- BorgWarner's ITM concept: wheel speeds, yaw rate, steering angle, throttle, gear range and brake pedal ([Transmission Digest](https://www.transmissiondigest.com/?p=26157)).

**Feedforward and feedback.** Most strategies add a torque predicted from drive demand to a torque driven by slip.

- Nissan: target torque = a map of vehicle speed and pedal + a map of vehicle speed and front-to-rear speed difference ([US8412429](https://patents.google.com/patent/US8412429)).
- Magna: estimate the torque entering the transfer case from engine torque, converter ratio and gear ratio, take a share of it (40% in its example), and add a steering offset; no slip needed ([US7125364](https://patents.google.com/patent/US7125364)).
- Suzuki describes ALLGRIP Select as feedforward plus feedback ([Suzuki](https://www.globalsuzuki.com/allgrip/)). Audi's quattro ultra samples every 10 ms and predicts the need for AWD about 0.5 s ahead ([Audi](https://www.audi-technology-portal.de//en/drivetrain/quattro_en/audi-quattro-with-ultra-technology-en)).
- A slip-sum alternative integrates slip above a threshold and engages when the sum crosses a limit, with oscillation detection to avoid hunting ([US8635002](https://patents.google.com/patent/US8635002)).
- Electromagnets show hysteresis between current and force; one ITCC model compensates it with an inverse Preisach feedforward ([MDPI Processes, 2019](https://www.mdpi.com/2227-9717/7/9/557/htm)).

**Protective limits.**

| Situation | What the controller does | Source |
| --- | --- | --- |
| Braking, ABS, handbrake | Opens the coupling so it cannot couple the axles' brake torques | [VW Gen IV](https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf); [AWDwiki](https://www.awdwiki.com/en/haldex/) |
| Tight turns at low speed | Cuts torque by estimated turning radius, steering angle or speed | [US7258185](https://patents.google.com/patent/US7258185); [US6575261](https://patents.google.com/patent/US6575261); [US7125364](https://patents.google.com/patent/US7125364) |
| Temperature estimate too high | Nissan's options: cut current to zero and warn the driver for 60 s, or lock fully and open at a higher limit; or reduce torque until a lower threshold or key-off | [US6769526](https://patents.google.com/patent/US6769526); [US8412429](https://patents.google.com/patent/US8412429) |
| Sustained slip | Ask the engine for about 5% less torque, briefly up to 20%, with PID control on slip at 5 ms | [US8246520](https://patents.google.com/patent/US8246520) |
| Spare or mismatched tyre | Volvo limits speed on the spare to 80 km/h and notes the rear drive can be disengaged | [Volvo](https://volvocars.com/lb/support/car/v90/article/c73c954b9380b97ac0a801512086b8d5) |
| Restart after a stop | The temperature model starts from the stored value, from stored minus modelled cooling, or from ambient, depending on how long the car stood | [DE102015214624A1](https://patents.google.com/patent/DE102015214624A1/en) |

**Keeping torque accurate over life.** BorgWarner relies on factory break-in, calibration and thermal compensation ([SAE 2008-01-0303](https://saemobilus.sae.org/papers/approaches-achieving-awd-torque-accuracy-2008-01-0303)). Controllers relearn the kiss point, where the plates first touch, when accumulated slip energy or temperature says it may have moved ([US11685258](https://patents.google.com/patent/US11685258)). On the hardware side, a return spring on the ramp can hold actuation force steady as linings wear ([EP3069034A1](https://patents.google.com/patent/EP3069034A1/en)).

**Driver modes.** Many systems add a lock mode. The 2005 Hyundai Tucson's 4WD Lock fixed 50:50 below 40 km/h ([auto123](https://www.auto123.com/en/news/2005-hyundai-tucson-v6-road-test/42835/?page=6)); the Grand Vitara's Lock mode gives close to 50:50 ([Autocar India](https://www.autocarindia.com/car-news/maruti%20suzuki%20grand%20vitara%20allgrip%20awd%20tech%20explained-425096)); Nissan's ALL MODE 4x4 offered AUTO, 2WD and LOCK from the 2000 X-Trail ([Nissan Insider](https://nissaninsider.co.uk/25-years-of-adventure-tracing-the-nissan-x-trails-journey/)).

## 7. Friction materials, fluid and thermal limits

The lining and the oil together set μ, its slope against slip speed, and how both drift with heat and age, so a coupling's accuracy and smoothness are decided as much by tribology as by the actuator. The plates run in oil: a friction material bonded to a steel core plate, against plain steel separator plates whose roughness, flatness and runout affect hot spots ([STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx)).

| Lining | Character | Source |
| --- | --- | --- |
| Wet-laid paper | The most common wet friction material; grooves cut into it tune μ and cooling | [STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx) |
| Sintered | Conducts heat better, so it heats less than paper in the same shift, but tends to shudder more | [MDPI Lubricants, 2024](https://www.mdpi.com/2075-4442/12/7/235) |
| Carbon (CFRP, C/C) | Average μ 0.098–0.120 on the FZG rig and stable over 25,000 cycles, where paper and sintered linings are reported to degrade more; steel plates reached about 250 °C | [Springer, 2020](https://link.springer.com/article/10.1007/s10010-020-00436-9) |
| Thermal-spray and sintered layers | Used for higher temperatures and pressures | [STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx) |
| DLC-Si coated steel (ITCC pilot clutch) | JTEKT's coating for the small pilot clutch, run in a synthetic-base fluid | [1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf) |

**The oil is part of the friction pair.**

- Higher oil temperature and higher pressure both lowered μ in paper-pack tests ([MDPI Lubricants, 2024](https://www.mdpi.com/2075-4442/12/7/235)).
- Oxidised ATF raised μ, and so torque capacity, but in most cases flattened the friction slope, which erodes the margin against shudder ([Springer Friction, 2020](https://link.springer.com/doi/10.1007/s40544-020-0406-z)).
- JTEKT says its dedicated ITCC fluid allows fewer plates and gives about 1.4 times the durability life ([Koyo](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf)).
- Fluid makers screen torque-control fluids for split-μ behaviour on the SAE No. 2 machine before vehicle tests ([SAE 2006-01-3271](https://saemobilus-test.cld.sae.org/papers/next-generation-torque-control-fluid-technology-part-ii-split-mu-screening-test-development-2006-01-3271)).
- Wear debris from the plates ends up in the oil, which is why hydraulic couplings carry filters and screens (section 10).

**Service intervals disagree.** Several makers call the unit filled for life, but service sources recommend changes:

| Coupling | Recommended service | Source |
| --- | --- | --- |
| Haldex Gen IV (Ford, Land Rover, Volvo) | Oil and filter every 48,000 km or 3 years; filters are typically overloaded by about 80,000 km | [Bilstein febi](https://cdn.partsfinder.bilsteingroup.com/pf-document/Highlight181848_GB.PDF) |
| Haldex Gen I–II (VW) | Oil every 20,000 miles, filter every 40,000 miles | [TPS](https://tps.trade/insider/all-systems-go-as-haldex-put-under-the-spotlight/) |
| Haldex Gen IV–V (VW) | Oil every 3 years, no filter interval | [TPS](https://tps.trade/insider/all-systems-go-as-haldex-put-under-the-spotlight/) |
| Haldex (Volvo) | Fluid every 3 years or 30,000 miles; filter every 4 years | [Volvo guide](https://automotivetechinfo.com/wp-content/uploads/2018/04/Volvo-DEM-and-Haldex.pdf) |

**Thermal limits.** No source opened for this guide gives a general temperature limit for coupling linings or fluids; take limits from the lining and fluid suppliers for your pair. The figures in section 5.6 are examples, and one source says Haldex Gen IV switches its functions off above 100 °C oil temperature ([Lviv Polytechnic paper](https://science.lpnu.ua/sites/default/files/journal-paper/2017/jun/3509/vnulpdm20147886.pdf)).

## 8. Designing a coupling, step by step

Sizing a coupling means finding the smallest, lowest-drag clutch and actuator that deliver the torque the rear axle can use in every load case, at the worst-case friction coefficient, without overloading the driveline at the best case or overheating in abuse. No supplier publishes its full procedure; the steps below assemble the relations in sections 5–7 and the test standards in section 11. Steps 4–8 usually take several passes.

1. **Collect the inputs.** Vehicle mass and axle loads, centre-of-gravity height, wheelbase and tyre rolling radius; engine or motor torque and the gear ratios; PTU and rear drive unit ratios; the space available; the oil; targets for response time, drag, durability and noise.
2. **Define the load cases.** Split-μ launch (front on ice, rear on dry), full-throttle launch on dry and on snow, hill starts and towing, tight-turn parking, a spare or mismatched tyre, cold starts, high-speed cruise, and abuse such as front wheels spinning while the rears are held.
3. **Find the torque the coupling must carry.** For each case, T_c,req = μ_r · N_r · r_w / (i_R · η_R) with the load transfer from section 5.3, capped by what the engine can deliver. Take the largest and add a design margin.
4. **Choose the friction pair and size the pack.** Pick a lining and oil and get their μ range from the supplier, measured in that oil. Set r_o and r_i from the package and choose z; then F_a = T_c / (z · μ_min · r_m). Check the face pressure against the lining's limit, and trade z against r_m: more faces lower the force but lengthen the pack and add drag interfaces.
5. **Check the best case.** The force that gives the design torque at μ_min gives more at μ_max. Either size the propshaft and rear drive unit for that, or cap the command in software and calibrate the torque map (section 6).
6. **Size the actuator.** Hydraulic: piston area and pressure, plus pump flow for the response target. Ball ramp: ramp angle and pitch radius for the gain, then the pilot magnet or motor and gear train that supply the cam torque. Keep the ramp clear of self-locking (section 5.2).
7. **Check heat.** Compute slip power and energy for every case that slips: tight turns, mismatched tyres, wheelspin abuse. Compare the temperature rise with the thermal mass and set the protection thresholds the controller will use (sections 5.6 and 6).
8. **Check drag.** Warm and cold, in straight driving and in turns. Plate clearance, grooving, fluid viscosity and pilot drag all count, and the cam amplifies the pilot's share (section 3).
9. **Check judder.** Measure the friction slope of the lining-oil pair across temperature and age; it must stay positive (section 5.8).
10. **Calibrate the controller.** Current- or pressure-to-torque maps across temperature, kiss-point learning, braking and ESC interaction, tight-turn logic, thermal protection.
11. **Validate.** Friction-pair tests, component rigs and vehicle tests (section 11).

## 9. Worked example: sizing a rear coupling for a compact SUV

An 1,800 kg front-drive-based SUV needs a coupling good for 1,600 N·m to use its rear axle fully in a split-μ launch. Twenty friction faces on 75/55 mm plates carry that with 13.7 kN of clamp force at worst-case friction, and a 10° ball cam makes the force from about 121 N·m of pilot torque. The harder limits turn out to be elsewhere: the same force gives 67% more torque at the top of the friction range, and wheelspin abuse heats the pack by about 10 K every second. Every number was computed in code from the inputs below; all are assumed, illustrative values to replace with your own.

| Input | Value |
| --- | --- |
| Laden mass m | 1,800 kg |
| Wheelbase L; centre-of-gravity height h | 2.70 m; 0.65 m |
| Static rear axle share (l_f / L) | 40% |
| Tyre rolling radius r_w | 0.36 m |
| Engine torque; 1st gear; final drive; driveline efficiency | 400 N·m; 4.46; 3.20; 0.90 |
| Rear drive unit ratio i_R; efficiency η_R | 2.73; 0.95 |
| Plates: outer / inner friction radius | 75 / 55 mm, so r_m = 65 mm |
| Friction interfaces z | 20 (10 lined plates between 11 steel plates) |
| Plate μ: worst / nominal / best | 0.09 / 0.11 / 0.15, inside the 0.07–0.15 wet range ([STLE](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx)) |
| Ball cam: pitch radius r_b; ramp angle α; ball friction μ_b | 45 mm; 10°; 0.02 |
| Pilot clutch: interfaces; μ; mean radius | 10; 0.12; 55 mm |
| Thermal mass | 2.0 kg steel at 460 J/kg·K + 0.4 kg oil at 2,000 J/kg·K = 1,720 J/K |
| Plate gap s; oil viscosity warm / cold | 0.10 mm; 0.025 / 1.0 Pa·s |

1. **Load cases.** For the split-μ case, solving the load transfer of section 5.3 with front friction μ_f and rear friction μ_r gives N_r = m·g·(l_f/L + μ_f·h/L) / (1 − (μ_r − μ_f)·h/L).

   | Case | Rear axle load | Acceleration | Rear axle torque | Coupling torque |
   | --- | --- | --- | --- | --- |
   | Split-μ launch: fronts on ice (μ 0.10), rears on dry (μ 1.0) | 9,560 N (54%) | 5.76 m/s² (0.59 g) | 3,441 N·m | 1,327 N·m |
   | Full throttle on dry, engine-limited, rear share = rear load share | 59.5% | 7.93 m/s² (0.81 g) | 3,055 N·m | 1,178 N·m |
   | Snow, μ 0.30 all round | 8,338 N (47%) | 2.94 m/s² (0.30 g) | 901 N·m | 347 N·m |

   The engine delivers 400 × 4.46 × 3.20 × 0.90 = 5,138 N·m at the wheels in 1st, so the split-μ case is traction-limited and sets the size. With a 1.2 margin, 1,327 N·m becomes a design torque of **1,600 N·m**.
2. **Clamp force.** F_a = 1,600 / (20 × 0.09 × 0.065) = **13,675 N**.
   - Face area π × (75² − 55²) = 8,168 mm², so mean pressure 1.67 N/mm²; under uniform wear the peak, at the inner radius, is 1.98 N/mm². NPTEL's textbook example allows 1.4 N/mm² for its moulded lining ([NPTEL](https://archive.nptel.ac.in/content/storage2/courses/112106137/pdf/3_6.pdf)), so check yours against the lining supplier's data.
   - Alternatives: 16 faces on 65/45 mm plates need 20.2 kN at 2.92 N/mm²; 12 faces on 75/55 mm need 22.8 kN at 2.79 N/mm².
3. **Best case.** The same 13,675 N gives 1,956 N·m at μ 0.11 (+22%) and 2,667 N·m at μ 0.15 (+67%). At the rear axle that is 6,917 N·m against 4,150 N·m at the design point, so either the propshaft and rear drive unit are sized for it or the software caps the command and the torque map is calibrated (section 6).
4. **Ball cam and pilot.** G = 20 × 0.09 × 0.065 / (0.045 × tan 10°) = 14.75, so the friction-free pilot torque is 1,600 / 14.75 = 108.5 N·m. Ball friction of 0.02 cuts the force factor by 10.5%, raising it to **121 N·m**. The pilot clutch then needs 121.2 / (10 × 0.12 × 0.055) = **1,837 N** from the magnet. An 8° ramp raises G to 18.5 and a 12° ramp lowers it to 12.2, the trade-off of section 5.2.
5. **Tight turn.** On a 6 m rear radius at 10 km/h the front axle runs 9.66% fast, so the coupling slips at 2.03 rad/s against a propshaft speed of 21.1 rad/s. If 300 N·m stays applied, the rear axle is pushed with 778 N·m (2,161 N of tractive force) while the fronts are dragged back, and the clutch dissipates 610 W. At 100 N·m these fall to 720 N and 203 W. This is tight-corner braking, and why controllers cut torque in tight turns.
6. **Tyres at 100 km/h.** The propshaft turns at 210.6 rad/s. Subaru's 0.26% limit means 0.55 rad/s of slip, 110 W at 200 N·m. A spare that moves its axle by 1.5% means 3.16 rad/s: 632 W at 200 N·m and 5.1 kW at full torque, for as long as the car is driven. Hence spare-tyre detection and speed limits.
7. **Wheelspin abuse.** With the fronts spinning at 10 km/h while the rears are held, the coupling slips at 21.1 rad/s. At 800 N·m that is **16.9 kW**, above the 10 kW protection entry in [US8246520](https://patents.google.com/patent/US8246520), and the 1,720 J/K pack warms by about 10 K per second: 49 K in 5 s. At 20 km/h and the full 1,327 N·m it is 55.9 kW and 163 K in 5 s. The thermal mass, not the torque rating, limits abuse, so protection has to act within seconds.
8. **Drag.** Straight-line driving barely slips the plates. At the Subaru mismatch limit and 100 km/h the open pack drags 0.10 N·m with warm oil and 3.9 N·m with cold; in the 6 m turn, cold oil gives 14.4 N·m. These torques are small, which matches JTEKT's finding that the AWD fuel penalty comes mostly from bearings, seals and gears turning (section 12).
9. **Sanity check.** At the design point the rear axle can receive 1,600 × 2.73 × 0.95 = 4,150 N·m. Honda's second-generation i-VTM4 handles 3,000 N·m ([Honda](https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive)), and one paper quotes up to 3,600 N·m at the rear axle for Haldex Gen V, on an unclear basis ([Lviv Polytechnic paper](https://science.lpnu.ua/sites/default/files/journal-paper/2017/jun/3509/vnulpdm20147886.pdf)). The example is in the same range.

## 10. Failure modes and diagnosis

Most coupling complaints come from one of four places: the actuator stops making force (the car quietly becomes front-drive), the friction pair degrades (shudder or lost torque), tyres force continuous slip, or heat triggers protection. The quiet failure is the dangerous one, because the driver often gets no warning.

| Symptom | What is happening | Common causes | Source |
| --- | --- | --- | --- |
| Car drives as front-wheel drive, often with no warning light | The actuator makes no clamp force, and the system falls back to 2WD | Hydraulic units: plate debris turns the oil to sludge and clogs the filter or screen, and the pump starves; old pumps wear out their brushes; the control unit fails from corrosion or heat. On Volvos the oil temperature/pressure sensor is the most common fault | [FCP Euro](https://www.fcpeuro.com/blog/definitive-guide-to-haldex-all-wheel-drive); [Volvo guide](https://automotivetechinfo.com/wp-content/uploads/2018/04/Volvo-DEM-and-Haldex.pdf) |
| Shudder or judder on launch or in slow turns | Stick-slip in the pack | Friction slope turned negative through glazed plates or aged, oxidised oil | [SAE J3210](https://www.standards.nimonik.com/products/sae/j3210/); [Springer Friction, 2020](https://link.springer.com/doi/10.1007/s40544-020-0406-z) |
| Binding or scrubbing in parking manoeuvres | The coupling transmits torque in a tight turn (section 9, step 5) | Coupling not releasing; mismatched tyres adding to the kinematic slip | [US7258185](https://patents.google.com/patent/US7258185) |
| Clutch or coupling damage | Long-term forced slip | Tyres of different size or wear. Subaru limits circumference difference to 6 mm; AAA advises at most 2/32 inch difference in tread depth | [Subaru TechTIPS](https://static.nhtsa.gov/odi/tsbs/2021/MC-10205932-0001.pdf); [AAA](https://www.colorado.aaa.com/node/9562) |
| AWD fades after hard use in sand or snow | Thermal protection cuts torque | Long wheelspin; protection may hold torque off until the estimate cools or the key cycles | [US8412429](https://patents.google.com/patent/US8412429) |
| Less rear torque than commanded, growing with age | The current-to-torque relation has drifted | Lining wear moving the kiss point; friction change over life | [SAE 2008-01-0303](https://saemobilus.sae.org/papers/approaches-achieving-awd-torque-accuracy-2008-01-0303); [US11685258](https://patents.google.com/patent/US11685258) |

Some service sources report Haldex Gen V screens clogging in under about 16,000 km on modified cars, where wheelspin is frequent ([FCP Euro](https://www.fcpeuro.com/blog/definitive-guide-to-haldex-all-wheel-drive)).

**How to diagnose.**

1. Read the fault codes first; on VW's Gen IV, ABS faults must be cleared before the coupling's basic settings can run ([VW Gen IV](https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf)).
2. Check all four tyres for size and wear before blaming the coupling.
3. Check the fluid and the filter or screen; dark, debris-laden oil points to the friction pair.
4. On a rig or in the vehicle, step the command and measure the delivered torque or the rear-axle response. A unit that makes torque only with slip is behaving like a passive coupling and has lost its actuator.

## 11. Testing and validation

Couplings are proven at three levels: the friction pair on a standard machine, the coupling on a rig across temperature and command, and the vehicle on low-grip surfaces. SAE publishes a standard for characterising electronically controlled AWD couplings, SAE J3011; only its scope was open to this research ([SAE J3011](https://saemobilus.sae.org/content/j3011_201210)).

| Level | Test | What it shows | Source |
| --- | --- | --- | --- |
| Friction pair | SAE J2490 μPVT on the SAE No. 2 machine: break-in at 3,500 r/min, then 16 levels of speed, temperature and pressure, 25 engagements and one breakaway at each, on 0.701 kg·m² of inertia | μ and its slope across operating conditions | [SAE J2490](https://saemobilus.sae.org/standards/j2490_201208-sae-no-2-friction-test-machine-pvt-test) |
| Friction pair | SAE J3210: low-speed continuous-slip anti-shudder durability, ageing up to 120 h | Whether the slope turns negative over life | [SAE J3210](https://www.standards.nimonik.com/products/sae/j3210/) |
| Friction pair | Split-μ screening of torque-control fluids on the SAE No. 2 machine, correlated with a vehicle test | Fluid selection before vehicle work | [SAE 2006-01-3271](https://saemobilus-test.cld.sae.org/papers/next-generation-torque-control-fluid-technology-part-ii-split-mu-screening-test-development-2006-01-3271) |
| Friction pair | FZG KLP-260 (shifts and continuous slip) and LK-3 (micro-slip, static μ); carbon linings run 25,000-cycle endurance | Friction level, slope, temperature and durability | [MDPI Lubricants, 2024](https://www.mdpi.com/2075-4442/12/7/235); [Springer, 2020](https://link.springer.com/article/10.1007/s10010-020-00436-9) |
| Coupling rig | Haldex bench sequence from −30 to 120 °C, commanded in current, pressure or torque | Current- or pressure-to-torque maps across temperature | [Lund thesis](https://www2.iea.lth.se/publications/MS-Theses/Full%20document/5252_full_document.pdf) |
| Coupling rig | ITCC drag tests from −40 to 120 °C and 0–300 min⁻¹ slip | Open-pack drag, especially cold | [1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf) |
| Coupling rig | Step-response tests | Response time; JTEKT reports 54% shorter actuation for its high-response design | [1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf) |
| Vehicle | Throttle-off in a circle, double lane change | Stability gain from controlled torque management | [SAE 2004-01-1058](https://saemobilus.sae.org/papers/vehicle-dynamics-torque-management-devices-2004-01-1058) |
| Vehicle | Split-μ launches, hill starts, snow, tight-turn manoeuvres, shudder and noise checks | Traction, tight-corner behaviour, NVH | Load cases of section 8; no published procedure found |

The last row is the gap: no source opened for this guide publishes a vehicle procedure for hill starts, snow or thermal abuse, so those come from each maker's own test books.

## 12. Trends: disconnect, torque vectoring and electrification

The single coupling is being pushed three ways: makers disconnect the rear driveline to save fuel, split it into two clutches to steer the car with torque, and replace it with a second electric motor. Couplings are not disappearing yet; JTEKT expects conventional AWD to keep a large share for some time while electric AWD grows ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)).

**Disconnect.** JTEKT attributes about 80% of the extra fuel an on-demand AWD uses over 2WD to rotating losses; its breakdown is bearings and seals 42%, rear differential 20%, PTU 20% and added mass 18% ([1013E](https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf)). Opening the coupling is not enough, because the propshaft and gears still turn; a disconnect system stops them.

| System | How it disconnects | Claimed benefit | Source |
| --- | --- | --- | --- |
| Toyota RAV4 (2019) | Ratchet-type dog clutches on the front and rear shafts | Not stated | [Toyota](https://global.toyota/en/newsroom/toyota/21906523.html) |
| Magna Flex4, used in Audi quattro ultra (A4 allroad, 2016) | Clutch at the gearbox output closed by a motor-driven spindle; dog clutch in the rear differential, opened electrically and closed by springs; system predicts AWD need about 0.5 s ahead | Magna: 4–7% better economy, about 1 N·m drag; Audi: 0.3 l/100 km saved in real traffic, about 4 kg lighter | [SAE Mobility Engineering](https://www.mobilityengineeringtech.com/component/content/article/44983-sae-ma-00878); [Audi](https://www.audi-technology-portal.de//en/drivetrain/quattro_en/audi-quattro-with-ultra-technology-en) |
| GKN, Fiat 500X and Jeep Renegade (2015), later Jeep Compass | PTU disconnect plus an electro-mechanical rear clutch; reconnects in about 300 ms | Up to 4% better highway economy | [Autocar Pro](https://autocarpro.in/news-international/gkn-chinese-jv-partner-begin-production-awd-disconnect-jeep-renegade-23697) |
| GKN Active Driveline, Range Rover Evoque (2014) | Synchroniser and brake ahead of the PTU hypoid gears; Twinster clutches open behind the rear hypoid; disconnects above 22 mph in steady driving, reconnects within 300 ms | Land Rover: up to 11.4% lower fuel consumption, depending on model | [AI Online](https://www.ai-online.com/gkn-driveline-helps-the-2014-range-rover-evoque-achieve-greater-agility-with-superior-fuel-economy) |
| AAM EcoTrac, Jeep Cherokee (2014) | Both the PTU and the rear drive module disconnect | AAM puts the cost of conventional AWD at 1–3 mpg | [Automotive World](https://www.automotiveworld.com/news-releases/aam-introduces-industry-first-ecotractm-disconnecting-wheel-drive/) |

The other route is a coupling that drags less: JTEKT's low-drag ITCC cut drag by 94%, worth 1.7% on JTEKT's fuel index in a 2WD highway case ([1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf)).

**Torque vectoring.** Two clutches, one per rear wheel, replace the rear differential and can drive the outside wheel harder (sections 5.4 and 5.9).

- JTEKT's twin ITCC (November 2010) puts a coupling on each side of the rear axle with no differential gears ([1013E](https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf)). Nissan launched the Juke 16GT FOUR with ALL MODE 4x4-i torque vectoring the same month, up to 50% of torque to either rear wheel ([Nissan](https://global.nissannews.com/en/releases/101102-01-e)); the timing suggests the twin ITCC, but no source says so.
- GKN Twinster on the Ford Focus RS: up to 70% of torque rearward, up to 100% of that to one wheel, and 0.06 s from open to locked ([carsales](https://www.carsales.com.au/editorial/details/ford-focus-rs-full-tech-details-100948)); hydraulic pressure updated 100 times a second ([SAE Mobility Engineering](https://www.mobilityengineeringtech.com/component/content/article/42635-sae-ma-01879)).
- Honda moved from electromagnetic clutches (SH-AWD, 2004) to hydraulic ones: the 2015 TLX unit is 25% lighter with 1,200 N·m peak vectoring ([SAE Mobility Engineering](https://www.mobilityengineeringtech.com/component/content/article/41541)), and the 2023 i-VTM4 handles 3,000 N·m, 40% more, and responds 30% faster ([Honda](https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive)).
- Toyota's RAV4 Dynamic Torque Vectoring AWD sends up to 50% of torque rearward and biases it left or right ([Toyota](https://global.toyota/en/newsroom/toyota/21906523.html)); a JTEKT supply link is plausible but unconfirmed.

**Electrification.** A second motor makes the propshaft and coupling unnecessary. Toyota's E-Four (Estima Hybrid, 2001) puts a rear motor and differential in one transaxle ([Toyota](https://global.toyota/detail/203866)); the 2019 RAV4 E-Four varies the split from 100:0 to 20:80 ([Toyota](https://global.toyota/en/newsroom/toyota/27541875.html)). Electric drives still need clutches, though:

- Disconnects for the secondary motor: Magna's eDecoupling, in production from 2023, activates in under 100 ms and is claimed to contribute toward a 9% range increase ([APTI](https://www.automotivepowertraintechnologyinternational.com/news/engine-components/modular-edecoupling-unit-launched-by-magna.html)); Hyundai Transys began mass-producing an EV AWD disconnector in 2021 ([S&P Global](https://autotechinsight.spglobal.com/news/5261604/hyundai-transys-develops-awd-disconnector-technology-for-evs)).
- Clutch vectoring on e-axles: BorgWarner's torque-vectoring dual clutch, rated up to 2,600 N·m per clutch with production from 2022 ([BorgWarner, 2019](https://www.borgwarner.com/newsroom/press-releases/2019/10/28/borgwarner-develops-innovative-torque-vectoring-dual-clutch-system-for-electric-vehicles)), and its eTVD on the Polestar 3 ([BorgWarner, 2024](https://www.borgwarner.com/newsroom/press-releases/2024/05/02/borgwarner-supplies-polestar-bev-suvs-with-electric-torque-vectoring-and-disconnect-systems)).

**The industry now.** BorgWarner will supply Chery with its Gen VI XWD coupling, a Gen VI electronic limited-slip differential and a transfer case, in production from 2027 ([BorgWarner, 2025](https://www.borgwarner.com/newsroom/press-releases/2025/10/30/borgwarner-expands-collaboration-with-chery-to-supply-advanced-awd-products-for-global-growth)). Dauch Corporation, formerly American Axle, completed its purchase of Dowlais, GKN Automotive's parent, on 3 February 2026 ([Dauch annual report](https://www.sec.gov/Archives/edgar/data/1062231/000106223126000083/a26-aamx0035_2025annualrep.pdf)). Market estimates disagree by a factor of three, depending on scope: USD 3.06 billion in 2025 rising to 5.98 billion by 2032 ([360iResearch](https://www.giiresearch.com/report/ires1921150-all-wheel-drive-coupling-units-market-by-coupling.html)) against USD 1.0 billion in 2026 rising to 1.8 billion by 2036 ([Future Market Insights](https://www.futuremarketinsights.com/reports/electronic-awd-coupling-modules-market)).

## 13. Couplings in vehicles sold in India

Most AWD and 4x4 vehicles sold in India in 2024–26 use an on-demand coupling, but makers rarely say whose coupling or which actuator type. The confirmed supplier links are mostly older: BorgWarner on the Mahindra XUV500 and Tata Aria, and a BorgWarner transfer case on the MG Gloster. Global examples appear in sections 1, 2 and 4.

| Vehicle | AWD hardware | What is public | Not public |
| --- | --- | --- | --- |
| Mahindra XUV700 / XUV 7XO (diesel AT AWD) | On-demand coupling | AWD on the 2.2 diesel automatic only ([Rushlane](https://www.rushlane.com/mahindra-xuv700-recall-for-diesel-awd-critical-service-action-12442654.html)); still offered on the XUV 7XO from January 2026 ([Autocar India](https://www.autocarindia.com/car-news-amp/new-mahindra-xuv-7xo-suv-revealed-438720)); a 2022 recall concerned propeller-shaft bolts ([Asianet](https://www.asianetnews.com/auto-blog/mahindra-recalls-awd-variants-of-the-xuv700-resum0)) | Coupling type and supplier; do not assume the XUV500's BorgWarner unit carried over |
| Mahindra XUV500 (earlier) | On-demand coupling | Brochure calls it "intelligent All Wheel Drive" with "Interactive Torque Management" ([brochure](https://australiancar.reviews/_pdfs/Mahindra_XUV500_W8_Brochure_201604.pdf)); identified as BorgWarner NexTrac ([Motorbeam](https://www.motorbeam.com/?p=61361)) |  |
| Hyundai Tucson HTRAC (Signature diesel AT) | On-demand coupling with its own AWD control unit and Snow, Mud and Sand modes | [Rushlane](https://www.rushlane.com/new-hyundai-tucson-bookings-open-platinum-signature-variants-12443110.html?nonamp=1) | Coupling type and supplier; the sister Kia Sportage uses a coupling with a motor-driven electro-hydraulic actuator ([Kia shop manual via NHTSA](https://static.nhtsa.gov/odi/tsbs/2023/MC-10242937-0001.pdf)) |
| VW Tiguan R-Line 4MOTION; Skoda Kodiaq 4x4 | Electronically controlled multi-plate clutch | 2.0 TSI with DSG in both ([Autocar Pro](https://autocarpro.in/news/volkswagen-india-launches-all-new-tiguan-r-line-suv-at-₹4899-lakh-125887); [Evo India](https://evoindia.com/news/car-news/2025-skoda-kodiaq-launched-at-469-lakh-586876)); VW describes 4MOTION on transverse cars as such a clutch ([VW](https://volkswagen.com.au/en/technology/4motion.html)) | Which BorgWarner generation (GenV or GenVI) |
| Maruti Suzuki Grand Vitara ALLGRIP Select; Toyota Hyryder AWD | Electronically controlled coupling, Auto / Sport / Snow / Lock modes, feedforward plus feedback control | [Autocar India](https://www.autocarindia.com/car-news/maruti%20suzuki%20grand%20vitara%20allgrip%20awd%20tech%20explained-425096); [Suzuki](https://www.globalsuzuki.com/allgrip/); both offer AWD only with a 6-speed automatic from April 2025 ([Rushlane, Grand Vitara](https://www.rushlane.com/2025-maruti-suzuki-grand-vitara-launched-with-6-airbags-12521201.html?nonamp=1); [Rushlane, Hyryder](https://www.rushlane.com/2025-toyota-hyryder-updated-with-6at-awd-new-features-12521175.html)) | Actuator type and supplier; whether the two share hardware |
| Jeep Compass and Meridian 4x4 AT | Active Drive: PTU plus a wet clutch in the rear drive module, disconnecting the rear driveline on dry roads (global specification) | [Stellantis](https://www.media.stellantis.com/me-en/jeep-archive/press/new-jeep-compass-engineered-to-deliver-premium-on-road-performance-with-legendary-jeep-off-road-capability); Meridian 4x4 AT on Limited (O) and Overland ([Autocar Pro](https://autocarpro.in/news/jeep-india-expands-my25-meridian-lineup-with-4x4-at-on-limited-o-variant-124328)) | Whether the India-spec car keeps the disconnect; GKN supplies Compass disconnect AWD globally (section 12) |
| Mercedes-Benz GLA 4MATIC | Clutch in the rear axle | Electro-mechanically actuated in the current GLA 35, 100:0 to 50:50 ([Mercedes-AMG](https://www.automotiveworld.com/news/compact-all-rounder-as-an-entry-to-the-mercedes-amg-world-the-new-mercedes-amg-gla-35-4matic-2/)) | Which India variants carry 4MATIC |
| MG Gloster 4WD | BorgWarner transfer case, electronic shift-on-the-fly, seven terrain modes | [Mobility Outlook](https://mobilityoutlook.com/news/mg-gloster-blackstorm-launched-at-inr-4029-lakh) | Whether the case is on-demand or part-time |
| Mahindra Scorpio-N 4XPLOR | Part-time 4WD, no coupling: shift-on-the-fly 4H and 4L | [Mahindra](https://www.mahindra.com/news-room/press-release/en/mahindra-announces-the-introductory-prices-for-the-automatic-and-4wd-variants-of-the-scorpio-n-bookings-to-commence-from-30th-july) | Transfer-case supplier; sources conflict on whether the rear locker is mechanical or electronic ([Mahindra portfolio](https://www.mahindrafarmequipment.com/wp-content/uploads/2025/03/automotive-portfolio.pdf)) |
| Toyota Fortuner, Hilux | 4x4 with a locking differential | [Motoring World](https://motoringworld.in/car-news/fresh-face-toyota-launches-updated-fortuner/); [Motoring World](https://motoringworld.in/car-news/toyota-hilux-officially-unveiled-in-india-first-luv/) |  |
| Tata Harrier.ev QWD | Electric AWD: 158 PS front induction motor and 238 PS rear motor, 504 N·m | [Autocar Pro](https://www.autocarpro.in/analysis/review-tata-motors-powers-up-harrier-appeal-with-new-electric-variant-127885) | Torque split; disconnect hardware |
| BYD Sealion 7 Performance | Electric AWD, 390 kW and 690 N·m in total | [CnEVPost](https://cnevpost.com/2025/01/20/byd-launches-sealion-07-suv-india/) |  |
| Tata Aria (2011, discontinued) | BorgWarner torque-on-demand transfer case | [BorgWarner](https://borgwarner.com/newsroom/press-releases/2011/05/10/borgwarner-s-torque-on-demand-transfer-case-drives-new-tata-aria) |  |

Tata's diesel Harrier and Safari are front-drive only ([CarToq](https://svb1.cartoq.com/car-news/next-gen-tata-harrier-safari-details-revealed-new-platform-awd-system)). Not checked for this guide: Kia's India range, the BYD Seal and BMW xDrive variants sold in India.

## 14. Glossary

| Term | Meaning |
| --- | --- |
| Active coupling, on-demand coupling | A clutch between the axles whose clamp force a control unit sets |
| Ball cam, ball ramp | Two plates with ramped grooves and balls between them; turning one plate pushes them apart, making axial force |
| Clamp force F_a | The axial force squeezing the plate pack together |
| Disconnect | Dog or friction clutches that stop the propshaft and rear gears turning when AWD is not needed |
| Drag torque | Torque passed by an open pack through oil shear and pilot friction |
| e-AWD | An electric motor drives the second axle; there is no propshaft |
| Feedforward | Torque commanded from predicted need (engine torque, pedal) before any slip |
| Friction slope (μ–v slope) | How μ changes with sliding speed; a negative slope invites shudder |
| Hang-on AWD | A front-drive car whose rear axle is driven through a coupling only when needed |
| Hump mode | A viscous coupling partly locking after long slip has heated and expanded its fluid |
| ITCC | JTEKT's Intelligent Torque Controlled Coupling, an electromagnetic pilot design |
| ITM | BorgWarner's "InterActive Torque Management": vehicle-data control that pre-loads the clutch before slip |
| Kiss point | The actuator position or pressure at which the plates first touch |
| Overdrive (rear) | Gearing the rear axle slightly faster than the front so twin clutches can drive the outside wheel |
| Pilot clutch | A small clutch whose torque drives the ball cam of the main pack |
| PTU | Power take-off unit: the bevel gearset that turns the drive into the propshaft |
| RDU, RDM | Rear drive unit or module: the rear hypoid gear and differential, sometimes with the coupling inside |
| Split-μ | One axle or side on low grip and the other on high grip |
| Tight-corner braking | Driveline wind-up in a tight turn when the axles are forced to the same speed |
| Torque vectoring | Sending different torque to left and right wheels to make a yaw moment |
| Twin-clutch rear drive | Two couplings, one per rear wheel, in place of the rear differential (Twinster, SH-AWD, twin ITCC) |
| Viscous coupling | Interleaved plates in silicone fluid; torque grows with slip, with no actuator |

## 15. Sources and further reading

Every fact in this guide links to the page it came from. These are the sources it leans on most; all were opened for this guide.

**Supplier technical sources**

- JTEKT Engineering Journal: [1011E](https://www.jtekt.co.jp/e/engineering-journal/assets/1011/1011e_05.pdf) (ITCC generations, drag and the pilot clutch), [1013E](https://www.jtekt.co.jp/e/engineering-journal/assets/1013/1013e_04.pdf) (AWD trends, twin ITCC, loss breakdown), [1017E](https://www.jtekt.co.jp/e/engineering-journal/assets/1017/1017e_04.pdf) (low-drag and high-response ITCC), [1019E](https://www.jtekt.co.jp/e/engineering-journal/assets/1019/1019e_11.pdf) (ITCC for rear-drive layouts).
- JTEKT/Koyo, [*ITCC* product catalogue](https://koyo.jtekt.co.jp/support/catalog-download/uploads/DriveLine_ITCC.pdf).
- BorgWarner, [*Next generation AWD actuators*](https://www.borgwarner.com/docs/default-source/default-document-library/next-generation-awd-actuators.pdf), 2020: Haldex Gen I to GenVI.
- VW, [Haldex 4MOTION Generation IV](https://automotivetechinfo.com/wp-content/uploads/2019/08/VW-Haldex-4Motion-Generation-IV.pdf), and Volvo, [DEM and Haldex](https://automotivetechinfo.com/wp-content/uploads/2018/04/Volvo-DEM-and-Haldex.pdf): workshop-level descriptions.
- Audi, [quattro with ultra technology](https://www.audi-technology-portal.de//en/drivetrain/quattro_en/audi-quattro-with-ultra-technology-en).
- Honda, [i-VTM4](https://hondanews.com/en-US/honda-automobiles/releases/honda-i-vtm4-all-wheel-drive) and [SH-AWD announcement](https://global.honda/en/newsroom/news/2004/4040401a-eng.html).

**Papers, theses and teaching notes**

- [MDPI *Processes* 7(9) 557, 2019](https://www.mdpi.com/2227-9717/7/9/557/htm): an ITCC model with drag and control.
- [MDPI *Lubricants* 12(7) 235, 2024](https://www.mdpi.com/2075-4442/12/7/235): wet-clutch friction, temperature and shudder.
- [*Forschung im Ingenieurwesen*, 2020](https://link.springer.com/article/10.1007/s10010-020-00436-9): carbon linings on the FZG rig.
- [*Friction*, 2020](https://link.springer.com/doi/10.1007/s40544-020-0406-z): oil ageing and the friction slope.
- [Tentarelli et al., 2023](https://iris.unimore.it/bitstream/11380/1298645/13/1-s2.0-S0888327023001632-main_compressed.pdf): clutch judder dynamics.
- Lund University theses: [BorgWarner limited-slip clutch and ball ramp](https://lup.lub.lu.se/student-papers/record/9182462/file/9182465.pdf), [Haldex Gen I](https://lup.lub.lu.se/student-papers/record/8848420), [Haldex Gen V pump](https://www2.iea.lth.se/publications/MS-Theses/Full%20document/5283_full_document.pdf), [Haldex bench testing](https://www2.iea.lth.se/publications/MS-Theses/Full%20document/5252_full_document.pdf).
- [Lviv Polytechnic paper](https://science.lpnu.ua/sites/default/files/journal-paper/2017/jun/3509/vnulpdm20147886.pdf) on Haldex generations; some of its figures conflict with VW's.
- [STLE, *Lubrication fundamentals*, 2020](https://www.stle.org/files/TLTArchives/2020/08_August/Lubrication_Fundamentals.aspx); [NPTEL clutch design notes](https://archive.nptel.ac.in/content/storage2/courses/112106137/pdf/3_6.pdf); [Linköping vehicle-dynamics lecture](https://fs.isy.liu.se/courses/TSFS02/Lectures/Lecture2.pdf).
- SAE abstracts: [900556](https://saemobilus.sae.org/content/900556/) (ATTESA E-TS), [2004-01-0866](https://saemobilus.sae.org/content/2004-01-0866) (GKN ETM), [2007-01-0661](https://saemobilus.sae.org/content/2007-01-0661) (ITM 3e), [2008-01-0303](https://saemobilus.sae.org/papers/approaches-achieving-awd-torque-accuracy-2008-01-0303) (torque accuracy), [2004-01-1058](https://saemobilus.sae.org/papers/vehicle-dynamics-torque-management-devices-2004-01-1058) (vehicle dynamics).

**Patents** (control and actuator logic): [US7258185](https://patents.google.com/patent/US7258185), [US7125364](https://patents.google.com/patent/US7125364), [US8412429](https://patents.google.com/patent/US8412429), [US6769526](https://patents.google.com/patent/US6769526), [US8246520](https://patents.google.com/patent/US8246520), [US8635002](https://patents.google.com/patent/US8635002), [US11685258](https://patents.google.com/patent/US11685258), [EP1510715](https://patents.google.com/patent/EP1510715), [US8771128](https://patents.google.com/patent/US8771128), [US3760922](https://patents.google.com/patent/US3760922) (viscous coupling), [GB1475141A](https://patents.google.com/patent/GB1475141A/en) (Ferguson/GKN control coupling).

**Standards:** [SAE J2490](https://saemobilus.sae.org/standards/j2490_201208-sae-no-2-friction-test-machine-pvt-test), [SAE J3210](https://www.standards.nimonik.com/products/sae/j3210/), [SAE J3011](https://saemobilus.sae.org/content/j3011_201210).

**Further reading** (pointed to by the sources above, not opened here)

- SAE J3011 in full: the measurement and characterisation of electronically controlled AWD couplings.
- VW Self-Study Programmes on 4MOTION with the Haldex coupling, for workshop-level detail of each generation.
- Full texts of SAE 2007-01-0661 (BorgWarner ITM 3e) and 2008-01-0303 (torque accuracy).

**Gaps this research could not close:** published torque ratings and response times for ITCC and most Haldex generations; JTEKT as supplier to the 2019 RAV4 and the first ITCC vehicle; the maker of Gerodisc couplings; and the coupling suppliers for most vehicles sold in India.
