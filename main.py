import json
import math
import os
import uuid
from datetime import datetime, timezone

# Data awal kosong/default
data = {
    "selected_wallet": None,
    "wallets": {}
}

DATA_FILE = "data.json"

# Tuple data tetap untuk pilihan kategori pengeluaran: (kode_internal, label_tampilan)
EXPENSE_CATEGORY_OPTIONS = (
    ("food", "Makanan & Minuman"),
    ("transportation", "Transportasi"),
    ("tool", "Alat & Perlengkapan"),
    ("etc", "Lain-lain"),
)

# Dictionary pemetaan penerjemahan kategori
CATEGORY_MAP = {
    "food": "Makanan & Minuman",
    "transportation": "Transportasi",
    "tool": "Alat & Perlengkapan",
    "income": "Pemasukan",
    "etc": "Lain-lain"
}

VALID_EXPENSE_CODES = {code for code, _ in EXPENSE_CATEGORY_OPTIONS}


def clear():
    """Membersihkan layar terminal/konsol sesuai sistem operasi."""
    os.system("cls" if os.name == "nt" else "clear")


def translate_category(cat_key):
    if not isinstance(cat_key, str) or not cat_key.strip():
        return "Lain-lain"
    key = cat_key.strip().lower()
    return CATEGORY_MAP.get(key, key.capitalize())


def format_rupiah(nominal):
    if not isinstance(nominal, (int, float)) or isinstance(nominal, bool) or not math.isfinite(nominal):
        return "Rp 0"
    return f"Rp {nominal:,.0f}".replace(",", ".")


def parse_nominal(raw_input):
    """Mengubah input nominal (termasuk pemisah ribuan '.' atau ',') menjadi float valid dan finite."""
    cleaned = raw_input.strip().replace(" ", "")
    if not cleaned:
        raise ValueError("Nominal tidak boleh kosong.")

    if cleaned.lower() in {"nan", "inf", "+inf", "-inf", "infinity", "+infinity", "-infinity"}:
        raise ValueError("Nominal tidak boleh nan atau inf.")

    # Jika ada '.' dan ',', anggap '.' pemisah ribuan dan ',' pemisah desimal
    if "." in cleaned and "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    elif "." in cleaned:
        parts = cleaned.split(".")
        # Contoh "10.000" atau "1.000.000" -> pemisah ribuan
        if len(parts) > 1 and all(p.isdigit() for p in parts[1:]) and all(len(p) == 3 for p in parts[1:]):
            cleaned = "".join(parts)
    elif "," in cleaned:
        parts = cleaned.split(",")
        # Contoh "10,000" atau "1,000,000" -> pemisah ribuan; selain itu koma desimal
        if len(parts) > 1 and all(p.isdigit() for p in parts[1:]) and all(len(p) == 3 for p in parts[1:]):
            cleaned = "".join(parts)
        else:
            cleaned = cleaned.replace(",", ".")

    val = float(cleaned)
    if not math.isfinite(val):
        raise ValueError("Nominal harus berupa angka yang valid.")
    return val


def is_valid_record(rec):
    """Memvalidasi struktur dan tipe data setiap record transaksi."""
    if not isinstance(rec, dict):
        return False
    required_keys = {"id", "name", "type", "category", "amount", "datetime"}
    if not required_keys.issubset(rec.keys()):
        return False
    if not isinstance(rec["name"], str) or not rec["name"].strip():
        return False
    if rec["type"] not in {"income", "outcome"}:
        return False
    if not isinstance(rec["category"], str) or not rec["category"].strip():
        return False
    if not isinstance(rec["amount"], (int, float)) or isinstance(rec["amount"], bool):
        return False
    if not math.isfinite(rec["amount"]) or rec["amount"] <= 0:
        return False
    if not isinstance(rec["datetime"], str) or len(rec["datetime"]) < 10:
        return False
    return True


def konfirmasi_ya(pesan):
    """Meminta konfirmasi menggunakan angka: [1] Ya, [0] Tidak."""
    while True:
        pilih = input(f"{pesan} ([1] Ya / [0] Tidak): ").strip()
        if pilih == "1":
            return True
        if pilih == "0":
            return False
        print("❌ Pilihan tidak valid. Masukkan 1 untuk Ya atau 0 untuk Tidak.")


def save_data(filename=DATA_FILE, silent=True):
    """Menyimpan seluruh state data ke file JSON."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        if not silent:
            print(f"✅ Data berhasil disimpan ke '{filename}'!")
    except Exception as e:
        print(f"❌ Gagal menyimpan data: {e}")


def load_data(filename=DATA_FILE, silent=False):
    """Memuat data dari file JSON."""
    global data
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                loaded_data = json.load(f)
            if not isinstance(loaded_data, dict) or "wallets" not in loaded_data or not isinstance(loaded_data["wallets"], dict):
                raise ValueError("Struktur file JSON tidak sesuai.")

            sanitized_wallets = {}
            for w_id, w_val in loaded_data["wallets"].items():
                if not isinstance(w_val, dict):
                    continue
                w_name = w_val.get("name")
                w_records = w_val.get("records", [])
                if not isinstance(w_name, str) or not w_name.strip() or not isinstance(w_records, list):
                    continue
                valid_records = [r for r in w_records if is_valid_record(r)]
                sanitized_wallets[str(w_id)] = {
                    "name": w_name.strip(),
                    "records": valid_records
                }

            selected = loaded_data.get("selected_wallet")
            if selected not in sanitized_wallets:
                selected = next(iter(sanitized_wallets), None)

            data = {
                "selected_wallet": selected,
                "wallets": sanitized_wallets
            }
            if not silent:
                print(f"✅ Data berhasil dimuat dari '{filename}'!")
        except Exception as e:
            if not silent:
                print(f"❌ Gagal membaca file '{filename}': {e}")
    else:
        if not silent:
            print(f"⚠ File '{filename}' tidak ditemukan.")


def get_active_wallet():
    selected_id = data.get("selected_wallet")
    if selected_id and selected_id in data["wallets"]:
        return data["wallets"][selected_id]
    return None


def pilih_kategori_pengeluaran(default_code="etc"):
    """Menampilkan pilihan kategori dari tuple EXPENSE_CATEGORY_OPTIONS dan mengembalikan kode kategori."""
    print("\nPilih Kategori Pengeluaran:")
    for idx, (code, label) in enumerate(EXPENSE_CATEGORY_OPTIONS, start=1):
        print(f"[{idx}] {label} ({code})")
    pilihan = input(f"Pilihan kategori (1-{len(EXPENSE_CATEGORY_OPTIONS)}): ").strip()
    if pilihan.isdigit():
        idx = int(pilihan)
        if 1 <= idx <= len(EXPENSE_CATEGORY_OPTIONS):
            return EXPENSE_CATEGORY_OPTIONS[idx - 1][0]
    return default_code


def buat_wallet_baru(nama_wallet=None):
    """Fungsi pembantu untuk membuat wallet baru dilengkapi saldo awal."""
    if not nama_wallet:
        clear()
        print("\n--- Buat Pembukuan (Wallet) Baru ---")
        nama_wallet = input("Masukkan nama wallet baru (misal: Dompet Utama, Tabungan): ").strip()

    if not nama_wallet:
        print("❌ Nama wallet tidak boleh kosong!")
        return None

    new_id = str(uuid.uuid4())
    records = []

    print("\n💡 Disarankan mengisi saldo awal untuk pembukuan baru.")
    saldo_input = input("Masukkan saldo awal (tekan Enter jika Rp 0): ").strip()

    if saldo_input:
        try:
            saldo_awal = parse_nominal(saldo_input)
            if saldo_awal > 0:
                initial_record = {
                    "id": str(uuid.uuid4()),
                    "name": "Setoran Awal Wallet",
                    "type": "income",
                    "category": "income",
                    "amount": saldo_awal,
                    "datetime": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                }
                records.append(initial_record)
                print(f"💵 Saldo awal sebesar {format_rupiah(saldo_awal)} telah dicatat.")
            else:
                print("⚠️ Saldo awal harus lebih dari 0, saldo diawali dengan Rp 0.")
        except ValueError as e:
            print(f"⚠️ {e} Saldo diawali dengan Rp 0.")

    data["wallets"][new_id] = {
        "name": nama_wallet,
        "records": records
    }

    if not data.get("selected_wallet") or data["selected_wallet"] not in data["wallets"]:
        data["selected_wallet"] = new_id

    save_data()
    print(f"✅ Wallet '{nama_wallet}' berhasil dibuat dan disimpan!")
    return new_id


def cek_dan_buat_wallet_awal():
    """Memastikan minimal ada 1 wallet saat aplikasi berjalan."""
    if not data["wallets"]:
        clear()
        print("===========================================")
        print(" Selamat Datang di Aplikasi Duit.Gue!")
        print("===========================================")
        print("Belum ada pembukuan (wallet) yang terdaftar.")
        print("Silakan buat wallet pertama Anda untuk memulai.\n")

        while not data["wallets"]:
            buat_wallet_baru()


def tambah_wallet():
    buat_wallet_baru()


def hapus_wallet():
    clear()
    if not data["wallets"]:
        print("\n❌ Tidak ada wallet untuk dihapus.")
        return

    print("\n--- Hapus Pembukuan (Wallet) ---")
    print("Daftar Wallet:")
    wallet_list = list(data["wallets"].items())
    for idx, (w_id, w_data) in enumerate(wallet_list, start=1):
        status = "(Aktif)" if w_id == data["selected_wallet"] else ""
        print(f"[{idx}] {w_data['name']} {status}")

    try:
        pilihan = int(input("\nPilih nomor wallet yang ingin dihapus (0 untuk batal): "))
        if pilihan == 0:
            return
        if 1 <= pilihan <= len(wallet_list):
            target_id, target_data = wallet_list[pilihan - 1]
            if konfirmasi_ya(f"⚠️ Yakin ingin menghapus wallet '{target_data['name']}'?"):
                del data["wallets"][target_id]

                if data["selected_wallet"] == target_id:
                    if data["wallets"]:
                        data["selected_wallet"] = next(iter(data["wallets"]))
                        print(f"🔄 Wallet aktif diubah ke '{data['wallets'][data['selected_wallet']]['name']}'.")
                    else:
                        data["selected_wallet"] = None

                save_data()
                print(f"✅ Wallet '{target_data['name']}' berhasil dihapus.")

                if not data["wallets"]:
                    cek_dan_buat_wallet_awal()
        else:
            print("❌ Pilihan nomor tidak valid.")
    except ValueError:
        print("❌ Input harus berupa angka.")


def ganti_wallet_aktif():
    clear()
    if not data["wallets"]:
        return

    print("\n--- Pilih / Ganti Wallet Aktif ---")
    wallet_list = list(data["wallets"].items())
    for idx, (w_id, w_data) in enumerate(wallet_list, start=1):
        status = "(Aktif)" if w_id == data["selected_wallet"] else ""
        print(f"[{idx}] {w_data['name']} {status}")

    try:
        pilihan = int(input("\nPilih nomor wallet (0 untuk batal): "))
        if pilihan == 0:
            return
        if 1 <= pilihan <= len(wallet_list):
            selected_id, selected_data = wallet_list[pilihan - 1]
            data["selected_wallet"] = selected_id
            save_data()
            print(f"✅ Wallet aktif diubah menjadi '{selected_data['name']}'!")
        else:
            print("❌ Pilihan tidak valid.")
    except ValueError:
        print("❌ Input harus berupa angka.")


def ekspor_wallet():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    print("\n--- Ekspor Wallet ---")
    filename_default = f"wallet_{active_wallet['name'].lower().replace(' ', '_')}.json"
    filename = input(f"Masukkan nama file ekspor [{filename_default}]: ").strip()
    if not filename:
        filename = filename_default

    if not filename.endswith(".json"):
        filename += ".json"

    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(active_wallet, f, indent=4, ensure_ascii=False)
        print(f"✅ Wallet '{active_wallet['name']}' berhasil diekspor ke '{filename}'!")
    except Exception as e:
        print(f"❌ Gagal mengekspor wallet: {e}")


def impor_wallet():
    clear()
    print("\n--- Impor Wallet ---")
    filename = input("Masukkan nama file JSON wallet yang ingin diimpor: ").strip()

    if not os.path.exists(filename):
        print(f"❌ File '{filename}' tidak ditemukan!")
        return

    try:
        with open(filename, "r", encoding="utf-8") as f:
            wallet_data = json.load(f)

        if not isinstance(wallet_data, dict) or "name" not in wallet_data or "records" not in wallet_data:
            print("❌ Format file JSON wallet tidak valid! Harus memiliki key 'name' dan 'records'.")
            return

        if not isinstance(wallet_data["name"], str) or not wallet_data["name"].strip():
            print("❌ Nama wallet pada file JSON tidak valid.")
            return

        if not isinstance(wallet_data["records"], list):
            print("❌ Field 'records' harus berupa list.")
            return

        valid_records = []
        skipped_count = 0
        for rec in wallet_data["records"]:
            if is_valid_record(rec):
                clean_rec = dict(rec)
                clean_rec["id"] = str(clean_rec.get("id") or uuid.uuid4())
                clean_rec["name"] = clean_rec["name"].strip()
                clean_rec["category"] = clean_rec["category"].strip().lower()
                clean_rec["amount"] = float(clean_rec["amount"])
                valid_records.append(clean_rec)
            else:
                skipped_count += 1

        if skipped_count > 0 and not valid_records:
            print("❌ Semua record pada file JSON tidak valid/rusak. Impor dibatalkan.")
            return

        new_wallet_id = str(uuid.uuid4())
        data["wallets"][new_wallet_id] = {
            "name": wallet_data["name"].strip(),
            "records": valid_records
        }

        print(f"✅ Wallet '{wallet_data['name'].strip()}' berhasil diimpor ({len(valid_records)} transaksi valid).")
        if skipped_count > 0:
            print(f"⚠️ {skipped_count} record tidak valid dilewati agar tidak merusak tampilan.")

        if konfirmasi_ya("Jadikan wallet ini sebagai wallet aktif?"):
            data["selected_wallet"] = new_wallet_id
            print(f"✅ Wallet aktif diubah ke '{wallet_data['name'].strip()}'.")

        save_data()

    except Exception as e:
        print(f"❌ Gagal mengimpor wallet: {e}")


def tambah_transaksi(record_type):
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    label = "Pemasukan" if record_type == "income" else "Pengeluaran"
    print(f"\n--- Tambah {label} ---")
    name = input("Masukkan nama transaksi : ").strip()

    if not name:
        print("❌ Nama transaksi tidak boleh kosong!")
        return

    try:
        amount = parse_nominal(input("Masukkan jumlah nominal (contoh: 10000, 10.000, 10,500) : "))
        if amount <= 0:
            print("❌ Nominal harus lebih besar dari 0!")
            return
    except ValueError as e:
        print(f"❌ {e}")
        return

    if record_type == "income":
        category = "income"
    else:
        category = pilih_kategori_pengeluaran(default_code="etc")

    new_record = {
        "id": str(uuid.uuid4()),
        "name": name,
        "type": record_type,
        "category": category,
        "amount": amount,
        "datetime": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    }

    active_wallet["records"].append(new_record)
    save_data()
    print(f"✅ {label} '{name}' sebesar {format_rupiah(amount)} berhasil ditambahkan!")


def cetak_daftar_transaksi(records):
    for idx, rec in enumerate(records, start=1):
        simbol = "(+)" if rec["type"] == "income" else "(-)"
        tanggal = rec["datetime"][:10]
        kategori_indo = translate_category(rec["category"])
        print(f"[{idx}] [{tanggal}] {simbol} {rec['name']} - {format_rupiah(rec['amount'])} ({kategori_indo})")


def ubah_transaksi():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    records = active_wallet.get("records", [])
    if not records:
        print("\n❌ Belum ada transaksi untuk diubah di wallet ini.")
        return

    print(f"\n--- Ubah Transaksi ({active_wallet['name']}) ---")
    cetak_daftar_transaksi(records)

    try:
        pilihan = int(input("\nPilih nomor transaksi yang ingin diubah (0 untuk batal): "))
        if pilihan == 0:
            return
        if not (1 <= pilihan <= len(records)):
            print("❌ Pilihan nomor tidak valid.")
            return
    except ValueError:
        print("❌ Input harus berupa angka.")
        return

    target = records[pilihan - 1]
    print(f"\nMengubah: [{target['datetime'][:10]}] {target['name']} | {format_rupiah(target['amount'])} | {translate_category(target['category'])}")
    print("(Tekan Enter jika tidak ingin mengubah field tersebut)")

    nama_baru = input(f"Nama baru [{target['name']}]: ").strip()
    if nama_baru:
        target["name"] = nama_baru

    nominal_str = input(f"Nominal baru [{format_rupiah(target['amount'])}]: ").strip()
    if nominal_str:
        try:
            nominal_baru = parse_nominal(nominal_str)
            if nominal_baru <= 0:
                print("❌ Nominal harus lebih besar dari 0. Perubahan nominal dibatalkan.")
            else:
                target["amount"] = nominal_baru
        except ValueError as e:
            print(f"❌ {e} Perubahan nominal dibatalkan.")

    if target["type"] == "outcome":
        if konfirmasi_ya("Ubah kategori pengeluaran?"):
            target["category"] = pilih_kategori_pengeluaran(default_code=target["category"])

    save_data()
    print("✅ Transaksi berhasil diperbarui!")


def hapus_transaksi():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    records = active_wallet.get("records", [])
    if not records:
        print("\n❌ Belum ada transaksi untuk dihapus di wallet ini.")
        return

    print(f"\n--- Hapus Transaksi ({active_wallet['name']}) ---")
    cetak_daftar_transaksi(records)

    try:
        pilihan = int(input("\nPilih nomor transaksi yang ingin dihapus (0 untuk batal): "))
        if pilihan == 0:
            return
        if 1 <= pilihan <= len(records):
            target_record = records[pilihan - 1]
            if konfirmasi_ya(f"⚠️ Yakin ingin menghapus transaksi '{target_record['name']}' ({format_rupiah(target_record['amount'])})?"):
                deleted_item = records.pop(pilihan - 1)
                save_data()
                print(f"✅ Transaksi '{deleted_item['name']}' berhasil dihapus!")
        else:
            print("❌ Pilihan nomor tidak valid.")
    except ValueError:
        print("❌ Input harus berupa angka.")


def cari_transaksi():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    records = active_wallet.get("records", [])
    if not records:
        print("\n❌ Belum ada transaksi di wallet ini.")
        return

    print(f"\n--- Cari Transaksi ({active_wallet['name']}) ---")
    print("[1] Berdasarkan Nama")
    print("[2] Berdasarkan Kategori (kode atau label)")
    print("[3] Berdasarkan Tanggal (YYYY-MM-DD atau awalan YYYY-MM)")
    print("[0] Batal")
    mode = input("Pilih mode pencarian (0-3): ").strip()

    if mode == "0":
        return

    hasil = []
    if mode == "1":
        keyword = input("Masukkan kata kunci nama: ").strip().lower()
        if not keyword:
            print("❌ Kata kunci tidak boleh kosong.")
            return
        hasil = [r for r in records if keyword in r["name"].lower()]
    elif mode == "2":
        kat_input = input("Masukkan kategori (misal: food, makanan, transportasi, pemasukan): ").strip().lower()
        if not kat_input:
            print("❌ Kategori tidak boleh kosong.")
            return
        hasil = [
            r for r in records
            if kat_input in r["category"].lower() or kat_input in translate_category(r["category"]).lower()
        ]
    elif mode == "3":
        tgl_input = input("Masukkan tanggal (misal: 2026-12-01 atau 2026-12): ").strip()
        if not tgl_input:
            print("❌ Tanggal tidak boleh kosong.")
            return
        hasil = [r for r in records if r["datetime"].startswith(tgl_input)]
    else:
        print("❌ Pilihan mode tidak valid.")
        return

    print(f"\nHasil pencarian ({len(hasil)} ditemukan):")
    if not hasil:
        print("Tidak ada transaksi yang cocok.")
    else:
        cetak_daftar_transaksi(hasil)


def urutkan_transaksi():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    records = active_wallet.get("records", [])
    if len(records) < 2:
        print("\n❌ Transaksi terlalu sedikit untuk diurutkan.")
        return

    print(f"\n--- Urutkan Transaksi ({active_wallet['name']}) ---")
    print("[1] Nominal (Terbesar ke Terkecil)")
    print("[2] Nominal (Terkecil ke Terbesar)")
    print("[3] Tanggal (Terbaru ke Terlama)")
    print("[4] Tanggal (Terlama ke Terbaru)")
    print("[5] Nama (A - Z)")
    print("[6] Nama (Z - A)")
    print("[0] Batal")
    pilihan = input("Pilih urutan (0-6): ").strip()

    if pilihan == "0":
        return

    sort_map = {
        "1": (lambda r: r["amount"], True),
        "2": (lambda r: r["amount"], False),
        "3": (lambda r: r["datetime"], True),
        "4": (lambda r: r["datetime"], False),
        "5": (lambda r: r["name"].lower(), False),
        "6": (lambda r: r["name"].lower(), True),
    }

    if pilihan not in sort_map:
        print("❌ Pilihan urutan tidak valid.")
        return

    key_fn, reverse_flag = sort_map[pilihan]
    active_wallet["records"] = sorted(records, key=key_fn, reverse=reverse_flag)
    save_data()
    print("✅ Urutan transaksi berhasil diperbarui dan disimpan!")
    cetak_daftar_transaksi(active_wallet["records"])


def menu_laporan():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    records = active_wallet.get("records", [])
    total_income = 0.0
    total_outcome = 0.0
    outcome_categories = {}
    unique_categories = set()

    for rec in records:
        cat_code = rec["category"].lower()
        unique_categories.add(cat_code)
        if rec["type"] == "income":
            total_income += rec["amount"]
        elif rec["type"] == "outcome":
            total_outcome += rec["amount"]
            outcome_categories[cat_code] = outcome_categories.get(cat_code, 0.0) + rec["amount"]

    balance = total_income - total_outcome

    print("\n===========================================")
    print(f" Laporan Keuangan - {active_wallet['name']}")
    print("===========================================")
    print(f"Pemasukan      : {format_rupiah(total_income)}")
    print(f"Pengeluaran    : {format_rupiah(total_outcome)}")
    print(f"Sisa Saldo     : {format_rupiah(balance)}")
    print(f"Jumlah Record  : {len(records)}")

    if unique_categories:
        daftar_kat_unik = ", ".join(sorted(translate_category(c) for c in unique_categories))
        print(f"Kategori Unik  : {daftar_kat_unik}")

    print("\n--- Analisis Pengeluaran per Kategori ---")
    if total_outcome > 0:
        sorted_categories = sorted(outcome_categories.items(), key=lambda x: x[1], reverse=True)
        for category_key, amount in sorted_categories:
            percentage = (amount / total_outcome) * 100
            kategori_indo = translate_category(category_key)
            print(f"- {kategori_indo:<22}: {format_rupiah(amount)} ({percentage:.2f}%)")

        top_category_key, top_amount = sorted_categories[0]
        top_percentage = (top_amount / total_outcome) * 100
        top_kategori_indo = translate_category(top_category_key)
        print(f"\n📌 Pengeluaran terbesar pada kategori '{top_kategori_indo}' sebesar {format_rupiah(top_amount)} ({top_percentage:.1f}% dari total pengeluaran).")
    else:
        print("Belum ada pengeluaran untuk dianalisis.")


def ganti_nama_wallet():
    clear()
    active_wallet = get_active_wallet()
    if not active_wallet:
        print("\n❌ Wallet aktif tidak ditemukan!")
        return

    print("\n--- Ganti Nama Wallet ---")
    print(f"Nama wallet saat ini: {active_wallet['name']}")
    nama_baru = input("Masukkan nama wallet baru: ").strip()

    if nama_baru:
        active_wallet["name"] = nama_baru
        save_data()
        print(f"✅ Nama wallet berhasil diubah menjadi '{nama_baru}'!")
    else:
        print("❌ Nama wallet tidak boleh kosong!")


def tampilkanMenu():
    clear()
    print("===========================================")
    print(" Duit.Gue - Manajemen dan Analisis Keuangan")
    print("===========================================\n")
    print("Pilih menu tindakan di bawah ini:")
    print("[1]  Tambah pembukuan (wallet)")
    print("[2]  Hapus pembukuan (wallet)")
    print("[3]  Pilih / Switch wallet aktif")
    print("[4]  Ganti nama wallet aktif")
    print("[5]  Tambah Pemasukan (+)")
    print("[6]  Tambah Pengeluaran (-)")
    print("[7]  Ubah Transaksi")
    print("[8]  Hapus Transaksi (Record)")
    print("[9]  Cari Transaksi")
    print("[10] Urutkan Transaksi")
    print("[11] Laporan & Analisis Keuangan")
    print("[12] Simpan Manual (Save data.json)")
    print("[13] Muat Ulang Data (Load data.json)")
    print("[14] Ekspor Wallet Aktif ke File JSON")
    print("[15] Impor Wallet dari File JSON")
    print("[0]  Keluar Aplikasi\n")

    active_wallet = get_active_wallet()
    if not active_wallet:
        print("Wallet aktif tidak ditemukan!")
        return

    print(f"=== {active_wallet['name']} ===")
    records = active_wallet.get("records", [])
    if not records:
        print("Belum ada transaksi di wallet ini.")
    else:
        cetak_daftar_transaksi(records)


def main_loop():
    load_data(silent=True)
    cek_dan_buat_wallet_awal()

    while True:
        tampilkanMenu()
        pilihan = input("\nPilih menu (0-15): ").strip()

        if pilihan == "1":
            tambah_wallet()
        elif pilihan == "2":
            hapus_wallet()
        elif pilihan == "3":
            ganti_wallet_aktif()
        elif pilihan == "4":
            ganti_nama_wallet()
        elif pilihan == "5":
            tambah_transaksi("income")
        elif pilihan == "6":
            tambah_transaksi("outcome")
        elif pilihan == "7":
            ubah_transaksi()
        elif pilihan == "8":
            hapus_transaksi()
        elif pilihan == "9":
            cari_transaksi()
        elif pilihan == "10":
            urutkan_transaksi()
        elif pilihan == "11":
            menu_laporan()
        elif pilihan == "12":
            clear()
            save_data(silent=False)
        elif pilihan == "13":
            clear()
            load_data()
            cek_dan_buat_wallet_awal()
        elif pilihan == "14":
            ekspor_wallet()
        elif pilihan == "15":
            impor_wallet()
        elif pilihan == "0":
            clear()
            save_data(silent=False)
            print("\nTerima kasih telah menggunakan Duit.Gue!")
            break
        else:
            print("\n⚠️ Menu belum tersedia atau pilihan tidak valid.")

        input("\nTekan Enter untuk melanjutkan...")


if __name__ == "__main__":
    main_loop()