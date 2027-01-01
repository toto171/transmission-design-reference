"""The drawing on the home page: a six-speed gearbox in section with a final drive, from the ratios in the benchmark data."""
A, YO, YC, ICM = 200, 232, 432, 1.5        # centre distance, output axis, countershaft axis, assumed constant-mesh ratio
POS = {3: 292, 2: 352, 1: 470, 5: 530, 6: 648}; XIN = 176; SLEEVE = {"a": (234, {4: -1, 3: 1}), "b": (411, {2: -1, 1: 1}), "c": (589, {5: -1, 6: 1})}; W = 34
AX = 880                                     # axle position
def rad(i): q = i / ICM; o = A * q / (1 + q); return o, A - o
def gear(x, y, r, bore, cls):
    """one gear in section: two halves, each rim, web and hub"""
    o, h = [], W / 2
    for s in (-1, 1):
        rim, hub = min(14, (r - bore) * .32), min(12, (r - bore) * .3); a, b, c, d = r, r - rim, bore + hub, bore
        o.append("M" + " ".join(f"{px:g},{y + s * py:.1f}" for px, py in [(x-h, a), (x+h, a), (x+h, b), (x+6, b), (x+6, c), (x+h, c), (x+h, d), (x-h, d), (x-h, c), (x-6, c), (x-6, b), (x-h, b)]) + "Z")
    t = "".join(f"M{x-h:g},{y+s*(r-5):.1f}H{x+h:g}" for s in (-1, 1))
    return f'<path class="{cls}" d="{"".join(o)}"/><path class="pitch" d="{t}"/>'
def bearing(x, y, r, R): return "".join(f'<g class="brg"><rect x="{x-10}" y="{y+s*((r+R)/2)-(R-r)/2:g}" width="20" height="{R-r:g}"/><circle cx="{x}" cy="{y+s*(r+R)/2:g}" r="{(R-r)*.27:.1f}"/></g>' for s in (-1, 1))
def path(k, I):
    w = "M-10,232"
    if k == 4: return w + f"H{AX}"
    return w + f"H{XIN}V{YC}H{POS[k]}V{YO}H{AX}"
def draw(I, parts, link):
    ro, rl = A / (1 + ICM), A - A / (1 + ICM); g = []
    add = g.append
    # housing
    add('<path class="oil" d="M134,520H690V560Q690,588 662,588H162Q134,588 134,560Z"/>')
    add('<path class="hsg" fill-rule="evenodd" d="M122,90Q122,66 146,66H610Q640,66 660,90L702,150V560Q702,600 662,600H162Q122,600 122,560Z M134,98V560Q134,588 162,588H662Q690,588 690,560V154L651,98Q644,78 612,78H152Q134,78 134,98Z"/>')
    add('<path class="hsg" d="M122,66L96,40H30V52H92L112,74ZM122,420L96,446H30V434H92L112,412Z"/>')
    # shafts
    add('<path class="shaft" d="M-10,224H202V240H-10ZM214,222H760V242H214ZM140,420H684V444H140Z"/>')
    # clutch and flywheel
    add('<g class="clu"><path class="steel" d="M28,112H46V352H28ZM46,112H58V134H46ZM46,330H58V352H46Z"/><path class="brass" d="M50,146H58V212H50ZM50,252H58V318H50Z"/><path class="steel" d="M62,140H72V206H62ZM62,258H72V324H62Z"/><path class="line" d="M58,118L84,196L76,214M58,346L84,268L76,250"/></g>')
    add(f'<path class="steel" d="M716,204H728V224H716ZM716,240H728V260H716Z"/>')
    # fixed gears: constant mesh and countershaft; loose gears on the output shaft
    add(gear(XIN, YC, rl, 12, "steel")); add(gear(XIN, YO, ro, 8, "steel"))
    for k, x in POS.items():
        o, l = rad(I[k-1]); add(gear(x, YC, l, 12, "steel")); add(f'<g class="loose" data-g="{k}">{gear(x, YO, o, 10, "free")}</g>')
    # synchronisers
    for n, (x, m) in SLEEVE.items():
        add(f'<path class="steel" d="M{x-9},{YO-38}H{x+9}V{YO-10}H{x-9}ZM{x-9},{YO+10}H{x+9}V{YO+38}H{x-9}Z"/>')
        add(f'<g class="slv" data-m="{" ".join(f"{k}:{v}" for k, v in m.items())}"><path class="brass" d="M{x-14},{YO-52}H{x-5}V{YO-46}H{x+5}V{YO-52}H{x+14}V{YO-38}H{x-14}ZM{x-14},{YO+52}H{x-5}V{YO+46}H{x+5}V{YO+52}H{x+14}V{YO+38}H{x-14}Z"/></g>')
    for a in ((134, YO, 8, 30), (690, YO, 10, 32), (134, YC, 12, 34), (690, YC, 12, 34)): add(bearing(*a))
    # final drive, seen from above
    add(f'<path class="shaft" d="M{AX-7},36H{AX+7}V428H{AX-7}Z"/><path class="tyre" d="M{AX-44},12h88q8,0 8,8v40q0,8 -8,8h-88q-8,0 -8,-8v-40q0,-8 8,-8ZM{AX-44},396h88q8,0 8,8v40q0,8 -8,8h-88q-8,0 -8,-8v-40q0,-8 8,-8Z"/>')
    add(f'<path class="hsg" fill-rule="evenodd" d="M770,210H790L812,150H950Q966,150 966,166V298Q966,314 950,314H812L790,254H770ZM782,222V242H798L820,302H944Q954,302 954,292V172Q954,162 944,162H820L798,222Z"/>')
    add(f'<path class="shaft" d="M750,224H812V240H750Z"/><path class="steel" d="M806,216L834,198V266L806,248Z"/><path class="steel" d="M838,172H852V292H838Z"/><path class="free" d="M852,194H912V270H852Z"/><path class="steel" d="M870,198H890L884,216H876ZM870,266H890L884,248H876Z"/><path class="steel" d="M{AX-16},216H{AX+16}V248H{AX-16}Z"/>')
    add(f'<path class="under" d="{path(1, I)}M{AX},52V412"/><path id="flow" class="flow" d="{path(1, I)}M{AX},{YO}V52M{AX},{YO}V412"/>')
    spot = {"1": (44, 84), "2": (470, 540), "3": (411, 152), "4": (760, 196), "5": (690, 372), "6": (560, 72), "7": (240, 562), "8": (930, 128)}
    for n, name, s, c in parts: x, y = spot[n]; add(f'<a href="{link(s)}" class="bal" data-p="{n}"><title>{name}</title><circle cx="{x}" cy="{y}" r="17"/><text x="{x}" y="{y}">{n}</text></a>')
    return f'<svg id="box" viewBox="-6 0 990 612" role="group" aria-label="Section through a six-speed gearbox and final drive. Numbered parts link to their calculation sheets.">{"".join(g)}</svg>'
