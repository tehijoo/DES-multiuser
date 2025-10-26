import socket
import threading
from DES import encrypt_message, decrypt_message

# --- KONFIGURASI ---
SECRET_KEY = "AABBCCDDEEFF1122"  # HARUS SAMA DENGAN CLIENT
HOST = '0.0.0.0'  # Artinya 'dengarkan di semua IP yang tersedia'
PORT = 65432
# ---------------------

def handle_receiving(conn):
    """Thread ini khusus untuk MENERIMA pesan"""
    try:
        while True:
            data_ciphertext = conn.recv(1024).decode('utf-8')
            if not data_ciphertext:
                print("\n[Koneksi terputus oleh client]")
                break
            
            try:
                pesan = decrypt_message(data_ciphertext, SECRET_KEY)
                print(f"\rTeman 🗿2: {pesan}      \nSaya 🗿1: ", end="")
            except Exception as e:
                print(f"\r[Error dekripsi: {e}] \nSaya 🗿1: ", end="")
                
    except ConnectionResetError:
        print("\n[Koneksi terputus tiba-tiba]")
    finally:
        conn.close()

def handle_sending(conn):
    """Thread ini khusus untuk MENGIRIM pesan"""
    try:
        while True:
            pesan = input("Saya 🗿1: ")
            if pesan.lower() == 'exit':
                break
            
            ciphertext = encrypt_message(pesan, SECRET_KEY)
            conn.sendall(ciphertext.encode('utf-8'))
            
    except (EOFError, KeyboardInterrupt):
        print("\n[Menutup koneksi...]")
    finally:
        conn.close()

# --- Main Program ---
print("Server Chat Aman Dimulai...")
print("Menunggu koneksi dari 🗿2...")

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen()

conn, addr = server_socket.accept()
print(f"\nBerhasil terhubung dengan 🗿2 di {addr}")
print("Ketik 'exit' untuk keluar kapan saja.\n")

# Mulai dua thread: satu untuk mengirim, satu untuk menerima
# Ini adalah inti dari komunikasi dua arah
threading.Thread(target=handle_receiving, args=(conn,)).start()
threading.Thread(target=handle_sending, args=(conn,)).start()