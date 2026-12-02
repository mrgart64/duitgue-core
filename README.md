# Petunjuk Menjalankan Program — Duit.Gue

## 1. Prasyarat Sistem

- **Python 3.8** atau versi yang lebih baru sudah terpasang di komputer.
- Tidak memerlukan instalasi library eksternal (`pip`), karena program hanya menggunakan modul bawaan Python (`json`, `math`, `os`, `uuid`, `datetime`).

## 2. Langkah-Langkah Menjalankan Program

1. **Siapkan Berkas Program**  
   Pastikan berkas kode sumber Python disimpan dengan nama `main.py` di dalam satu folder kerja.

2. **Buka Terminal / Command Prompt**  
   Buka Command Prompt (Windows) atau Terminal (Linux/macOS), lalu arahkan ke folder tempat berkas `main.py` disimpan:

    ```bash
    cd path/ke/folder/proyek
    ```

3. **Jalankan Perintah Eksekusi**  
   Ketik perintah berikut lalu tekan `Enter`:

    ```bash
    python main.py
    ```

    _(Jika menggunakan Linux/macOS dan perintah di atas tidak dikenali, gunakan `python3 main.py`)._

4. **Membuat Pembukuan (Wallet) Awal**
    - Saat pertama kali dijalankan (ketika berkas `data.json` belum ada), program akan meminta Anda memasukkan **nama wallet** pertama (contoh: `Dompet Utama`).
    - Selanjutnya, masukkan **saldo awal** (contoh: `500000` atau `500.000`), atau langsung tekan `Enter` jika saldo awal `Rp 0`.

5. **Mengoperasikan Menu Aplikasi**  
   Ketik huruf kode menu yang tampil di layar lalu tekan `Enter`:
    - `a` / `b` / `s` / `c` : Tambah, hapus, ganti wallet aktif, atau ubah nama wallet.
    - `d` / `e` : Tambah pemasukan (`+`) atau pengeluaran (`-`).
    - `u` / `r` : Ubah atau hapus transaksi.
    - `k` / `o` : Cari atau urutkan transaksi.
    - `l` : Lihat laporan saldo dan analisis kategori pengeluaran.
    - `f` / `g` / `h` / `i` : Simpan manual, muat ulang, ekspor, atau impor file JSON.
    - `q` : Simpan perubahan terakhir dan keluar dari aplikasi.

## 3. Penyimpanan Data

- Setiap penambahan, perubahan, atau penghapusan data akan tersimpan otomatis ke dalam berkas `data.json` di folder yang sama dengan `main.py`.
