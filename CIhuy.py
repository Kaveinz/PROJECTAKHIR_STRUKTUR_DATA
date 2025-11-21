import os
import hashlib
import csv
import time

CSV_FILENAME = 'users_db.csv'
# Menggunakan bilangan prima besar (1009) untuk meminimalkan collision secara alami
TABLE_SIZE = 1009 

class Node:
    """
    Node untuk Linked List (Separate Chaining).
    Menyimpan data user dalam bucket.
    """
    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash
        self.next = None

class HashTable:
    """
    Hash Table dengan:
    1. Ukuran Prime Number (1009)
    2. Collision Handling: Separate Chaining (Linked List)
    3. Persistence: Load/Save CSV
    """
    def __init__(self, size=TABLE_SIZE):
        self.size = size
        self.table = [None] * size
        self._ensure_csv_exists()
        self._load_from_csv()

    def _hash_function(self, key):
        """
        Fungsi Hash: Sum ASCII % Prime Size
        """
        ascii_sum = sum(ord(char) for char in key)
        return ascii_sum % self.size

    def _secure_password(self, password):
        """Hashing password dengan SHA-256 (Security Standard)"""
        return hashlib.sha256(password.encode()).hexdigest()

    def _insert_to_memory(self, username, hashed_pass):
        """Memasukkan data ke struktur data RAM (Linked List)"""
        index = self._hash_function(username)
        new_node = Node(username, hashed_pass)

        if self.table[index] is None:
            self.table[index] = new_node
        else:
            #Gunakan Chaining
            current = self.table[index]
            while current:
                if current.username == username:
                    return False
                if current.next is None:
                    current.next = new_node
                    return True
                current = current.next
        return True

    def _ensure_csv_exists(self):
        """Cek file CSV, jika tidak ada, buat baru dengan header"""
        if not os.path.exists(CSV_FILENAME):
            with open(CSV_FILENAME, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["username", "password_hash"])
            print(f"[SYSTEM] Database '{CSV_FILENAME}' baru dibuat.")

    def _load_from_csv(self):
        """Load data dari CSV ke RAM saat startup"""
        try:
            with open(CSV_FILENAME, mode='r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                count = 0
                for row in reader:
                    self._insert_to_memory(row['username'], row['password_hash'])
                    count += 1
    # Uncomment jika ingin log
        except FileNotFoundError:
            pass

    def register(self, username, password):
        """Mendaftar user baru: Simpan ke Memory & CSV"""
        index = self._hash_function(username)
        current = self.table[index]
        while current:
            if current.username == username:
                print(f"[ERROR] Username '{username}' sudah digunakan!")
                return False
            current = current.next
        
        hashed_pass = self._secure_password(password)

        # 1. Simpan ke RAM
        self._insert_to_memory(username, hashed_pass)

        # 2. Simpan ke CSV (Append)
        with open(CSV_FILENAME, mode='a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([username, hashed_pass])
        
        print(f"[SUCCESS] User '{username}' berhasil didaftarkan.")
        return True

    def login(self, username, password):
        """
        Verifikasi Login.
        Mengembalikan (Status: Bool, Pesan: Str)
        """
        index = self._hash_function(username)
        hashed_pass_input = self._secure_password(password)

        current = self.table[index]
        
        # Traversal Linked List untuk mencari user
        while current:
            if current.username == username:
                if current.password_hash == hashed_pass_input:
                    return True, f"Selamat datang, {username}!"
                else:
                    return False, "Password salah!"
            current = current.next
        
        return False, "Username tidak ditemukan."

    def display_table_secure(self):
        """
        Menampilkan data Hash Table.
        Hanya bisa dipanggil jika user sudah login.
        """
        print(f"\n=== DATABASE VISUALIZATION (Size: {self.size}) ===")
        print("Mode: Separate Chaining View")
        print("-" * 50)
        print(f"{'Index':<8} | {'Data Chain (Linked List)'}")
        print("-" * 50)
        
        found_data = False
        for i in range(self.size):
            if self.table[i] is not None:
                found_data = True
                print(f"{i:<8} |", end=" ")
                current = self.table[i]
                chain = []
                while current:
                    # Menampilkan username saja (Password di-hash jadi aman ditampilkan)
                    chain.append(f"[{current.username}]")
                    current = current.next
                print(" -> ".join(chain))
        
        if not found_data:
            print("(Data kosong)")
        print("-" * 50)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def dashboard_user(app, username):
    """
    Menu Khusus setelah Login Berhasil.
    Di sini user baru boleh melihat data.
    """
    while True:
        print(f"\n=== DASHBOARD USER: {username} ===")
        print("1. Lihat Struktur Data Hash Table (Demo)")
        print("2. Logout")
        
        pilihan = input("Pilih menu: ")
        
        if pilihan == '1':
            app.display_table_secure()
            input("\nTekan Enter untuk kembali...")
        elif pilihan == '2':
            print("Logging out...")
            time.sleep(1)
            break
        else:
            print("Pilihan tidak valid.")

def main():
    app = HashTable() # Load data dari CSV otomatis di sini

    while True:
        print("\n=== SISTEM LOGIN (PROJECT STRUKTUR DATA) ===")
        print("1. Login (Masuk untuk melihat data)")
        print("2. Register (Daftar Akun Baru)")
        print("3. Keluar Aplikasi")
        
        pilihan = input("Pilih menu (1-3): ")

        if pilihan == '1':
            print("\n--- LOGIN ---")
            u = input("Username: ")
            p = input("Password: ")
            success, msg = app.login(u, p)
            
            if success:
                print(f"\n[LOGIN SUKSES] {msg}")
                time.sleep(1)
                dashboard_user(app, u)
            else:
                print(f"\n[LOGIN GAGAL] {msg}")
        
        elif pilihan == '2':
            print("\n--- REGISTER ---")
            u = input("Username baru: ")
            p = input("Password baru: ")
            app.register(u, p)
        
        elif pilihan == '3':
            print("Aplikasi ditutup. Terima kasih.")
            break
        else:
            print("Menu tidak valid.")

if __name__ == "__main__":
    main()