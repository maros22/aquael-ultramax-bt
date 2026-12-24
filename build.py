"""Package only runtime files and verify every extracted byte."""

import json
from pathlib import Path
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
BASE = Path("custom_components/aquael_bt")
files = [
    BASE / name
    for name in (
        "__init__.py",
        "config_flow.py",
        "coordinator.py",
        "heater.py",
        "heater_control.py",
        "binary_sensor.py",
        "sensor.py",
        "entity.py",
        "number.py",
        "protocol.py",
        "select.py",
        "switch.py",
        "time.py",
        "transport.py",
        "manifest.json",
        "brand/icon.png",
        "brand/icon@2x.png",
        "strings.json",
        *(f"translations/{lang}.json" for lang in ("sk", "en", "cs", "de", "fr", "pl", "hu")),
    )
]
version = json.loads((ROOT / BASE / "manifest.json").read_text())["version"]
out = ROOT / "dist" / f"aquael_bt-{version}.zip"
out.parent.mkdir(exist_ok=True)
with ZipFile(out, "w", compression=ZIP_DEFLATED) as z:
    for name in files:
        z.write(ROOT / name, name.as_posix())
with ZipFile(out) as z, tempfile.TemporaryDirectory() as tmp:
    assert z.testzip() is None
    assert z.namelist() == [p.as_posix() for p in files]
    z.extractall(tmp)
    for name in files:
        data = (Path(tmp) / name).read_bytes()
        assert data == (ROOT / name).read_bytes()
        if name.suffix == ".json":
            json.loads(data)
        elif name.suffix == ".py":
            compile(data, str(name), "exec")
print(out.name, len(files))

card = Path("www/aquael-bt/aquael-card.js")
card_version = "1.5.1"
assert f"card {card_version} " in (ROOT / card).read_text(encoding="utf-8").splitlines()[0]
with ZipFile(ROOT / "dist" / f"aquael-card-{card_version}.zip", "w", compression=ZIP_DEFLATED) as z:
    z.write(ROOT / card, card.as_posix())
with ZipFile(ROOT / "dist" / f"aquael-ultramax-bt-{version}-card-{card_version}.zip", "w", compression=ZIP_DEFLATED) as z:
    for name in [*files, card]:
        z.write(ROOT / name, name.as_posix())
