#!/usr/bin/env python3
# Gera o AppIcon do iOS (GrupoND) a partir de res/mac-icon.png.
# iOS exige icone OPACO e quadrado (sem canal alfa): achatamos o simbolo ND
# sobre fundo branco e redimensionamos para cada tamanho do Contents.json.
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(HERE, "mac-icon.png")
ICONSET = os.path.join(
    ROOT, "flutter", "ios", "Runner", "Assets.xcassets", "AppIcon.appiconset"
)
BG = (255, 255, 255)  # fundo branco; o iOS aplica o arredondamento

# master 1024 opaco
src = Image.open(SRC).convert("RGBA")
master = Image.new("RGB", src.size, BG)
master.paste(src, (0, 0), src)
master.save(os.path.join(HERE, "ios-icon.png"))

with open(os.path.join(ICONSET, "Contents.json"), encoding="utf-8") as f:
    contents = json.load(f)

seen = {}
for img in contents["images"]:
    fname = img["filename"]
    base = float(img["size"].split("x")[0])
    scale = int(img["scale"].rstrip("x"))
    px = int(round(base * scale))
    seen.setdefault(fname, px)

for fname, px in sorted(seen.items(), key=lambda kv: kv[1]):
    out = master.resize((px, px), Image.LANCZOS)
    out.save(os.path.join(ICONSET, fname))
    print(f"{fname}: {px}x{px}")

print(f"\nTotal: {len(seen)} arquivos + res/ios-icon.png (master 1024 opaco)")
