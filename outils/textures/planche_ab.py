from PIL import Image, ImageDraw


def planche_ab(faits, prefixe, colonnes=3, larg_case=520, par_page=30):
    noms = sorted(faits)
    for p in range(0, len(noms), par_page):
        lot = noms[p:p + par_page]; cases = []
        for n in lot:
            a, b = faits[n]
            z = max(1, min(3, (larg_case // 2 - 10) // a.width, 200 // a.height))
            if a.width * z > larg_case // 2 - 10:
                f = (larg_case // 2 - 10) / a.width
                ta = (int(a.width * f), max(1, int(a.height * f)))
            else:
                ta = (a.width * z, a.height * z)
            cases.append((n, a.resize(ta, Image.NEAREST), b.resize(ta, Image.NEAREST)))
        lignes = [cases[i:i + colonnes] for i in range(0, len(cases), colonnes)]
        H = sum(max(c[1].height for c in l) + 16 for l in lignes)
        P = Image.new('RGBA', (larg_case * colonnes, H), (255, 0, 255, 255)); D = ImageDraw.Draw(P); y = 0
        for l in lignes:
            h = max(c[1].height for c in l)
            for k, (n, a, b) in enumerate(l):
                x = k * larg_case
                D.text((x + 2, y), n, fill=(255, 255, 0))
                for dx, im in ((0, a), (larg_case // 2, b)):
                    bg = Image.new('RGBA', im.size, (50, 50, 50, 255)); bg.alpha_composite(im); P.paste(bg, (x + dx, y + 12))
            y += h + 16
        P.convert('RGB').save(f'{prefixe}_{p // par_page:02d}.png')
