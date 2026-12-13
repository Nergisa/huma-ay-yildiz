"""Ay-Yildiz rotasinin geometrisi (birim: metre)."""
import math

# Hilal = buyuk dis daire eksi saga kaydirilmis ic daire
DIS_MERKEZ = (0.0, 0.0)
DIS_YARICAP = 3.0
IC_MERKEZ = (0.75, 0.0)
IC_YARICAP = 2.4

# Yildiz
YILDIZ_MERKEZ = (3.4, 0.0)
YILDIZ_DIS_YARICAP = 1.5
# Duzgun 5 koseli yildizda ic koselerin yaricapi dis yaricapin ~0.382 katidir
YILDIZ_IC_YARICAP = YILDIZ_DIS_YARICAP * math.cos(math.radians(72)) / math.cos(math.radians(36))
YILDIZ_BASLANGIC_ACI = math.pi  # ilk uc sola (hilale) baksin


def _kesisim_noktalari():
    """Dis ve ic dairenin kesistigi iki nokta (hilalin uclari)."""
    (x1, y1), r1 = DIS_MERKEZ, DIS_YARICAP
    (x2, y2), r2 = IC_MERKEZ, IC_YARICAP
    d = math.hypot(x2 - x1, y2 - y1)
    a = (r1 ** 2 - r2 ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(r1 ** 2 - a ** 2)
    xm = x1 + a * (x2 - x1) / d
    ym = y1 + a * (y2 - y1) / d
    ust = (xm - h * (y2 - y1) / d, ym + h * (x2 - x1) / d)
    alt = (xm + h * (y2 - y1) / d, ym - h * (x2 - x1) / d)
    return ust, alt


def _yay(merkez, r, bas_aci, bit_aci, adim_derece):
    """Bir yay uzerinde esit aralikli noktalar."""
    toplam = bit_aci - bas_aci
    adim_sayisi = max(2, int(abs(math.degrees(toplam)) / adim_derece))
    return [
        (merkez[0] + r * math.cos(bas_aci + toplam * i / adim_sayisi),
         merkez[1] + r * math.sin(bas_aci + toplam * i / adim_sayisi))
        for i in range(adim_sayisi + 1)
    ]


def hilal_noktalari(adim_derece=6.0):
    """Ust uctan basla, dis yaydan sola dolas, ic yaydan geri don."""
    ust, alt = _kesisim_noktalari()
    dis_bas = math.atan2(ust[1] - DIS_MERKEZ[1], ust[0] - DIS_MERKEZ[0])
    dis_bit = 2 * math.pi - dis_bas
    dis_yay = _yay(DIS_MERKEZ, DIS_YARICAP, dis_bas, dis_bit, adim_derece)

    ic_bas = 2 * math.pi + math.atan2(alt[1] - IC_MERKEZ[1], alt[0] - IC_MERKEZ[0])
    ic_bit = math.atan2(ust[1] - IC_MERKEZ[1], ust[0] - IC_MERKEZ[0])
    ic_yay = _yay(IC_MERKEZ, IC_YARICAP, ic_bas, ic_bit, adim_derece)

    return dis_yay + ic_yay[1:]


def yildiz_noktalari():
    """Yildizin 10 kosesi + basa donus. uc_mu[i] True ise o nokta dis uctur."""
    noktalar, uc_mu = [], []
    for i in range(11):
        aci = YILDIZ_BASLANGIC_ACI + i * math.pi / 5
        r = YILDIZ_DIS_YARICAP if i % 2 == 0 else YILDIZ_IC_YARICAP
        noktalar.append((YILDIZ_MERKEZ[0] + r * math.cos(aci),
                         YILDIZ_MERKEZ[1] + r * math.sin(aci)))
        uc_mu.append(i % 2 == 0)
    return noktalar, uc_mu


def yol_uzunlugu(noktalar):
    return sum(math.dist(noktalar[i], noktalar[i + 1]) for i in range(len(noktalar) - 1))


def baslangic_pozu():
    """Gemi hilalin ust ucunda, dis yaya teget bakacak sekilde baslar."""
    ust, _ = _kesisim_noktalari()
    aci = math.atan2(ust[1], ust[0]) + math.pi / 2
    return ust[0], ust[1], aci