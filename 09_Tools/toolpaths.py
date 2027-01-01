"""Find the external tools the lanes call: LibreOffice, Poppler and LaTeX.

PATH first, then the usual install locations, so a tool that is installed but not
on PATH still works (the LibreOffice installer never adds itself to PATH). On Linux
or WSL the install locations simply do not exist and PATH decides.

    import toolpaths
    toolpaths.ensure_path()               # bare names now work in subprocess calls
    exe = toolpaths.require("latexmk")    # full path, or a clear error

sheetkit.py calls ensure_path() on import, so sheet tests and exports need nothing more.
"""
import atexit
import glob
import os
import shutil
import tempfile

_LOCAL = os.environ.get("LOCALAPPDATA", "")
_PROGRAM_FILES = [os.environ.get("ProgramFiles", r"C:\Program Files"),
                  os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")]

_LOCATIONS = {
    "libreoffice": [os.path.join(p, "LibreOffice", "program") for p in _PROGRAM_FILES],
    "poppler": [os.path.join(_LOCAL, "Microsoft", "WinGet", "Packages",
                             "oschwartz10612.Poppler_*", "poppler-*", "Library", "bin")],
    "miktex": [os.path.join(_LOCAL, "Programs", "MiKTeX", "miktex", "bin", "x64")]
              + [os.path.join(p, "MiKTeX", "miktex", "bin", "x64") for p in _PROGRAM_FILES],
}

TOOLS = {
    "soffice": "libreoffice",
    "pdftoppm": "poppler", "pdftotext": "poppler", "pdfinfo": "poppler",
    "latexmk": "miktex", "pdflatex": "miktex",
}


def _install_dirs(package):
    for pattern in _LOCATIONS.get(package, []):
        yield from sorted(glob.glob(pattern), reverse=True)  # newest version first


def which(name):
    """Full path of a tool, or None. PATH first, then the install locations."""
    found = shutil.which(name)
    if found:
        return found
    for folder in _install_dirs(TOOLS.get(name)):
        found = shutil.which(name, path=folder)
        if found:
            return found
    return None


def require(name):
    """Full path of a tool; raises if it is missing, so nothing passes by skipping."""
    found = which(name)
    if not found:
        raise FileNotFoundError(f"{name} not found on PATH or in the install locations (09_Tools/toolpaths.py)")
    return found


def _private_libreoffice_profile():
    # One LibreOffice profile serves one process at a time. Parallel lanes sharing the
    # default profile would hand their conversion to the first instance and get no output.
    if "UserInstallation" in os.environ:
        return
    folder = tempfile.mkdtemp(prefix="lo_profile_")
    atexit.register(shutil.rmtree, folder, ignore_errors=True)
    os.environ["UserInstallation"] = "file:///" + folder.replace("\\", "/").lstrip("/")


def ensure_path():
    """Put every found tool's folder on this process's PATH (children inherit it)."""
    entries = os.environ.get("PATH", "").split(os.pathsep)
    for name in TOOLS:
        found = which(name)
        if found and os.path.dirname(found) not in entries:
            entries.insert(0, os.path.dirname(found))
    os.environ["PATH"] = os.pathsep.join(entries)
    _private_libreoffice_profile()


if __name__ == "__main__":
    for tool in TOOLS:
        print(f"{tool:10s} {which(tool) or 'MISSING'}")
