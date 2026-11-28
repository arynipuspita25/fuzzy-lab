import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client

client = Client()

print("Testing Django URLs and Views...")

# 1. Test Dashboard
r_dash = client.get('/')
print(f"GET / : Status {r_dash.status_code}")
assert r_dash.status_code == 200, f"Dashboard failed: {r_dash.status_code}"
assert "FuzzyCrispy" in r_dash.content.decode('utf-8')
print("  -> Dashboard loads and contains branding!")

# 2. Test Fuzzy Lab
r_lab = client.get('/fuzzy-lab/?harga=15000&kebersihan=8.5&jarak=2.0')
print(f"GET /fuzzy-lab/ : Status {r_lab.status_code}")
assert r_lab.status_code == 200, f"Fuzzy Lab failed: {r_lab.status_code}"
assert "Fuzzy Lab Tsukamoto" in r_lab.content.decode('utf-8')
print("  -> Fuzzy Lab loads with initial values!")

# 3. Test API Calculate Fuzzy
import json
r_api = client.post(
    '/api/calculate-fuzzy/',
    data=json.dumps({"harga": 18000, "kebersihan": 5.0, "jarak": 3.0}),
    content_type="application/json"
)
print(f"POST /api/calculate-fuzzy/ : Status {r_api.status_code}")
assert r_api.status_code == 200
api_data = r_api.json()
assert api_data["success"] is True
print(f"  -> API calculation returned: Skor={api_data['data']['skor']}, Kategori={api_data['data']['kategori']}")

# 4. Test Data Lab
r_data = client.get('/data-lab/')
print(f"GET /data-lab/ : Status {r_data.status_code}")
assert r_data.status_code == 200
content_data = r_data.content.decode('utf-8')
assert "Data Lab: Manajemen Master Kedai Ayam Crispy" in content_data
assert "Pilih Titik Lokasi Kedai" in content_data
assert "695a52f77d8e4aae914787388d2c0467" in content_data
assert "handleGeoapifyInput" in content_data
assert "addAutocompleteDropdown" in content_data
print("  -> Data Lab loads updated design, metrics ribbons, interactive maps, and Geoapify Autocomplete!")

# 5. Test Direct Fuzzy Lab Link with query params (from Data Lab table)
r_lab_param = client.get('/fuzzy-lab/?harga=14000&kebersihan=9.0&jarak=1.2&nama=Crispy+Jaya+Rasa')
print(f"GET /fuzzy-lab/?... : Status {r_lab_param.status_code}")
assert r_lab_param.status_code == 200
assert "Crispy Jaya Rasa" in r_lab_param.content.decode('utf-8')
print("  -> Fuzzy Lab successfully handles direct parameter transfer from Data Lab!")

# 6. Test Distance Validation (> 10 km rejection)
r_create_invalid = client.post('/kedai/create/', data={
    "nama": "Warung Terlalu Jauh",
    "harga": 15000,
    "kebersihan": 8.0,
    "jarak": 12.5,
    "deskripsi": "Kedai di luar radius 10 km."
}, follow=True)
print(f"POST /kedai/create/ (jarak=12.5 km) : Status {r_create_invalid.status_code}")
content_invalid = r_create_invalid.content.decode('utf-8')
assert "melebihi batas maksimal 10.0 km" in content_invalid
print("  -> Backend successfully rejected kedai with distance > 10 km!")

# 7. Test CRUD: Create Kedai Valid (jarak <= 10 km)
r_create = client.post('/kedai/create/', data={
    "nama": "Warung Test Otomatis",
    "harga": 16000,
    "kebersihan": 7.5,
    "jarak": 2.2,
    "deskripsi": "Kedai test dari automated verification."
}, follow=True)
print(f"POST /kedai/create/ (jarak=2.2 km) : Status {r_create.status_code}")
content_valid = r_create.content.decode('utf-8')
assert "berhasil ditambahkan" in content_valid
print("  -> Create valid kedai succeeded and saved to database!")

print("\nALL WEB & DJANGO TESTS PASSED SUCCESSFULLY!")
