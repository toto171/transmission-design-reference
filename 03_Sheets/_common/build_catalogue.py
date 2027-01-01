"""Regenerates the calibrations and equations lists of built sheets in 03_Sheets/sheets_catalogue.json from the
modules (list_calibrations()) and the SPEC.md equation tags (S<nn>.<k>[a-z]). Run after a sheet changes."""
import importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILT = {"S15": "S15_hydraulic-system/s15_hydraulics.py",
         "S09": "S09_synchronisers-and-shift-effort/s09_synchronisers.py",
         "S01": "S01_vehicle-targets-and-ratios/s01_vehicle_targets_ratios.py",
         "S02": "S02_duty-cycle-and-load-spectrum/s02_duty_cycle_load_spectrum.py",
         "S03": "S03_gear-macro-geometry/s03_gear_macro_geometry.py",
         "S04": "S04_gear-rating/s04_gear_rating.py",
         "S05": "S05_micro-geometry-and-misalignment/s05_micro_geometry.py",
         "S06": "S06_shafts-and-splines/s06_shafts_splines.py",
         "S07": "S07_bearings/s07_bearings.py",
         "S14": "S14_planetary-synthesis/s14_planetary.py",
         "S12": "S12_wet-clutches-and-brakes/s12_wet_clutches.py",
         "S13": "S13_torque-converter-matching/s13_torque_converter.py",
         "S10": "S10_dog-clutches-and-sequential-shift/s10_dog_clutches.py",
         "S08": "S08_final-drive-and-differential/s08_final_drive_differential.py",
         "S11": "S11_dry-clutch-and-dual-mass-flywheel/s11_dry_clutch_dmf.py",
         "S16": "S16_cvt-variator/s16_cvt_variator.py"}


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def discover():
    """Every built sheet: the s<nn>_*.py in its folder that defines list_calibrations() (or, for a register
    sheet, the s<nn>_*.py that defines load_register()). Replaces the hand-kept BUILT list, which went stale."""
    import glob
    found = {}
    for folder in sorted(glob.glob(os.path.join(ROOT, "S[0-9][0-9]_*"))):
        sid = os.path.basename(folder)[:3]
        for p in sorted(glob.glob(os.path.join(folder, "s[0-9][0-9]_*.py"))):
            text = open(p, encoding="utf-8").read()
            if "def list_calibrations" in text or "def load_register" in text:
                found[sid] = os.path.relpath(p, ROOT)
                break
    return found


def main(built=None):
    built = built or discover()
    p = os.path.join(ROOT, "sheets_catalogue.json")
    cat = json.load(open(p, encoding="utf-8"))
    for sh in cat["sheets"]:
        if sh["id"] not in built:
            continue
        mod = load(os.path.join(ROOT, built[sh["id"]]))
        cals = mod.list_calibrations() if hasattr(mod, "list_calibrations") else []
        sh["calibrations"] = sorted(c.name for c in cals)
        spec_v = getattr(mod, "SPEC_VERSION", None)
        res = os.path.join(os.path.dirname(ROOT), "04_Benchmarks", "results", f"{sh['id']}.json")
        bench = (f"benchmark rows in 04_Benchmarks/results/{sh['id']}.json" if os.path.exists(res)
                 else "register sheet, no benchmark case (accepted on JSON/CSV outputs and schema validation)")
        sh["status"] = (f"built v{getattr(mod, 'VERSION', '?')}" + (f" (SPEC v{spec_v})" if spec_v else "")
                        + f"; {bench}; review state in 00_Charter/INDEX.md")
        spec = open(os.path.join(ROOT, sh["folder"], "SPEC.md"), encoding="utf-8").read()
        eqs = sorted(set(re.findall(r"\(({}\.\d+[a-z]?)\)".format(sh["id"]), spec)),
                     key=lambda e: (int(re.findall(r"\.(\d+)", e)[0]), e))
        sh["equations"] = eqs
        sh["version"] = mod.VERSION
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cat, f, indent=1, ensure_ascii=False)
    return p


if __name__ == "__main__":
    print(main())
