import sys
import os

# Ensure current directory (web_fuzzy) is first in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuzzy_engine import calculate_fuzzy_recommendation

test_cases = [
    {
        "nama": "Kedai A",
        "harga": 15000,
        "kebersihan": 8,
        "jarak": 2,
        "expected_score": 58.33,
        "expected_cat": "Cukup Direkomendasikan",
    },
    {
        "nama": "Kedai B",
        "harga": 22000,
        "kebersihan": 6,
        "jarak": 6,
        "expected_score": 40.63,
        "expected_cat": "Cukup Direkomendasikan",
    },
    {
        "nama": "Kedai C",
        "harga": 27000,
        "kebersihan": 3,
        "jarak": 4,
        "expected_score": 37.50,
        "expected_cat": "Kurang Direkomendasikan",
    },
]

print("Running validation against Excel values...")
all_passed = True
for tc in test_cases:
    res = calculate_fuzzy_recommendation(tc["harga"], tc["kebersihan"], tc["jarak"])
    score = res["skor"]
    cat = res["kategori"]
    passed = abs(score - tc["expected_score"]) <= 0.01 and cat == tc["expected_cat"]
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {tc['nama']}: Got {score} ({cat}), Expected {tc['expected_score']} ({tc['expected_cat']})")
    if not passed:
        all_passed = False

if all_passed:
    print("ALL TESTS PASSED! Fuzzy engine matches Excel 100%.")
else:
    print("SOME TESTS FAILED.")
    sys.exit(1)
