# Laporan Tugas UTS Kriptografi

## Identitas
- **Nama** : Feri Maulana
- **Absen** : 5
- **Topik** : DES dan AES, implementasi AES menggunakan Python
- **Pilihan file** : TXT

---

## Tujuan

Membuat program enkripsi file menggunakan AES yang bisa:
1. Mengenkripsi file TXT dengan password
2. Mendekripsi file kembali ke bentuk aslinya
3. Memastikan file tidak bisa dibuka jika password salah

---

## Cara Kerja Program

Program ini menggunakan beberapa komponen utama:

- **PBKDF2** — mengubah password yang dimasukkan user menjadi key AES yang kuat. Password mentah tidak langsung dipakai sebagai key karena terlalu pendek dan mudah ditebak.
- **Salt** — nilai acak 16 byte yang dibuat baru setiap kali enkripsi dijalankan. Fungsinya agar dua enkripsi file yang sama dengan password yang sama tetap menghasilkan output yang berbeda.
- **Nonce** — nilai acak 16 byte khusus untuk AES-GCM agar setiap sesi enkripsi unik.
- **AES-GCM** — mode enkripsi yang dipakai. Selain mengenkripsi data, mode ini juga menghasilkan tag autentikasi sehingga program bisa mendeteksi jika file sudah dimodifikasi atau password salah.

Alur kerja enkripsi:
1. Program membaca isi file TXT
2. Password diproses oleh PBKDF2 menjadi key AES-256
3. File dienkripsi menggunakan AES-GCM
4. Hasil disimpan dengan format: `[salt][nonce][tag][ciphertext]`

Alur kerja dekripsi:
1. Program membaca file `.enc` dan memisahkan salt, nonce, tag, dan ciphertext
2. Key diturunkan kembali dari password + salt
3. AES-GCM mendekripsi dan memverifikasi tag
4. Jika password benar, file asli berhasil dikembalikan. Jika salah, program langsung menolak

---

## Mode AES yang Digunakan

Mode yang dipakai adalah **AES-GCM (Galois/Counter Mode)**.

Saya memilih mode ini karena:
- Mendukung **autentikasi data** — jika file diubah satu byte pun, dekripsi akan gagal
- Lebih aman dibanding mode CBC atau ECB yang tidak memiliki fitur verifikasi integritas
- Prosesnya efisien dan tidak memerlukan padding seperti mode CBC

---

## Cara Kerja AES

AES (Advanced Encryption Standard) adalah algoritma enkripsi simetris, artinya kunci yang dipakai untuk enkripsi dan dekripsi adalah sama. AES bekerja dengan memproses data dalam blok 128 bit dan menerapkan beberapa putaran transformasi (SubBytes, ShiftRows, MixColumns, AddRoundKey) tergantung panjang key:
- AES-128 → 10 putaran
- AES-192 → 12 putaran
- AES-256 → 14 putaran

Program ini menggunakan **AES-256** dengan key sepanjang 32 byte agar keamanannya lebih tinggi.

---

## Hasil Pengujian

| File | Ukuran |
|---|---|
| `catatan.txt` (file asli) | 258 bytes |
| `catatan.txt.enc` (setelah enkripsi) | 306 bytes |
| `catatan_decrypted.txt` (setelah dekripsi) | 258 bytes |

Selisih 48 bytes pada file `.enc` berasal dari header yang disimpan di awal file: salt (16 bytes) + nonce (16 bytes) + tag autentikasi (16 bytes). Ini adalah hal yang wajar dan memang disengaja agar proses dekripsi bisa berjalan dengan benar.

Saat pertama mencoba, saya sempat bingung kenapa ukuran file `.enc` lebih besar dari aslinya. Setelah saya telusuri kodenya, ternyata tambahan ukuran itu bukan dari ciphertext-nya, melainkan dari ketiga komponen header tadi. Ciphertext-nya sendiri ukurannya sama persis dengan file asli.

---

## Analisis

AES adalah salah satu algoritma enkripsi paling banyak dipakai saat ini karena kombinasi keamanan dan kecepatannya. Dalam program ini, password tidak langsung dijadikan key AES karena password biasanya terlalu pendek. Sebagai gantinya, PBKDF2 dengan 200.000 iterasi dipakai untuk memperkuat password sebelum dijadikan key. Iterasi sebanyak itu sengaja dipilih agar serangan brute force menjadi sangat lambat.

Penggunaan AES-GCM juga memberikan keuntungan tambahan: jika ada yang mencoba mengubah isi file `.enc` secara manual, proses dekripsi akan gagal karena tag autentikasi tidak akan cocok. Ini berbeda dengan mode seperti CBC yang hanya mengenkripsi tanpa memverifikasi keaslian data.

---

## Library yang Dipakai

```bash
pip install pycryptodome
```

---

## File yang Disertakan

| File | Keterangan |
|---|---|
| `uts_aes_file_encryptor.py` | Source code program |
| `catatan.txt` | File TXT asli sebelum enkripsi |
| `catatan.txt.enc` | File hasil enkripsi |
| `catatan_decrypted.txt` | File hasil dekripsi (harus sama dengan asli) |
| `hasil_pengujian_aes.txt` | Output terminal saat program dijalankan |
