"""Gera presskit/ (imagens, GIFs, logo e zip) para presskit.html.
Uso: python tools/montar_presskit.py <pasta HelloEmergency391> <pasta de trabalho>

A pasta de trabalho tem foto/ e cena/, filmadas com tests/trailer_take.tscn do jogo (comando no topo do .gd):
  foto/  cenas mesa, porta, vidas, obra, ordem, prisao, recursos, jornal, chefes e gente, com a pasta como último argumento
  cena/  mesa, porta, vidas, obra, prisao e chefes em .avi (--write-movie)"""
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

JOGO, OBRA = Path(sys.argv[1]), Path(sys.argv[2])
SAIDA = Path(__file__).resolve().parent.parent / "presskit"
(SAIDA / "crew").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(JOGO / "tools"))
from montar_divulgacao import OURO, TINTA, abrir, recortar, recortar_peca  # noqa: E402

FOTOS = {"desk_lie": "contradicao", "map_warrant": "mandado", "iron_door": "porta", "shelter": "ponteiros", "shelter_close": "trabalho",
         "build": "pronto", "order": "ordem", "newspaper": "jornal", "innocent": "prisao",
         "boss_doorbreaker": "chefe_RAM", "boss_smuggler": "chefe_SMUGGLER", "boss_commissioner": "chefe_OFFICER"}
GIFS = {  # nome: (cena, começo, duração)
    "map_warrant": ("mesa", 11, 4.5), "iron_door": ("porta", 0.8, 4.5), "shelter_close": ("vidas", 0.9, 3), "build": ("obra", 1.8, 3.5),
    "innocent": ("prisao", 0.9, 3.5),
    "boss_doorbreaker": ("chefes", 0.9, 3), "boss_smuggler": ("chefes", 4.95, 3), "boss_commissioner": ("chefes", 9, 3)}
CREW = {"ambulance": "MEDIC", "police": "POLICE", "highway_patrol": "HIGHWAY", "fire_brigade": "FIRE", "civil_defense": "CIVIL", "crisis_support": "COUNSELOR"}
CHEFES = {"doorbreaker": (0, 1092), "smuggler": (1080, 1790), "commissioner": (1810, 2450)}


def salvar(img, nome, qualidade=88):
    img.convert("RGB").save(SAIDA / nome, quality=qualidade, optimize=True)


def cartao(figura, altura, nome):
    """Figura de corpo inteiro sob a lâmpada do corredor do abrigo, em 4:3."""
    fundo = recortar(abrir("abrigo_corredor.jpg"), (1200, 900), (0.36, 0.30, 0.64, 0.70))
    figura = figura.crop(figura.getbbox())
    figura = figura.resize((round(figura.width * altura / figura.height), altura), Image.LANCZOS)
    fundo.paste(figura, ((1200 - figura.width) // 2, 880 - altura), figura)
    salvar(fundo, nome)


def gif(item):
    nome, (cena, de, dura) = item
    filtro = "fps=10,hqdn3d=3:3:8:8,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(de), "-t", str(dura), "-i", str(OBRA / f"cena/{cena}.avi"),
                    "-filter_complex", filtro, "-loop", "0", str(SAIDA / f"{nome}.gif")], check=True)


for nome, origem in FOTOS.items():
    salvar(recortar(Image.open(OBRA / f"foto/{origem}.png").convert("RGB"), (1920, 1080)), f"{nome}.jpg")
for nome, papel in CREW.items():
    cartao(Image.open(OBRA / f"foto/gente_{papel}.png").convert("RGBA"), 720, f"crew/{nome}.jpg")
for nome, (x0, x1) in CHEFES.items():
    cartao(recortar_peca("cerco_chefes.jpg", (x0, 0, x1, 1512), 1300), 800, f"art_{nome}.jpg")

salvar(Image.open(JOGO / "docs/divulgacao/trailer/arte_titulo.jpg"), "key_art_1920x1080.jpg", 92)
salvar(Image.open(JOGO / "docs/divulgacao/wallpaper_jogo_1920x1080.jpg"), "key_art_no_title_1920x1080.jpg", 92)
salvar(Image.open(JOGO / "docs/divulgacao/jornal/001_en.jpg"), "art_newspaper.jpg")
fonte = ImageFont.truetype(str(JOGO / "art/fonts/Staatliches-Regular.ttf"), 300)
for nome, cor in (("logo_gold", OURO), ("logo_dark", TINTA)):
    logo = Image.new("RGBA", (2400, 400), cor + (0,))
    ImageDraw.Draw(logo).text((1200, 200), "HELLO, EMERGENCY 391", font=fonte, fill=cor + (255,), anchor="mm")
    logo.crop(logo.getbbox()).save(SAIDA / f"{nome}.png", optimize=True)
icone = Image.open(JOGO / "art/icon/icone.png").convert("RGB")
icone.resize((512, 512), Image.LANCZOS).save(SAIDA / "icon_512.png", optimize=True)
trailer = JOGO / "export/trailer/trailer_0.4.0_en_16x9_x.mp4"
(SAIDA / "trailer_en.mp4").write_bytes(trailer.read_bytes())

with ThreadPoolExecutor(3) as fila:
    list(fila.map(gif, GIFS.items()))

pacote = SAIDA / "hello_emergency_391_presskit.zip"
pacote.unlink(missing_ok=True)
with zipfile.ZipFile(pacote, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(SAIDA.rglob("*")):
        if f.is_file() and f != pacote:
            z.write(f, f.relative_to(SAIDA))
for f in sorted(SAIDA.rglob("*")):
    if f.is_file():
        print(f"{f.stat().st_size // 1024:6} KB  {f.relative_to(SAIDA).as_posix()}")
