import json
from datetime import datetime
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.conf import settings

from fuzzy_engine import calculate_fuzzy_recommendation
from .firebase_config import get_db, is_firebase_active


def get_all_shops_from_db():
    """Mengambil semua kedai dari Firestore / local fallback."""
    db = get_db()
    docs = db.collection('kedai').stream()
    shops = []
    for doc in docs:
        item = doc.to_dict()
        item['id'] = doc.id
        shops.append(item)
    return shops


FALLBACK_ADDRESSES = [
    "Jl. Kaliurang KM 5, Sleman",
    "Jl. Gejayan No. 42, Sleman",
    "Jl. Selokan Mataram, Depok",
    "Jl. Palagan Tentara Pelajar, Sleman",
    "Jl. Moses Gatotkaca, Sleman",
    "Jl. Affandi Gejayan, Sleman",
    "Jl. Seturan Raya No. 18, Depok",
    "Jl. Babarsari No. 9, Sleman",
]

CARD_IMAGES = [
    "/static/img/card_1.jpg",
    "/static/img/card_2.jpg",
    "/static/img/card_3.jpg",
    "/static/img/card_4.jpg",
    "/static/img/card_5.jpg",
    "/static/img/card_6.jpg",
]


def get_label_harga(h):
    if h <= 13000:
        return "Sangat Murah"
    elif h <= 16000:
        return "Murah"
    elif h <= 20000:
        return "Sedang"
    else:
        return "Premium"


def get_label_kebersihan(k):
    if k >= 8.8:
        return "Sangat Bersih"
    elif k >= 7.5:
        return "Bersih"
    else:
        return "Cukup"


def get_label_jarak(j):
    if j <= 1.0:
        return "Sangat Dekat"
    elif j <= 2.5:
        return "Dekat"
    elif j <= 4.0:
        return "Sedang"
    else:
        return "Jauh"


def dashboard_view(request):
    """
    Halaman Dashboard:
    - Statistik KPI (Total kedai, rata-rata skor, kedai peringkat #1)
    - Rekomendasi Kedai: HANYA menampilkan kedai yang Cukup (40-69.99) dan Sangat Direkomendasikan (>=70)
    - Kedai dengan skor < 40 (Kurang Direkomendasikan) otomatis disaring/disembunyikan
    - Riwayat perhitungan terbaru (yang layak)
    """
    raw_shops = get_all_shops_from_db()
    evaluated_shops = []
    total_score = 0.0

    for s in raw_shops:
        try:
            h = float(s.get('harga', 15000))
            k = float(s.get('kebersihan', 8))
            j = float(s.get('jarak', 2))
            res = calculate_fuzzy_recommendation(h, k, j)
            score = res['skor']
            kat = res['kategori']
            total_score += score

            evaluated_shops.append({
                **s,
                'skor': score,
                'kategori': kat,
                'detail_fuzzy': res,
            })
        except Exception:
            continue

    # Urutkan dari skor tertinggi
    evaluated_shops.sort(key=lambda x: x['skor'], reverse=True)

    # Filter: HANYA yang Cukup atau Sangat Direkomendasikan (skor >= 40)
    recommended_shops = [s for s in evaluated_shops if s['skor'] >= 40.0]

    # Statistik KPI
    total_kedai = len(evaluated_shops)
    avg_score = round(total_score / total_kedai, 1) if total_kedai > 0 else 0.0
    top_kedai = recommended_shops[0] if recommended_shops else None
    count_sangat = sum(1 for s in evaluated_shops if s['skor'] >= 70.0)
    count_cukup = sum(1 for s in evaluated_shops if 40.0 <= s['skor'] < 70.0)
    count_kurang = sum(1 for s in evaluated_shops if s['skor'] < 40.0)

    # Lengkapi metadata kartu kedai
    for idx, s in enumerate(recommended_shops):
        s['rank'] = idx + 1
        s['status_code'] = 'sangat' if s['skor'] >= 70.0 else 'cukup'
        s['label_harga'] = get_label_harga(s.get('harga', 15000))
        s['label_kebersihan'] = get_label_kebersihan(s.get('kebersihan', 8))
        s['label_jarak'] = get_label_jarak(s.get('jarak', 2))
        s['alamat'] = s.get('alamat') or FALLBACK_ADDRESSES[idx % len(FALLBACK_ADDRESSES)]
        s['image_url'] = s.get('foto') or CARD_IMAGES[idx % len(CARD_IMAGES)]

    # Ambil riwayat perhitungan terbaru dari Firestore
    db = get_db()
    history_docs = db.collection('riwayat_perhitungan').stream()
    history_list = []
    for doc in history_docs:
        h_data = doc.to_dict()
        h_data['id'] = doc.id
        # Hanya tampilkan riwayat yang layak di dashboard
        if h_data.get('skor', 0) >= 40.0:
            history_list.append(h_data)

    history_list.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    recent_history = history_list[:5]

    context = {
        'total_kedai': total_kedai,
        'avg_score': avg_score,
        'top_kedai': top_kedai,
        'count_sangat': count_sangat,
        'count_cukup': count_cukup,
        'count_kurang': count_kurang,
        'recommended_shops': recommended_shops,
        'recent_history': recent_history,
        'firebase_active': is_firebase_active(),
    }
    return render(request, 'dashboard.html', context)


def safe_float(val, default):
    """Mengubah input string menjadi float secara aman dengan toleransi koma dan simbol."""
    try:
        if val is None or str(val).strip() == '':
            return default
        cleaned = str(val).replace('Rp', '').replace(' ', '').replace(',', '.').strip()
        return float(cleaned)
    except (ValueError, TypeError):
        return default


def get_initials(nama):
    """Menghasilkan 2 huruf inisial untuk avatar kedai."""
    words = [w for w in str(nama).strip().split() if w]
    if len(words) >= 2:
        return (words[0][0] + words[1][0]).upper()
    elif len(words) == 1 and len(words[0]) >= 2:
        return words[0][:2].upper()
    elif len(words) == 1:
        return words[0][0].upper()
    return "KD"


def fuzzy_lab_view(request):
    """
    Halaman Fuzzy Lab:
    - Menerima parameter GET (harga, kebersihan, jarak, nama)
    - Menampilkan simulasi Tsukamoto, kurva keanggotaan, 8 rule, & defuzzifikasi
    """
    raw_shops = get_all_shops_from_db()

    # Default values atau nilai dari query params dengan parsing aman
    default_harga = safe_float(request.GET.get('harga'), 15000.0)
    default_kebersihan = safe_float(request.GET.get('kebersihan'), 8.5)
    default_jarak = safe_float(request.GET.get('jarak'), 2.0)
    nama_kedai = request.GET.get('nama', '').strip()

    initial_result = None
    try:
        initial_result = calculate_fuzzy_recommendation(default_harga, default_kebersihan, default_jarak)
    except Exception as e:
        messages.error(request, f"Error perhitungan fuzzy: {e}")

    context = {
        'shops': raw_shops,
        'default_harga': int(default_harga),
        'default_kebersihan': default_kebersihan,
        'default_jarak': default_jarak,
        'nama_kedai': nama_kedai,
        'initial_result': initial_result,
        'initial_result_json': json.dumps(initial_result) if initial_result else '{}',
        'firebase_active': is_firebase_active(),
    }
    return render(request, 'fuzzy_lab.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def api_calculate_fuzzy(request):
    """Endpoint AJAX untuk menghitung fuzzy secara real-time saat slider digeser."""
    try:
        data = json.loads(request.body)
        harga = safe_float(data.get('harga'), 15000.0)
        kebersihan = safe_float(data.get('kebersihan'), 8.0)
        jarak = safe_float(data.get('jarak'), 2.0)

        result = calculate_fuzzy_recommendation(harga, kebersihan, jarak)
        return JsonResponse({'success': True, 'data': result})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def api_save_history(request):
    """Simpan hasil perhitungan ke collection riwayat_perhitungan Firestore."""
    try:
        data = json.loads(request.body)
        db = get_db()
        payload = {
            'nama': data.get('nama', 'Simulasi Mandiri'),
            'input': data.get('input', {}),
            'fuzzifikasi': data.get('fuzzifikasi', {}),
            'inferensi': data.get('inferensi', []),
            'defuzzifikasi': data.get('defuzzifikasi', {}),
            'skor': float(data.get('skor', 0)),
            'kategori': data.get('kategori', ''),
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
        db.collection('riwayat_perhitungan').add(payload)
        return JsonResponse({'success': True, 'message': 'Hasil perhitungan berhasil disimpan ke Firebase!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def data_lab_view(request):
    """Halaman Data Lab: Master CRUD kedai dengan metrik KPI & inferensi Tsukamoto."""
    query = request.GET.get('q', '').strip().lower()
    sort_by = request.GET.get('sort', 'terbaru')
    filter_cat = request.GET.get('category', 'all').strip().lower()

    raw_shops = get_all_shops_from_db()

    # Evaluasi setiap kedai menggunakan inferensi Fuzzy Tsukamoto
    evaluated_shops = []
    total_harga = 0.0
    total_kebersihan = 0.0

    for idx, s in enumerate(raw_shops):
        try:
            h = safe_float(s.get('harga'), 15000.0)
            k = safe_float(s.get('kebersihan'), 8.0)
            j = safe_float(s.get('jarak'), 2.0)
            res = calculate_fuzzy_recommendation(h, k, j)
            skor = round(res['skor'], 1)
            kat = res['kategori']
        except Exception:
            skor = 50.0
            kat = "Cukup Direkomendasikan"

        if skor >= 70.0:
            kat_code = 'sangat'
        elif skor >= 40.0:
            kat_code = 'cukup'
        else:
            kat_code = 'kurang'

        # Initial dan short ID
        nama_str = s.get('nama', 'Kedai')
        initials = get_initials(nama_str)
        raw_id = str(s.get('id', ''))
        short_id = raw_id[-4:].upper() if len(raw_id) >= 4 else f"{idx+1:04d}"
        display_id = f"KDI-FS-{short_id}"

        total_harga += h
        total_kebersihan += k

        evaluated_shops.append({
            **s,
            'harga': h,
            'kebersihan': k,
            'jarak': j,
            'skor': skor,
            'kategori': kat,
            'kat_code': kat_code,
            'initials': initials,
            'display_id': display_id,
            'kebersihan_pct': min(100, max(0, int(k * 10))),
        })

    # Hitung KPI Stats
    total_kedai = len(evaluated_shops)
    count_sangat = sum(1 for s in evaluated_shops if s['kat_code'] == 'sangat')
    count_cukup = sum(1 for s in evaluated_shops if s['kat_code'] == 'cukup')
    count_kurang = sum(1 for s in evaluated_shops if s['kat_code'] == 'kurang')
    avg_harga = int(round(total_harga / total_kedai)) if total_kedai > 0 else 0
    avg_kebersihan = round(total_kebersihan / total_kedai, 1) if total_kedai > 0 else 0.0

    # Filter pencarian
    filtered_shops = evaluated_shops
    if query:
        filtered_shops = [
            s for s in filtered_shops
            if query in s.get('nama', '').lower()
            or query in s.get('deskripsi', '').lower()
            or query in s.get('alamat', '').lower()
        ]

    # Filter kategori (jika dipicu via server query)
    if filter_cat in ['sangat', 'cukup', 'kurang']:
        filtered_shops = [s for s in filtered_shops if s['kat_code'] == filter_cat]

    # Sorting
    if sort_by == 'nama_asc':
        filtered_shops.sort(key=lambda x: x.get('nama', '').lower())
    elif sort_by == 'skor_tinggi':
        filtered_shops.sort(key=lambda x: x['skor'], reverse=True)
    elif sort_by == 'harga_termurah':
        filtered_shops.sort(key=lambda x: x['harga'])
    elif sort_by == 'harga_termahal':
        filtered_shops.sort(key=lambda x: x['harga'], reverse=True)
    elif sort_by == 'kebersihan_tertinggi':
        filtered_shops.sort(key=lambda x: x['kebersihan'], reverse=True)
    elif sort_by == 'jarak_terdekat':
        filtered_shops.sort(key=lambda x: x['jarak'])
    else:
        # Default terbaru
        filtered_shops.sort(key=lambda x: x.get('created_at', ''), reverse=True)

    context = {
        'shops': filtered_shops,
        'all_shops_count': total_kedai,
        'count_sangat': count_sangat,
        'count_cukup': count_cukup,
        'count_kurang': count_kurang,
        'avg_harga': avg_harga,
        'avg_kebersihan': avg_kebersihan,
        'query': query,
        'sort_by': sort_by,
        'filter_cat': filter_cat,
        'firebase_active': is_firebase_active(),
        'geoapify_api_key': getattr(settings, 'GEOAPIFY_API_KEY', '695a52f77d8e4aae914787388d2c0467'),
    }
    return render(request, 'data_lab.html', context)


@require_http_methods(["POST"])
def kedai_create_view(request):
    """Tambah kedai baru ke database dengan validasi batas jarak maksimal 10 km."""
    try:
        nama = request.POST.get('nama', '').strip()
        harga = safe_float(request.POST.get('harga'), 0.0)
        kebersihan = safe_float(request.POST.get('kebersihan'), 0.0)
        jarak = safe_float(request.POST.get('jarak'), 0.0)
        deskripsi = request.POST.get('deskripsi', '').strip()
        alamat = request.POST.get('alamat', '').strip()
        lat = safe_float(request.POST.get('lat'), None)
        lng = safe_float(request.POST.get('lng'), None)

        if not nama:
            messages.error(request, "Nama kedai tidak boleh kosong.")
            return redirect('data_lab')

        # Validasi batas jarak maksimal 10 km untuk sistem SPK
        if jarak > 10.0:
            messages.error(
                request,
                f"Penyimpanan ditolak: Jarak ({jarak} km) melebihi batas maksimal 10.0 km sistem SPK. Kedai berada di luar jangkauan layanan."
            )
            return redirect('data_lab')

        if jarak < 0.0:
            messages.error(request, "Jarak tidak boleh bernilai negatif.")
            return redirect('data_lab')

        payload = {
            'nama': nama,
            'harga': harga,
            'kebersihan': kebersihan,
            'jarak': jarak,
            'deskripsi': deskripsi,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
        if alamat:
            payload['alamat'] = alamat
        if lat is not None and lng is not None:
            payload['lat'] = lat
            payload['lng'] = lng

        db = get_db()
        db.collection('kedai').add(payload)
        messages.success(request, f"Kedai '{nama}' berhasil ditambahkan ke database!")
    except Exception as e:
        messages.error(request, f"Gagal menambahkan kedai: {e}")

    return redirect('data_lab')


@require_http_methods(["POST"])
def kedai_update_view(request, doc_id):
    """Update data kedai dengan validasi batas jarak maksimal 10 km."""
    try:
        nama = request.POST.get('nama', '').strip()
        harga = safe_float(request.POST.get('harga'), 0.0)
        kebersihan = safe_float(request.POST.get('kebersihan'), 0.0)
        jarak = safe_float(request.POST.get('jarak'), 0.0)
        deskripsi = request.POST.get('deskripsi', '').strip()
        alamat = request.POST.get('alamat', '').strip()
        lat = safe_float(request.POST.get('lat'), None)
        lng = safe_float(request.POST.get('lng'), None)

        if not nama:
            messages.error(request, "Nama kedai tidak boleh kosong.")
            return redirect('data_lab')

        # Validasi batas jarak maksimal 10 km untuk sistem SPK
        if jarak > 10.0:
            messages.error(
                request,
                f"Pembaruan ditolak: Jarak ({jarak} km) melebihi batas maksimal 10.0 km sistem SPK."
            )
            return redirect('data_lab')

        if jarak < 0.0:
            messages.error(request, "Jarak tidak boleh bernilai negatif.")
            return redirect('data_lab')

        updates = {
            'nama': nama,
            'harga': harga,
            'kebersihan': kebersihan,
            'jarak': jarak,
            'deskripsi': deskripsi,
        }
        if alamat:
            updates['alamat'] = alamat
        if lat is not None and lng is not None:
            updates['lat'] = lat
            updates['lng'] = lng

        db = get_db()
        db.collection('kedai').document(doc_id).update(updates)
        messages.success(request, f"Data kedai '{nama}' berhasil diperbarui!")
    except Exception as e:
        messages.error(request, f"Gagal mengupdate kedai: {e}")

    return redirect('data_lab')


@require_http_methods(["POST"])
def kedai_delete_view(request, doc_id):
    """Hapus data kedai."""
    try:
        db = get_db()
        db.collection('kedai').document(doc_id).delete()
        messages.success(request, "Kedai berhasil dihapus dari Firebase!")
    except Exception as e:
        messages.error(request, f"Gagal menghapus kedai: {e}")

    return redirect('data_lab')
