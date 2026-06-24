import csv
import os

# Nama file untuk penyimpanan database permanen (.csv)
FILE_CSV = "data_pasien.csv"

# 1. STRUKTUR DATA INTERNAL (RAM)
# List antrean aktif menggunakan prinsip FIFO (First In, First Out)
antrean_queue = []    

# List global untuk menampung seluruh riwayat data dari file CSV
database_pasien = []  

# 2. FUNGSI DATABASE & OPERASI CRUD
def load_data_dari_csv():
    """
    Membaca data dari file CSV ke memori RAM saat program pertama kali berjalan.
    Data internal di-reset terlebih dahulu untuk menghindari duplikasi saat refresh.
    """
    global database_pasien, antrean_queue
    database_pasien.clear()
    antrean_queue.clear()
    
    # Jika file CSV belum ada di folder, buat file baru beserta header kolomnya
    if not os.path.exists(FILE_CSV):
        print(f"[Peringatan] File {FILE_CSV} tidak ditemukan. Membuat file database baru...")
        with open(FILE_CSV, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id_pasien', 'nama', 'usia', 'poli_tujuan', 'status_antrean'])
        return

    # Membaca isi file CSV baris demi baris
    with open(FILE_CSV, mode='r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Konversi usia ke integer agar fungsi sorting angka berjalan akurat
            row['usia'] = int(row['usia']) 
            database_pasien.append(row)
            
            # Pasien dengan status 'Menunggu' otomatis dimasukkan ke antrean aktif (Queue)
            if row['status_antrean'] == 'Menunggu':
                antrean_queue.append(row)

def simpan_data_ke_csv():
    """
    Menulis kembali seluruh data dari memori internal (RAM) ke file CSV 
    setiap kali terjadi perubahan data.
    """
    with open(FILE_CSV, mode='w', newline='') as f:
        fieldnames = ['id_pasien', 'nama', 'usia', 'poli_tujuan', 'status_antrean']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(database_pasien)

# [CREATE & ENQUEUE]
def tambah_pasien_baru(id_pasien, nama, usia, poli_tujuan):
    """
    Fungsi untuk mendaftarkan pasien baru ke database sekaligus memasukkannya 
    ke barisan antrean paling belakang (Enqueue).
    """
    # Validasi ID Pasien untuk memastikan tidak ada ID ganda di database
    for p in database_pasien:
        if p['id_pasien'].lower() == id_pasien.lower():
            print("\n[Error] ID Pasien sudah terdaftar! Gunakan ID lain.")
            return

    # Menyusun data pasien baru ke dalam bentuk dictionary
    pasien_baru = {
        'id_pasien': id_pasien,
        'nama': nama,
        'usia': usia,
        'poli_tujuan': poli_tujuan,
        'status_antrean': 'Menunggu'
    }
    database_pasien.append(pasien_baru)
    antrean_queue.append(pasien_baru) # Proses Enqueue ke antrean aktif
    simpan_data_ke_csv() # Menyimpan perubahan secara permanen ke CSV
    print(f"\n[Sukses] Pasien {nama} berhasil didaftarkan ke dalam antrean!")

# [READ QUEUE]
def tampilkan_antrean_aktif():
    """
    Menampilkan daftar pasien yang saat ini sedang berada di dalam antrean aktif.
    """
    if not antrean_queue:
        print("\n[Info] Tidak ada antrean aktif saat ini. Semua pasien sudah dilayani.")
        return
    print("\n==================================================")
    print("           DAFTAR ANTREAN AKTIF (QUEUE)           ")
    print("==================================================")
    print(f"{'No.':<4} {'ID Pasien':<10} {'Nama Pasien':<20} {'Poli Tujuan':<15}")
    print("--------------------------------------------------")
    for urutan, pasien in enumerate(antrean_queue, 1):
        print(f"{urutan:<4} {pasien['id_pasien']:<10} {pasien['nama']:<20} {pasien['poli_tujuan']:<15}")
    print("==================================================")

# [UPDATE & DEQUEUE]
def panggil_antrean_berikutnya():
    """
    Memanggil pasien di urutan terdepan (Dequeue) untuk dilayani oleh dokter,
    lalu memperbarui statusnya menjadi 'Dilayani'.
    """
    if not antrean_queue:
        print("\n[Info] Semua antrean telah selesai dilayani.")
        return
    
    # Proses Dequeue: Mengambil elemen pertama (indeks 0) dari antrean aktif
    pasien_dilayani = antrean_queue.pop(0) 
    
    # Memperbarui status antrean pasien yang bersangkutan di database utama
    for pasien in database_pasien:
        if pasien['id_pasien'] == pasien_dilayani['id_pasien']:
            pasien['status_antrean'] = 'Dilayani'
            break
            
    simpan_data_ke_csv() # Menyimpan pembaruan status ke file CSV
    print("\n" + "="*50)
    print(f" PANGGILAN: Pasien {pasien_dilayani['nama']} ({pasien_dilayani['id_pasien']})")
    print(f" Silakan menuju ke -> [ {pasien_dilayani['poli_tujuan']} ]")
    print("="*50)

# [DELETE]
def hapus_data_pasien(id_pasien):
    """
    Menghapus data pasien secara permanen dari file database berdasarkan ID.
    """
    global database_pasien
    ketemu = False
    for p in database_pasien:
        if p['id_pasien'].lower() == id_pasien.lower():
            ketemu = True
            break
            
    if not ketemu:
        print(f"\n[Error] Pasien dengan ID {id_pasien} tidak ditemukan.")
        return

    # Filter data: Menyimpan semua data kecuali data pasien yang dihapus
    database_pasien = [p for p in database_pasien if p['id_pasien'].lower() != id_pasien.lower()]
    simpan_data_ke_csv() 
    load_data_dari_csv() # Memuat ulang data agar status antrean di RAM tetap sinkron
    print(f"\n[Sukses] Data pasien dengan ID {id_pasien} berhasil dihapus permanen.")

# 3. IMPLEMENTASI ALGORITMA (SEARCH & SORT)
def cari_pasien_berdasarkan_id(id_pasien):
    """
    [SEARCHING] Pencarian menggunakan algoritma Linear Search.
    Memeriksa data satu per satu dari awal hingga menemukan ID yang cocok.
    """
    print("\n--- Hasil Pencarian Pasien ---")
    for pasien in database_pasien:
        if pasien['id_pasien'].lower() == id_pasien.lower():
            print(f"ID Pasien      : {pasien['id_pasien']}")
            print(f"Nama Lengkap   : {pasien['nama']}")
            print(f"Usia           : {pasien['usia']} tahun")
            print(f"Poliklinik     : {pasien['poli_tujuan']}")
            print(f"Status Antrean : {pasien['status_antrean']}")
            return
    print(f"[Info] Pasien dengan ID {id_pasien} tidak ditemukan di database.")

def tampilkan_pasien_urut_usia_tertua():
    """
    [SORTING] Pengurutan menggunakan algoritma Bubble Sort manual.
    Mengurutkan riwayat data pasien berdasarkan usia tertua ke termuda (Descending).
    """
    if not database_pasien:
        print("\n[Info] Database masih kosong.")
        return

    # Menyalin data ke list baru agar urutan asli pada file CSV tidak berubah
    data_sort = list(database_pasien)
    n = len(data_sort)
    
    # Proses pengurutan dengan membandingkan elemen yang bersebelahan
    for i in range(n):
        for j in range(0, n-i-1):
            if data_sort[j]['usia'] < data_sort[j+1]['usia']:
                # Proses pertukaran posisi data (swapping)
                data_sort[j], data_sort[j+1] = data_sort[j+1], data_sort[j]
                
    print("\n=====================================================================")
    print("         DAFTAR RIWAYAT PASIEN (URUT USIA TERTUA KE MUDA)            ")
    print("=====================================================================")
    print(f"{'ID':<8} {'Nama Pasien':<22} {'Usia':<6} {'Poli':<15} {'Status':<10}")
    print("---------------------------------------------------------------------")
    for p in data_sort:
        print(f"{p['id_pasien']:<8} {p['nama']:<22} {p['usia']:<6} {p['poli_tujuan']:<15} {p['status_antrean']:<10}")
    print("=====================================================================")

# 4. KONTROL MENU UTAMA (CLI INTERFACE)
def menu_utama():
    load_data_dari_csv() # Memuat data awal dari CSV saat program dinyalakan
    while True:
        print("\n" + "="*40)
        print("     SISTEM MANAJEMEN ANTRIAN RS     ")
        print("="*40)
        print("1. Daftarkan Pasien Baru (Create)")
        print("2. Lihat Antrean Aktif (Read Queue)")
        print("3. Panggil Antrean Selanjutnya (Update/Dequeue)")
        print("4. Cari Data Pasien (Searching)")
        print("5. Tampilkan Pasien Urut Usia (Sorting)")
        print("6. Hapus Data Pasien Permanen (Delete)")
        print("7. Keluar Aplikasi")
        print("="*40)
        
        pilihan = input("Pilih menu (1-7): ").strip()
        
        if pilihan == '1':
            id_p = input("Masukkan ID Pasien Baru (cth: PS0006): ").strip()
            nama = input("Masukkan Nama Pasien: ").strip()
            try:
                usia = int(input("Masukkan Usia Pasien: "))
            except ValueError:
                print("[Error] Input usia wajib menggunakan angka!")
                continue
            poli = input("Masukkan Poli Tujuan: ").strip()
            
            if id_p and nama and poli:
                tambah_pasien_baru(id_p, nama, usia, poli)
            else:
                print("[Error] Input tidak boleh kosong, semua kolom wajib diisi!")
                
        elif pilihan == '2':
            tampilkan_antrean_aktif()
            
        elif pilihan == '3':
            panggil_antrean_berikutnya()
            
        elif pilihan == '4':
            id_cari = input("Masukkan ID Pasien yang dicari: ").strip()
            if id_cari:
                cari_pasien_berdasarkan_id(id_cari)
            else:
                print("[Error] Input ID tidak boleh kosong.")
                
        elif pilihan == '5':
            tampilkan_pasien_urut_usia_tertua()
            
        elif pilihan == '6':
            id_hapus = input("Masukkan ID Pasien yang ingin dihapus: ").strip()
            if id_hapus:
                confirm = input(f"Apakah Anda yakin ingin menghapus data {id_hapus}? (y/n): ").lower()
                if confirm == 'y':
                    hapus_data_pasien(id_hapus)
            else:
                print("[Error] Input ID tidak boleh kosong.")
                
        elif pilihan == '7':
            print("\n[Selesai] Keluar dari aplikasi. Terima kasih!")
            break
        else:
            print("\n[Error] Pilihan menu tidak valid. Silakan pilih angka 1 sampai 7.")

if __name__ == "__main__":
    menu_utama()