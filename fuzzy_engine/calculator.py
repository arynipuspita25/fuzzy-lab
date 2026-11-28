"""
calculator.py
Orkestrator fuzzy Tsukamoto utama yang memanggil membership, inference, dan defuzzification.
"""

from .membership import get_all_memberships
from .inference import evaluate_rules
from .defuzzification import calculate_defuzzification


def calculate_fuzzy_recommendation(harga, kebersihan, jarak):
    """
    Eksekusi penuh 4 langkah Tsukamoto.
    """
    harga = float(harga)
    kebersihan = float(kebersihan)
    jarak = float(jarak)

    memberships = get_all_memberships(harga, kebersihan, jarak)
    rule_results = evaluate_rules(memberships)
    defuzz_result = calculate_defuzzification(rule_results)

    return {
        "input": {
            "harga": harga,
            "kebersihan": kebersihan,
            "jarak": jarak,
        },
        "fuzzifikasi": memberships,
        "inferensi": rule_results,
        "defuzzifikasi": defuzz_result,
        "skor": defuzz_result["score"],
        "kategori": defuzz_result["kategori"],
    }
