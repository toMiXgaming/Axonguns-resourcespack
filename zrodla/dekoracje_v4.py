"""Modele v4 korzystają również z istniejących tekstur mebli."""
import json
from pathlib import Path
from zipfile import ZipFile


def files():
    with ZipFile(Path(__file__).with_name("dekoracje_v4.zip")) as z:
        return {name: z.read(name) for name in z.namelist()}


def verify(path):
    with ZipFile(path) as z:
        for name, data in files().items():
            if z.read(name) != data:
                raise ValueError(f"{path}: zmieniony zasób {name}")
            if "/models/" in name:
                for t in json.loads(data)["textures"].values():
                    if t.startswith("axon:"):
                        z.getinfo("assets/axon/textures/" + t[5:] + ".png")
