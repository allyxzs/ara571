"""Gera assets/print.png e assets/demo.gif com PIL (desenho da UI-objeto).

O print retrata o contêiner com nervuras, barras de travamento, selo
aduaneiro e o mapa-múndi com rotas; o GIF anima o navio na rota
Shenzhen → Santos e o carimbo do selo. Determinístico, sem rede.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")

FUNDO = (43, 47, 46)
VERDE = (31, 111, 107)
VERDE_ESC = (20, 80, 76)
VERDE_CLARO = (35, 122, 117)
BORDA = (15, 61, 58)
CREME = (244, 234, 216)
PAPEL = (247, 239, 219)
VERMELHO = (179, 58, 30)
LARANJA = (228, 87, 46)
AMARELO = (242, 176, 74)
TINTA = (38, 52, 58)
MAPA_FUNDO = (23, 63, 61)
CONTINENTE = (232, 220, 192)


def fonte(tamanho, negrito=False):
    candidatos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def desenhar_conteiner(d, x0, y0, x1, y1):
    d.rounded_rectangle([x0, y0, x1, y1], 10, fill=VERDE, outline=BORDA,
                        width=10)
    # nervuras da chapa ondulada
    x = x0 + 14
    while x < x1 - 20:
        d.rectangle([x, y0 + 8, x + 16, y1 - 8], fill=VERDE_CLARO)
        d.rectangle([x + 16, y0 + 8, x + 24, y1 - 8], fill=VERDE_ESC)
        x += 56
    # barras de travamento das portas
    meio = (x0 + x1) // 2
    for bx in (meio - 26, meio + 12):
        d.rectangle([bx, y0, bx + 14, y1], fill=(190, 198, 202),
                    outline=BORDA, width=2)
        for hy in range(y0 + 60, y1 - 40, 130):
            d.rectangle([bx - 8, hy, bx + 22, hy + 12], fill=(140, 148, 152))


def desenhar_selo(d, cx, cy, r, escala=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREME,
              outline=VERMELHO, width=max(2, int(5 * escala)))
    d.ellipse([cx - r + 9, cy - r + 9, cx + r - 9, cy + r - 9],
              outline=VERMELHO, width=max(1, int(2 * escala)))
    d.text((cx, cy - 30 * escala), "SELO", font=fonte(int(22 * escala), True),
           fill=VERMELHO, anchor="mm")
    d.text((cx, cy - 4 * escala), "ADUANEIRO",
           font=fonte(int(19 * escala), True), fill=VERMELHO, anchor="mm")
    d.text((cx, cy + 24 * escala), "ARA 571 · LOCAL",
           font=fonte(int(14 * escala)), fill=VERMELHO, anchor="mm")


def desenhar_mapa(d, x0, y0, x1, y1, progresso=1.0):
    d.rectangle([x0, y0, x1, y1], fill=MAPA_FUNDO, outline=(15, 44, 42),
                width=4)
    w, h = x1 - x0, y1 - y0

    def p(fx, fy):
        return (x0 + fx * w, y0 + fy * h)

    continentes = [
        [(0.06, 0.22), (0.23, 0.14), (0.32, 0.22), (0.29, 0.38),
         (0.23, 0.42), (0.22, 0.55), (0.18, 0.47), (0.12, 0.45),
         (0.08, 0.36)],
        [(0.23, 0.56), (0.30, 0.55), (0.34, 0.67), (0.30, 0.89),
         (0.26, 0.94), (0.24, 0.75), (0.21, 0.64)],
        [(0.47, 0.19), (0.56, 0.14), (0.59, 0.23), (0.55, 0.30),
         (0.49, 0.28), (0.46, 0.25)],
        [(0.48, 0.34), (0.58, 0.33), (0.62, 0.47), (0.58, 0.70),
         (0.53, 0.77), (0.49, 0.59), (0.47, 0.45)],
        [(0.60, 0.16), (0.84, 0.11), (0.91, 0.23), (0.85, 0.38),
         (0.77, 0.36), (0.73, 0.48), (0.68, 0.38), (0.62, 0.33),
         (0.59, 0.25)],
        [(0.79, 0.64), (0.90, 0.61), (0.92, 0.75), (0.85, 0.83),
         (0.80, 0.77)],
    ]
    for poligono in continentes:
        d.polygon([p(fx, fy) for fx, fy in poligono], fill=CONTINENTE)
    # rota Shenzhen -> Santos (curva quadrática tracejada)
    a, c, b = p(0.81, 0.33), p(0.59, 0.02), p(0.32, 0.73)
    pontos = []
    for i in range(81):
        t = i / 80
        pontos.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0]
                       + t ** 2 * b[0],
                       (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1]
                       + t ** 2 * b[1]))
    for i in range(0, 80, 4):
        d.line([pontos[i], pontos[min(i + 2, 80)]], fill=AMARELO, width=3)
    # rota Santos -> Hamburgo
    a2, c2, b2 = p(0.32, 0.73), p(0.47, 0.30), p(0.52, 0.24)
    for i in range(0, 80, 4):
        t1, t2 = i / 80, min(i + 2, 80) / 80
        def q(t):
            return ((1 - t) ** 2 * a2[0] + 2 * (1 - t) * t * c2[0]
                    + t ** 2 * b2[0],
                    (1 - t) ** 2 * a2[1] + 2 * (1 - t) * t * c2[1]
                    + t ** 2 * b2[1])
        d.line([q(t1), q(t2)], fill=AMARELO, width=3)
    for (fx, fy), rotulo in [((0.81, 0.33), "Shenzhen"),
                             ((0.32, 0.73), "Santos"),
                             ((0.52, 0.24), "Hamburgo")]:
        cx, cy = p(fx, fy)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=LARANJA)
        if fx > 0.7:
            d.text((cx - 12, cy - 26), rotulo, font=fonte(17), fill=CREME,
                   anchor="ra")
        elif fx > 0.45:
            d.text((cx + 12, cy - 26), rotulo, font=fonte(17), fill=CREME)
        else:
            d.text((cx + 10, cy - 8), rotulo, font=fonte(17), fill=CREME)
    # navio na rota
    idx = min(80, int(progresso * 80))
    nx, ny = pontos[idx]
    d.ellipse([nx - 9, ny - 9, nx + 9, ny + 9], fill=(255, 243, 214),
              outline=LARANJA, width=3)


def print_png():
    img = Image.new("RGB", (1280, 800), FUNDO)
    d = ImageDraw.Draw(img)
    desenhar_conteiner(d, 40, 30, 1240, 770)
    d.text((76, 58), "ARA571 · 45G1 · MAX GROSS 30.480 KG",
           font=fonte(20), fill=CREME)
    d.text((76, 92), "COMÉRCIO EXTERIOR", font=fonte(44, True),
           fill=(255, 248, 231))
    d.text((76, 156), "Importação, exportação, câmbio e alfândega",
           font=fonte(24), fill=(255, 225, 168))
    desenhar_selo(d, 1105, 140, 86)
    # manifesto em papel
    d.rectangle([76, 210, 640, 700], fill=PAPEL, outline=(203, 189, 151),
                width=2)
    d.text((100, 232), "MANIFESTO DE EMBARQUES", font=fonte(24, True),
           fill=TINTA)
    linhas = [
        ("IMP-001  Shenzhen, CN → Santos, BR", "Em trânsito (57%)", 4,
         "landed US$ 13.000 → R$ 67.600,00 · unit. R$ 135,20"),
        ("EXP-002  Santos, BR → Hamburgo, DE", "Embarque (43%)", 3,
         "landed € 27.400 → R$ 153.440,00 · unit. R$ 76,72"),
        ("IMP-003  Xangai, CN → Paranaguá, BR", "Chegada (71%) · ATRASADO", 5,
         "landed US$ 9.000 → R$ 46.800,00 · unit. R$ 468,00"),
    ]
    y = 286
    for titulo, etapa, atual, valores in linhas:
        d.text((100, y), titulo, font=fonte(20, True), fill=TINTA)
        d.text((100, y + 32), etapa, font=fonte(19),
               fill=VERMELHO if "ATRASADO" in etapa else VERDE_ESC)
        for i in range(8):
            cor = VERDE if i < atual else (LARANJA if i == atual else (216, 201, 163))
            d.rectangle([100 + i * 62, y + 64, 100 + i * 62 + 54, y + 78],
                        fill=cor)
        d.text((100, y + 88), valores, font=fonte(18), fill=TINTA)
        y += 132
    d.text((100, 672), "Total landed registrado: R$ 267.840,00",
           font=fonte(21, True), fill=TINTA)
    # mapa-múndi
    desenhar_mapa(d, 680, 210, 1204, 520)
    d.rectangle([680, 544, 1204, 700], fill=(255, 243, 214),
                outline=VERMELHO, width=3)
    d.text((700, 562), "Não substitui despachante aduaneiro,",
           font=fonte(21, True), fill=(124, 39, 18))
    d.text((700, 594), "não classifica mercadoria nem calcula",
           font=fonte(21), fill=(124, 39, 18))
    d.text((700, 626), "tributos de importação.",
           font=fonte(21), fill=(124, 39, 18))
    d.text((700, 660), "127.0.0.1:5710 · 100% local",
           font=fonte(19), fill=TINTA)
    img.save(os.path.join(ASSETS, "print.png"))


def demo_gif():
    quadros = []
    for n in range(24):
        img = Image.new("RGB", (880, 520), FUNDO)
        d = ImageDraw.Draw(img)
        desenhar_conteiner(d, 24, 20, 856, 500)
        d.text((52, 42), "ARA 571 · COMÉRCIO EXTERIOR",
               font=fonte(30, True), fill=(255, 248, 231))
        desenhar_mapa(d, 52, 100, 560, 420, progresso=n / 23)
        # manifesto com valores surgindo
        d.rectangle([592, 100, 828, 420], fill=PAPEL,
                    outline=(203, 189, 151), width=2)
        d.text((612, 120), "IMP-001", font=fonte(24, True), fill=TINTA)
        itens = [("produto", "US$ 10.000"), ("frete", "US$ 1.800"),
                 ("seguro", "US$ 200"), ("taxas inform.", "US$ 1.000"),
                 ("câmbio inform.", "5,20")]
        visiveis = min(len(itens), 1 + n // 3)
        y = 162
        for nome, valor in itens[:visiveis]:
            d.text((612, y), nome, font=fonte(19), fill=TINTA)
            d.text((808, y), valor, font=fonte(19), fill=TINTA, anchor="ra")
            y += 34
        if n >= 15:
            d.line([612, y + 4, 808, y + 4], fill=TINTA, width=2)
            d.text((612, y + 16), "landed", font=fonte(20, True), fill=TINTA)
            d.text((612, y + 48), "R$ 67.600,00", font=fonte(26, True),
                   fill=VERDE_ESC)
            d.text((612, y + 86), "unitário R$ 135,20", font=fonte(19),
                   fill=TINTA)
        if n >= 18:  # carimbo do selo, crescendo até assentar
            escala = 0.7 + 0.3 * min(1.0, (n - 18) / 3)
            desenhar_selo(d, 760, 452, int(52 * escala), escala)
        d.text((52, 448), "não calcula tributos de importação",
               font=fonte(18), fill=(255, 225, 168))
        quadros.append(img)
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    print_png()
    demo_gif()
    print("assets gerados: print.png, demo.gif")
