"""Modele v4 korzystają również z istniejących tekstur mebli."""
import json
from pathlib import Path
from zipfile import ZipFile


def files():
    with ZipFile(Path(__file__).with_name("dekoracje_v4.zip")) as z:
        result = {name: z.read(name) for name in z.namelist()}
    with ZipFile(Path(__file__).with_name("meble.zip")) as z:
        result.update({n: z.read(n) for n in z.namelist() if n.startswith("assets/axon/")})
    import meble_zbiorcze   # zbiorcze regały, lady i ławki dla struktur (meble_zbiorcze.py)
    result.update(meble_zbiorcze.pliki(result))
    return result


def verify(path):
    with ZipFile(path) as z:
        for name, data in files().items():
            if z.read(name) != data:
                raise ValueError(f"{path}: zmieniony zasób {name}")
            if "/models/" in name:
                model = json.loads(data)
                if model.get("parent", "").startswith("axon:"):
                    z.getinfo("assets/axon/models/" + model["parent"][5:] + ".json")
                for t in model.get("textures", {}).values():
                    if t.startswith("axon:"):
                        z.getinfo("assets/axon/textures/" + t[5:] + ".png")
