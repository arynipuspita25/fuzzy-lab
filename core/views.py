import json
from datetime import datetime
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages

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
        'recommended_shops': recommended_shops,
        'recent_history': recent_history,
        'firebase_active': is_firebase_active(),
    }
    return render(request, 'dashboard.html', context)


def fuzzy_lab_view(request):
    """
    Halaman Fuzzy Lab:
    - Menerima parameter GET (harga, kebersihan, jarak, nama)
    - Menampilkan simulasi Tsukamoto, kurva keanggotaan, 8 rule, & defuzzifikasi
    """
    raw_shops = get_all_shops_from_db()

    # Default values atau nilai dari query params
    default_harga = float(request.GET.get('harga', 15000))
    default_kebersihan = float(request.GET.get('kebersihan', 8.5))
    default_jarak = float(request.GET.get('jarak', 2.0))
    nama_kedai = request.GET.get('nama', '')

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
        harga = float(data.get('harga', 15000))
        kebersihan = float(data.get('kebersihan', 8))
        jarak = float(data.get('jarak', 2))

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
    """Halaman Data Lab: Master CRUD kedai."""
    query = request.GET.get('q', '').strip().lower()
    sort_by = request.GET.get('sort', 'terbaru')

    raw_shops = get_all_shops_from_db()

    # Filter pencarian nama
    if query:
        raw_shops = [s for s in raw_shops if query in s.get('nama', '').lower() or query in s.get('deskripsi', '').lower()]

    # Sorting
    if sort_by == 'nama_asc':
        raw_shops.sort(key=lambda x: x.get('nama', '').lower())
    elif sort_by == 'harga_termurah':
        raw_shops.sort(key=lambda x: float(x.get('harga', 0)))
    elif sort_by == 'harga_termahal':
        raw_shops.sort(key=lambda x: float(x.get('harga', 0)), reverse=True)
    elif sort_by == 'kebersihan_tertinggi':
        raw_shops.sort(key=lambda x: float(x.get('kebersihan', 0)), reverse=True)
    elif sort_by == 'jarak_terdekat':
        raw_shops.sort(key=lambda x: float(x.get('jarak', 0)))
    else:
        # Default terbaru
        raw_shops.sort(key=lambda x: x.get('created_at', ''), reverse=True)

    context = {
        'shops': raw_shops,
        'query': query,
        'sort_by': sort_by,
        'total_kedai': len(raw_shops),
        'firebase_active': is_firebase_active(),
    }
    return render(request, 'data_lab.html', context)


@require_http_methods(["POST"])
def kedai_create_view(request):
    """Tambah kedai baru ke database."""
    try:
        nama = request.POST.get('nama', '').strip()
        harga = float(request.POST.get('harga', 0))
        kebersihan = float(request.POST.get('kebersihan', 0))
        jarak = float(request.POST.get('jarak', 0))
        deskripsi = request.POST.get('deskripsi', '').strip()

        if not nama:
            messages.error(request, "Nama kedai tidak boleh kosong.")
            return redirect('data_lab')

        db = get_db()
        db.collection('kedai').add({
            'nama': nama,
            'harga': harga,
            'kebersihan': kebersihan,
            'jarak': jarak,
            'deskripsi': deskripsi,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        })
        messages.success(request, f"Kedai '{nama}' berhasil ditambahkan ke Firebase!")
    except Exception as e:
        messages.error(request, f"Gagal menambahkan kedai: {e}")

    return redirect('data_lab')


@require_http_methods(["POST"])
def kedai_update_view(request, doc_id):
    """Update data kedai."""
    try:
        nama = request.POST.get('nama', '').strip()
        harga = float(request.POST.get('harga', 0))
        kebersihan = float(request.POST.get('kebersihan', 0))
        jarak = float(request.POST.get('jarak', 0))
        deskripsi = request.POST.get('deskripsi', '').strip()

        db = get_db()
        db.collection('kedai').document(doc_id).update({
            'nama': nama,
            'harga': harga,
            'kebersihan': kebersihan,
            'jarak': jarak,
            'deskripsi': deskripsi,
        })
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
