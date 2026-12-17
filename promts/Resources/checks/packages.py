"""Verify the local four-application Resources beta build. Never installs packages."""
from hashlib import sha256
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

folder = Path(sys.argv[1])
styles = Path(__file__).resolve().parents[3] / "src/Clayzor.Lib.Web.Controls/wwwroot"
def digest(data):
    return sha256(data).hexdigest().upper()

dlls = {}
hashes = set()
for app in ("Inventory", "Locations", "Users", "Resources"):
    archive = folder / (app + "-beta.zip")
    with ZipFile(archive) as z:
        ancm = ET.fromstring(z.read("web.config")).find(".//aspNetCore")
        assert ancm.attrib["hostingModel"].lower() == "outofprocess", app
        assert not any(n.startswith("wwwroot/_content/") for n in z.namelist())
        hashes.add(z.read("ClayLibraries.sha256").decode().strip())
        files = {n: digest(z.read(n)) for n in z.namelist() if n.startswith(("Clayzor.", "MudBlazor")) and n.endswith(".dll")}
        assert {"Clayzor.Lib.Web.Controls.dll", "Clayzor.Lib.Web.DBSelect.dll", "Clayzor.Lib.Entities.dll",
                "Clayzor.Lib.DALC.dll", "Clayzor.Lib.Web.Settings.dll", "MudBlazor.dll"} <= files.keys()
        for name, value in files.items():
            assert dlls.setdefault(name, value) == value, (app, name)
        print(app, digest(archive.read_bytes()))
assert len(hashes) == 1, hashes
expected = hashes.pop()
with ZipFile(folder / ("Libraries-" + expected + ".zip")) as z:
    names = sorted((n for n in z.namelist() if not n.endswith("/")), key=lambda n:n.replace("/", chr(92)))
    manifest = "".join(f"{digest(z.read(n))}  {n}\n" for n in names)
    assert digest(manifest.encode()) == expected
    print("Libraries", expected, len(names))
with ZipFile(folder / "Styles-beta.zip") as z:
    actual = {n for n in z.namelist() if not n.endswith("/")}
    assert actual == {f.relative_to(styles).as_posix() for f in styles.rglob("*") if f.is_file()}
    for n in actual:
        assert z.read(n) == (styles/n).read_bytes(), n
    print("Styles", len(actual))
print("DLL", *sorted(dlls))
