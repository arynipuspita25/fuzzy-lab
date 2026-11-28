"""
membership.py
Menghitung derajat keanggotaan (Fuzzifikasi) variabel input:
1. Harga (Rp8.000 - Rp30.000)
2. Kebersihan (0 - 10)
3. Jarak (0 - 10 km)
"""

PRICE_RANGE = (8_000, 30_000)
CLEAN_RANGE = (0, 10)
DISTANCE_RANGE = (0, 10)


def validate_inputs(harga, kebersihan, jarak):
    if not (PRICE_RANGE[0] <= harga <= PRICE_RANGE[1]):
        raise ValueError(f"Harga harus berada di antara Rp{PRICE_RANGE[0]:,} dan Rp{PRICE_RANGE[1]:,}.")
    if not (CLEAN_RANGE[0] <= kebersihan <= CLEAN_RANGE[1]):
        raise ValueError(f"Kebersihan harus berada di antara {CLEAN_RANGE[0]} dan {CLEAN_RANGE[1]}.")
    if not (DISTANCE_RANGE[0] <= jarak <= DISTANCE_RANGE[1]):
        raise ValueError(f"Jarak harus berada di antara {DISTANCE_RANGE[0]} km dan {DISTANCE_RANGE[1]} km.")


def fuzzy_price(x):
    """
    Fungsi Keanggotaan Harga:
    - Murah: 1 jika x <= 12.000; (24.000 - x) / 12.000 jika 12.000 < x < 24.000; 0 jika x >= 24.000
    - Mahal: 0 jika x <= 12.000; (x - 12.000) / 12.000 jika 12.000 < x < 24.000; 1 jika x >= 24.000
    """
    if x <= 12_000:
        murah, mahal = 1.0, 0.0
    elif x >= 24_000:
        murah, mahal = 0.0, 1.0
    else:
        murah = (24_000 - x) / 12_000
        mahal = (x - 12_000) / 12_000
    return {"Murah": round(murah, 6), "Mahal": round(mahal, 6)}


def fuzzy_cleanliness(x):
    """
    Fungsi Keanggotaan Kebersihan:
    - Kotor: 1 jika x <= 3; (7 - x) / 4 jika 3 < x < 7; 0 jika x >= 7
    - Bersih: 0 jika x <= 3; (x - 3) / 4 jika 3 < x < 7; 1 jika x >= 7
    """
    if x <= 3:
        kotor, bersih = 1.0, 0.0
    elif x >= 7:
        kotor, bersih = 0.0, 1.0
    else:
        kotor = (7 - x) / 4
        bersih = (x - 3) / 4
    return {"Kotor": round(kotor, 6), "Bersih": round(bersih, 6)}


def fuzzy_distance(x):
    """
    Fungsi Keanggotaan Jarak:
    - Dekat: 1 jika x <= 1; (5 - x) / 4 jika 1 < x < 5; 0 jika x >= 5
    - Jauh: 0 jika x <= 1; (x - 1) / 4 jika 1 < x < 5; 1 jika x >= 5
    """
    if x <= 1:
        dekat, jauh = 1.0, 0.0
    elif x >= 5:
        dekat, jauh = 0.0, 1.0
    else:
        dekat = (5 - x) / 4
        jauh = (x - 1) / 4
    return {"Dekat": round(dekat, 6), "Jauh": round(jauh, 6)}


def get_all_memberships(harga, kebersihan, jarak):
    validate_inputs(harga, kebersihan, jarak)
    return {
        "harga": fuzzy_price(harga),
        "kebersihan": fuzzy_cleanliness(kebersihan),
        "jarak": fuzzy_distance(jarak),
    }
