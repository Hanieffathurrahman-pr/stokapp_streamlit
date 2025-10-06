import sqlite3

DB_PATH = "inventori.db"

def get_connection():
    """Membuat koneksi ke database SQLite"""
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    """Buat tabel jika belum ada"""
    conn = get_connection()
    cur = conn.cursor()

    # Barang masuk
    cur.execute("""
    CREATE TABLE IF NOT EXISTS barang_masuk(
        id_barang INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_barang text,
        jumlah int,
        harga_barang float,
        kategori text,
        tanggal text 
    );
    """)

    # data stok
    cur.execute("""
    CREATE TABLE IF NOT EXISTS data_stock (
        id_stock integer primary key autoincrement,
        nama_barang text,
        jumlah_stock int,
        jumlah_masuk int,
        jumlah_keluar int,
        harga_beli float,
        harga_jual int,
        kategori text, 
        tanggal timestamp default current_timestamp
    );
    """)

    # barang keluar
    cur.execute("""
    CREATE TABLE IF NOT EXISTS barang_keluar(
        id_rak INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_barang text,
        tanggal text,
        jumlah int,
        harga float,
        kategori text
    );
    """)

    conn.commit()
    conn.close()
    print("Database siap dan tabel dibuat ✅")

# Jalankan init_db saat import pertama kali
init_db()
