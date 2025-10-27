import socket
import threading
from DES import encrypt_message, decrypt_message

def ask_port(default=55555):
    try:
        p = input(f"Port to listen on [{default}]: ").strip()
        return int(p) if p else default
    except:
        return default

def ask_key():
    while True:
        k = input("Enter 64-bit key (16 hex chars, e.g. AABBCCDDEEFF1122): ").strip()
        if len(k) == 16:
            return k
        print("Invalid key length. Must be exactly 16 hex characters.")

def handle_receiving(conn, secret_key):
    """Thread untuk menerima pesan"""
    try:
        while True:
            data_ciphertext = conn.recv(4096).decode('utf-8')
            if not data_ciphertext:
                print("\n[Koneksi terputus oleh client]")
                break

            # Tampilkan ciphertext dulu
            print(f"\n<< Ciphertext diterima: {data_ciphertext} >>")
            try:
                pesan = decrypt_message(data_ciphertext, secret_key)
                print(f"Teman 2 (decrypted): {pesan}")
            except Exception as e:
                print(f"[Error dekripsi: {e}]")
            print("Saya 1: ", end="", flush=True)

    except ConnectionResetError:
        print("\n[Koneksi terputus tiba-tiba]")
    finally:
        conn.close()

def handle_sending(conn, secret_key):
    """Thread untuk mengirim pesan"""
    try:
        while True:
            pesan = input("Saya 1: ")
            if pesan.lower() == 'exit':
                break

            ciphertext = encrypt_message(pesan, secret_key)
            # Tampilkan ciphertext yang dikirim
            print(f"<< Ciphertext terkirim: {ciphertext} >>")
            conn.sendall(ciphertext.encode('utf-8'))

    except (EOFError, KeyboardInterrupt):
        print("\n[Menutup koneksi...]")
    finally:
        try:
            conn.shutdown(socket.SHUT_RDWR)
        except:
            pass
        conn.close()

def main():
    print("=== Secure Chat Server ===")
    port = ask_port()
    secret_key = ask_key()

    HOST = socket.gethostbyname(socket.gethostname())
    PORT = port

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(1)

    print(f"Menunggu koneksi di {HOST}:{PORT} ... (Ctrl+C untuk keluar)")
    try:
        conn, addr = server_socket.accept()
        print(f"\nBerhasil terhubung dengan 2 di {addr}")
        print("Ketik 'exit' untuk keluar kapan saja.\n")

        threading.Thread(target=handle_receiving, args=(conn, secret_key), daemon=True).start()
        threading.Thread(target=handle_sending, args=(conn, secret_key), daemon=True).start()

        # Menunggu sampai kedua thread selesai (sederhana: tunggu input)
        while True:
            # biarkan program hidup sampai user menekan Ctrl+C atau socket ditutup
            try:
                threading.Event().wait(1)
            except KeyboardInterrupt:
                print("\n[Server dihentikan oleh user]")
                break

    finally:
        server_socket.close()

if __name__ == "__main__":
    main()
