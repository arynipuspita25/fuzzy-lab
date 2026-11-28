"""
inference.py
Mengevaluasi 8 Rule Base menggunakan operator MIN untuk Fuzzy Tsukamoto:
R1: IF Murah AND Bersih AND Dekat THEN Direkomendasikan
R2: IF Murah AND Bersih AND Jauh  THEN Direkomendasikan
R3: IF Murah AND Kotor  AND Dekat THEN Direkomendasikan
R4: IF Murah AND Kotor  AND Jauh  THEN Tidak Direkomendasikan
R5: IF Mahal AND Bersih AND Dekat THEN Direkomendasikan
R6: IF Mahal AND Bersih AND Jauh  THEN Tidak Direkomendasikan
R7: IF Mahal AND Kotor  AND Dekat THEN Tidak Direkomendasikan
R8: IF Mahal AND Kotor  AND Jauh  THEN Tidak Direkomendasikan
"""

RULES = [
    ("R1", "Murah", "Bersih", "Dekat", "Direkomendasikan"),
    ("R2", "Murah", "Bersih", "Jauh", "Direkomendasikan"),
    ("R3", "Murah", "Kotor", "Dekat", "Direkomendasikan"),
    ("R4", "Murah", "Kotor", "Jauh", "Tidak Direkomendasikan"),
    ("R5", "Mahal", "Bersih", "Dekat", "Direkomendasikan"),
    ("R6", "Mahal", "Bersih", "Jauh", "Tidak Direkomendasikan"),
    ("R7", "Mahal", "Kotor", "Dekat", "Tidak Direkomendasikan"),
    ("R8", "Mahal", "Kotor", "Jauh", "Tidak Direkomendasikan"),
]


def evaluate_rules(memberships):
    """
    Evaluasi ke-8 aturan:
    alpha = min(mu_harga, mu_kebersihan, mu_jarak)
    z:
    - Direkomendasikan: z = 100 * alpha
    - Tidak Direkomendasikan: z = 100 * (1 - alpha)
    """
    results = []
    for rule_id, h, k, j, konsekuen in RULES:
        mu_h = memberships["harga"][h]
        mu_k = memberships["kebersihan"][k]
        mu_j = memberships["jarak"][j]

        alpha = min(mu_h, mu_k, mu_j)

        if konsekuen == "Direkomendasikan":
            z = 100.0 * alpha
        else:
            z = 100.0 * (1.0 - alpha)

        alpha_z = alpha * z

        results.append({
            "rule": rule_id,
            "kondisi": f"Harga {h} AND Kebersihan {k} AND Jarak {j}",
            "harga_set": h,
            "kebersihan_set": k,
            "jarak_set": j,
            "mu_harga": mu_h,
            "mu_kebersihan": mu_k,
            "mu_jarak": mu_j,
            "alpha": round(alpha, 6),
            "konsekuen": konsekuen,
            "rumus_z": "z = 100 × α" if konsekuen == "Direkomendasikan" else "z = 100 × (1 - α)",
            "z": round(z, 6),
            "alpha_z": round(alpha_z, 6),
            "is_active": alpha > 0,
        })

    return results
