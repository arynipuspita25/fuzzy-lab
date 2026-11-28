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
assert "Data Lab Kedai" in r_data.content.decode('utf-8')
print("  -> Data Lab loads shop table and CRUD modals!")

# 5. Test CRUD: Create Kedai
r_create = client.post('/kedai/create/', data={
    "nama": "Warung Test Otomatis",
    "harga": 16000,
    "kebersihan": 7.5,
    "jarak": 2.2,
    "deskripsi": "Kedai test dari automated verification."
})
print(f"POST /kedai/create/ : Status {r_create.status_code}")
assert r_create.status_code == 302
print("  -> Create kedai succeeded (redirected to data_lab)!")

print("\nALL WEB & DJANGO TESTS PASSED SUCCESSFULLY!")
