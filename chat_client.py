import socket
import threading
from DES import encrypt_message, decrypt_message

def ask_server_ip():
    ip = input("Server IP (misal 10.xx.xx.xx): ").strip()
    return ip

def ask_port(default=55555):
    try:
        p = input(f"Server port [{default}]: ").strip()
        return int(p) if p else default
    except:
        return default

def ask_key():
    while True:
        k = input("Enter 64-bit key (16 hex chars, same as server): ").strip()
        if len(k) == 16:
            return k
        print("Invalid key length. Must be exactly 16 hex characters.")

def handle_receiving(conn, secret_key):
    """Thread untuk menerima pesan"""
    try:
        while True:
            data_ciphertext = conn.recv(4096).decode('utf-8')
            if not data_ciphertext:
                print("\n[Koneksi terputus oleh server]")
                break

            # Tampilkan ciphertext dulu
            print(f"\n<< Ciphertext diterima: {data_ciphertext} >>")
            try:
                pesan = decrypt_message(data_ciphertext, secret_key)
                print(f"Teman 1 (decrypted): {pesan}")
            except Exception as e:
                print(f"[Error dekripsi: {e}]")
            print("Saya 2: ", end="", flush=True)

    except ConnectionResetError:
        print("\n[Koneksi terputus tiba-tiba]")
    finally:
        conn.close()

def handle_sending(conn, secret_key):
    """Thread untuk mengirim pesan"""
    try:
        while True:
            pesan = input("Saya 2: ")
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
    print("=== Secure Chat Client ===")
    server_ip = ask_server_ip()
    port = ask_port()
    secret_key = ask_key()

    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        print(f"Mencoba terhubung ke {server_ip}:{port} ...")
        client_socket.connect((server_ip, port))
        print("Berhasil terhubung!")
        print("Ketik 'exit' untuk keluar kapan saja.\n")

        threading.Thread(target=handle_receiving, args=(client_socket, secret_key), daemon=True).start()
        threading.Thread(target=handle_sending, args=(client_socket, secret_key), daemon=True).start()

        while True:
            try:
                threading.Event().wait(1)
            except KeyboardInterrupt:
                print("\n[Client dihentikan oleh user]")
                break

    except ConnectionRefusedError:
        print("[GAGAL] Koneksi ditolak. Pastikan server sudah berjalan dan IP/port benar.")
    except Exception as e:
        print(f"[GAGAL] Terjadi error: {e}")

if __name__ == "__main__":
    main()
