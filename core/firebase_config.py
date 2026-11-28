"""
firebase_config.py
Konfigurasi integrasi Firebase Firestore dengan Firebase Admin SDK.
Jika kredensial service account (firebase_credentials.json) tersedia,
akan terhubung langsung ke Google Cloud Firestore.
Jika belum dikonfigurasi, modul ini secara cerdas menyediakan LocalFirestoreFallback
sehingga aplikasi tetap dapat beroperasi (CRUD kedai & riwayat) tanpa terputus.
"""

import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from django.conf import settings

CREDENTIALS_PATH = os.environ.get(
    'FIREBASE_CREDENTIALS',
    str(settings.BASE_DIR / 'firebase_credentials.json')
)

db = None
firebase_is_active = False

try:
    import firebase_admin
    from firebase_admin import credentials, firestore

    if os.path.exists(CREDENTIALS_PATH):
        if not firebase_admin._apps:
            cred = credentials.Certificate(CREDENTIALS_PATH)
            firebase_admin.initialize_app(cred)
        _db_client = firestore.client()

        # Test koneksi dengan query ringan untuk memastikan Firestore API aktif
        try:
            _test = _db_client.collection('_health_check').limit(1).get()
            db = _db_client
            firebase_is_active = True
            print("[Firebase] Berhasil terhubung ke Firebase Firestore resmi.")
        except Exception as conn_err:
            print(f"[Firebase] Koneksi ke Firestore gagal ({conn_err}). Menggunakan Local Firestore Fallback.")
    else:
        print(f"[Firebase] File kredensial '{CREDENTIALS_PATH}' tidak ditemukan. Menggunakan Local Firestore Fallback.")
except Exception as e:
    print(f"[Firebase] Inisialisasi Firebase Admin SDK dilewati ({e}). Menggunakan Local Firestore Fallback.")


class LocalDocumentSnapshot:
    def __init__(self, doc_id, data):
        self.id = doc_id
        self._data = data

    def to_dict(self):
        return dict(self._data)


class LocalCollectionReference:
    def __init__(self, collection_name, storage):
        self.name = collection_name
        self.storage = storage

    def stream(self):
        docs = self.storage.get_all(self.name)
        for doc_id, data in docs.items():
            yield LocalDocumentSnapshot(doc_id, data)

    def add(self, data):
        doc_id = str(uuid.uuid4())
        data_copy = dict(data)
        if 'created_at' not in data_copy:
            data_copy['created_at'] = datetime.now().isoformat()
        self.storage.set(self.name, doc_id, data_copy)
        return None, LocalDocumentSnapshot(doc_id, data_copy)

    def document(self, doc_id):
        return LocalDocumentReference(self.name, doc_id, self.storage)


class LocalDocumentReference:
    def __init__(self, collection_name, doc_id, storage):
        self.collection_name = collection_name
        self.id = doc_id
        self.storage = storage

    def get(self):
        data = self.storage.get(self.collection_name, self.id)
        if data is None:
            return LocalDocumentSnapshot(self.id, {})
        return LocalDocumentSnapshot(self.id, data)

    def update(self, updates):
        data = self.storage.get(self.collection_name, self.id)
        if data is not None:
            data.update(updates)
            self.storage.set(self.collection_name, self.id, data)

    def delete(self):
        self.storage.delete(self.collection_name, self.id)


class LocalFirestoreStorage:
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.data = self._load()
        self._seed_default_if_empty()

    def _load(self):
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {"kedai": {}, "riwayat_perhitungan": {}}
        return {"kedai": {}, "riwayat_perhitungan": {}}

    def _save(self):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _seed_default_if_empty(self):
        if not self.data.get("kedai"):
            defaults = [
                {
                    "nama": "Ayam Crispy Renyah Berkah",
                    "harga": 14000.0,
                    "kebersihan": 8.5,
                    "jarak": 1.5,
                    "deskripsi": "Ayam renyah golden crispy bumbu meresap sampai tulang, sambal bawang pedas nikmat.",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "nama": "Warung Crispy Juara Kampus",
                    "harga": 12000.0,
                    "kebersihan": 8.0,
                    "jarak": 0.8,
                    "deskripsi": "Menu andalan anak kos porsi jumbo, saus keju lumer dan sambal matah segar.",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "nama": "Crispy Corner Family Resto",
                    "harga": 22000.0,
                    "kebersihan": 9.2,
                    "jarak": 4.5,
                    "deskripsi": "Restoran keluarga bersih dan nyaman, kulit ayam ekstra renyah premium.",
                    "created_at": datetime.now().isoformat()
                },
                {
                    "nama": "Kedai Ayam Mampir Dulu",
                    "harga": 26000.0,
                    "kebersihan": 4.0,
                    "jarak": 5.5,
                    "deskripsi": "Kedai pinggir jalan raya, porsi standar.",
                    "created_at": datetime.now().isoformat()
                }
            ]
            for item in defaults:
                doc_id = str(uuid.uuid4())
                self.data.setdefault("kedai", {})[doc_id] = item
            self._save()

    def get_all(self, collection_name):
        return dict(self.data.get(collection_name, {}))

    def get(self, collection_name, doc_id):
        return self.data.get(collection_name, {}).get(doc_id)

    def set(self, collection_name, doc_id, data):
        self.data.setdefault(collection_name, {})[doc_id] = data
        self._save()

    def delete(self, collection_name, doc_id):
        if doc_id in self.data.get(collection_name, {}):
            del self.data[collection_name][doc_id]
            self._save()

    def collection(self, collection_name):
        return LocalCollectionReference(collection_name, self)


if db is None:
    db = LocalFirestoreStorage(settings.BASE_DIR / 'data' / 'local_firestore_db.json')


def get_db():
    return db


def is_firebase_active():
    return firebase_is_active
