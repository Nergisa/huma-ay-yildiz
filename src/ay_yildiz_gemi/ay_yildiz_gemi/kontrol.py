"""Iki node'un ortak kullandigi 'noktaya git' kontrolcusu."""
import math

MAKS_DOGRUSAL = 0.6     # m/s
MAKS_ACISAL = 1.2       # rad/s
KP_ACI = 2.0            # aci hatasini ne kadar sert duzeltelim
VARIS_TOLERANSI = 0.15  # m: bu kadar yaklasinca "vardik" say
DONUS_ESIGI = 0.15      # rad (~9 derece): bundan buyuk hatada yerinde don


def yaw_hesapla(q):
    """Quaternion -> yaw (geminin burnunun baktigi aci, radyan)."""
    siny = 2.0 * (q.w * q.z + q.x * q.y)
    cosy = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny, cosy)


def aci_normalize(a):
    """Aciyi -pi..pi araligina getirir (350 derece donmek yerine -10 derece don)."""
    return math.atan2(math.sin(a), math.cos(a))


def hiz_hesapla(x, y, yaw, hedef):
    """Hedefe gitmek icin (dogrusal, acisal, hedefe_mesafe) dondurur."""
    dx, dy = hedef[0] - x, hedef[1] - y
    mesafe = math.hypot(dx, dy)
    hata = aci_normalize(math.atan2(dy, dx) - yaw)
    acisal = max(-MAKS_ACISAL, min(MAKS_ACISAL, KP_ACI * hata))
    if abs(hata) > DONUS_ESIGI:
        dogrusal = 0.0  # keskin kose: once yerinde don
    else:
        dogrusal = MAKS_DOGRUSAL * math.cos(hata) ** 3
    dogrusal = min(dogrusal, 1.5 * mesafe)  # hedefe yaklasinca yavasla
    return dogrusal, acisal, mesafe