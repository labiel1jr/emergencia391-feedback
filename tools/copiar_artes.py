"""Gera assets/ a partir do repositório do jogo. Uso: python tools/copiar_artes.py <pasta HelloEmergency391>"""
import sys
from pathlib import Path
from PIL import Image

JOGO = Path(sys.argv[1])
SAIDA = Path(__file__).resolve().parent.parent / "assets"
SELOS = {"telefone": "desk/phone", "carimbo": "desk/stamp_warrant", "gravador": "desk/recorder", "radio": "desk/radio",
         "caderno": "desk/notebook", "relogio": "desk/wall_clock", "caneca": "desk/mug", "ficha": "ui/form"}
SETORES = {"medic": "torso_medic", "fire": "torso_fire", "police": "torso_police", "highway": "torso_highway",
           "rescue": "torso_rescue", "counselor": "torso_counselor"}
CABECAS = {"medic": "head_f1", "fire": "head_m1", "police": "head_m2", "highway": "head_m3", "rescue": "head_f3", "counselor": "head_f4"}


def selo(nome: str, origem: str) -> None:
    im = Image.open(JOGO / "art" / f"{origem}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im.thumbnail((160, 160), Image.LANCZOS)
    im.save(SAIDA / f"{nome}.webp", quality=88)


for nome, origem in SELOS.items():
    selo(nome, origem)
fundo = Image.open(JOGO / "art/desk/bg.jpg").convert("RGB")
fundo.thumbnail((1400, 1400), Image.LANCZOS)
fundo.save(SAIDA / "mesa.webp", quality=70)
tel = Image.open(JOGO / "art/desk/phone.png").convert("RGBA")
tel = tel.crop(tel.getbbox())
for nome, lado in (("favicon", 64), ("icone_192", 192)):
    base = Image.new("RGBA", (lado, lado), "#2a2420")
    t = tel.copy()
    t.thumbnail((lado * 9 // 10, lado * 9 // 10), Image.LANCZOS)
    base.alpha_composite(t, ((lado - t.width) // 2, (lado - t.height) // 2))
    base.save(SAIDA / f"{nome}.png")
