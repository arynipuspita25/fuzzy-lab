"""
defuzzification.py
Defuzzifikasi metode Weighted Average (Rata-rata Terbobot):
Z = Σ(alpha_i * z_i) / Σ(alpha_i)

Kategori hasil:
0 - 39.99 : Kurang Direkomendasikan
40 - 69.99 : Cukup Direkomendasikan
70 - 100   : Sangat Direkomendasikan
"""


def interpret_score(score):
    if score < 40.0:
        return "Kurang Direkomendasikan"
    elif score < 70.0:
        return "Cukup Direkomendasikan"
    else:
        return "Sangat Direkomendasikan"


def calculate_defuzzification(rule_results):
    total_alpha = sum(r["alpha"] for r in rule_results)
    total_alpha_z = sum(r["alpha_z"] for r in rule_results)

    if total_alpha == 0:
        score = 0.0
    else:
        score = total_alpha_z / total_alpha

    score = round(score, 2)
    kategori = interpret_score(score)

    return {
        "total_alpha": round(total_alpha, 4),
        "total_alpha_z": round(total_alpha_z, 4),
        "score": score,
        "kategori": kategori,
        "rumus": "Z = Σ(α_i × z_i) / Σ(α_i)",
    }
