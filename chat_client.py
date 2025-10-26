import socket
import threading
from DES import encrypt_message, decrypt_message

# --- KONFIGURASI ---
SECRET_KEY = "AABBCCDDEEFF1122"  # HARUS SAMA DENGAN SERVER

# PENTING: Ganti ini dengan ALAMAT IP User 1 (Server)
HOST_SERVER = '192.168.1.10'  # <-- GANTI INI
PORT = 65432
# ---------------------

def handle_receiving(conn):
    """Thread ini khusus untuk MENERIMA pesan"""
    try:
        while True:
            data_ciphertext = conn.recv(1024).decode('utf-8')
            if not data_ciphertext:
                print("\n[Koneksi terputus oleh server]")
                break
            
            try:
                pesan = decrypt_message(data_ciphertext, SECRET_KEY)
                print(f"\rTeman 🗿1: {pesan}      \nSaya 🗿2: ", end="")
            except Exception as e:
                print(f"\r[Error dekripsi: {e}] \nSaya 🗿2: ", end="")

    except ConnectionResetError:
        print("\n[Koneksi terputus tiba-tiba]")
    finally:
        conn.close()

def handle_sending(conn):
    """Thread ini khusus untuk MENGIRIM pesan"""
    try:
        while True:
            pesan = input("Saya 🗿2: ")
            if pesan.lower() == 'exit':
                break
            
            ciphertext = encrypt_message(pesan, SECRET_KEY)
            conn.sendall(ciphertext.encode('utf-8'))
            
    except (EOFError, KeyboardInterrupt):
        print("\n[Menutup koneksi...]")
    finally:
        conn.close()

# --- Main Program ---
print(f"Mencoba terhubung ke server 🗿1 di {HOST_SERVER}:{PORT}...")

try:
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((HOST_SERVER, PORT))
    print("\nBerhasil terhubung!")
    print("Ketik 'exit' untuk keluar kapan saja.\n")

    # Mulai dua thread: satu untuk mengirim, satu untuk menerima
    threading.Thread(target=handle_receiving, args=(client_socket,)).start()
    threading.Thread(target=handle_sending, args=(client_socket,)).start()

except ConnectionRefusedError:
    print("[GAGAL] Koneksi ditolak. Pastikan server sudah berjalan dan IP sudah benar.")
except Exception as e:
    print(f"[GAGAL] Terjadi error: {e}")