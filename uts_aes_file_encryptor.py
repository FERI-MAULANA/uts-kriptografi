# Program enkripsi dan dekripsi file TXT menggunakan AES-GCM
# Tugas UTS Kriptografi - Feri Maulana - Absen 5
# Cara menjalankan:
#   Enkripsi : python uts_aes_file_encryptor.py encrypt --input catatan.txt --password passwordku
#   Dekripsi : python uts_aes_file_encryptor.py decrypt --input catatan.txt.enc --password passwordku --output catatan_decrypted.txt

import argparse
import os
import sys
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes

# Ukuran masing-masing komponen yang disimpan di file hasil enkripsi
SALT_SIZE = 16
NONCE_SIZE = 16
TAG_SIZE = 16
KEY_SIZE = 32  # AES-256 memakai key 32 byte
PBKDF2_ITERS = 200_000


def derive_key(password: str, salt: bytes) -> bytes:
    """Mengubah password menjadi key AES yang kuat menggunakan PBKDF2."""
    return PBKDF2(
        password.encode("utf-8"),
        salt,
        dkLen=KEY_SIZE,
        count=PBKDF2_ITERS,
        hmac_hash_module=SHA256,
    )


def encrypt_file(input_path: str, password: str, output_path: str | None = None) -> str:
    in_path = Path(input_path)
    if not in_path.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {input_path}")

    if output_path is None:
        output_path = str(in_path) + ".enc"

    # Baca isi file asli
    data = in_path.read_bytes()

    # Buat salt dan nonce secara acak agar enkripsi selalu unik
    salt = get_random_bytes(SALT_SIZE)
    key = derive_key(password, salt)
    nonce = get_random_bytes(NONCE_SIZE)

    # Enkripsi menggunakan AES-GCM
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)

    # Simpan ke file dengan format: [salt][nonce][tag][ciphertext]
    with open(output_path, "wb") as f:
        f.write(salt)
        f.write(nonce)
        f.write(tag)
        f.write(ciphertext)

    print("Enkripsi berhasil.")
    print(f"Input  : {input_path} ({len(data)} bytes)")
    print(f"Output : {output_path} ({os.path.getsize(output_path)} bytes)")
    return output_path


def decrypt_file(input_path: str, password: str, output_path: str | None = None) -> str:
    in_path = Path(input_path)
    if not in_path.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {input_path}")

    raw = in_path.read_bytes()

    # Pastikan ukuran file minimal valid
    min_size = SALT_SIZE + NONCE_SIZE + TAG_SIZE
    if len(raw) < min_size:
        raise ValueError("File terenkripsi tidak valid atau terlalu kecil.")

    # Pisahkan komponen dari file terenkripsi
    salt = raw[:SALT_SIZE]
    nonce = raw[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
    tag = raw[SALT_SIZE + NONCE_SIZE:SALT_SIZE + NONCE_SIZE + TAG_SIZE]
    ciphertext = raw[min_size:]

    # Turunkan key dari password dan salt yang tersimpan
    key = derive_key(password, salt)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

    try:
        # Dekripsi sekaligus verifikasi keaslian data
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)
    except ValueError:
        raise ValueError("Password salah atau file sudah berubah/korup.")

    if output_path is None:
        if str(in_path).endswith(".enc"):
            output_path = str(in_path)[:-4]
        else:
            output_path = str(in_path) + ".dec.txt"

    with open(output_path, "wb") as f:
        f.write(plaintext)

    print("Dekripsi berhasil.")
    print(f"Input  : {input_path} ({len(raw)} bytes)")
    print(f"Output : {output_path} ({os.path.getsize(output_path)} bytes)")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Enkripsi dan dekripsi file TXT dengan AES-GCM")
    parser.add_argument("mode", choices=["encrypt", "decrypt"], help="Pilih mode: encrypt atau decrypt")
    parser.add_argument("--input", required=True, help="Path file input")
    parser.add_argument("--password", required=True, help="Password untuk enkripsi/dekripsi")
    parser.add_argument("--output", help="Path file output (opsional)")

    args = parser.parse_args()

    try:
        if args.mode == "encrypt":
            encrypt_file(args.input, args.password, args.output)
        else:
            decrypt_file(args.input, args.password, args.output)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
