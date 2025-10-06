import streamlit as st
import os
from database import get_connection
from datetime import date

IMG_FOLDER = "images/"
if not os.path.exists(IMG_FOLDER):
    os.makedirs(IMG_FOLDER)

st.title("📥 Barang Masuk")
st.markdown("### 📦 Barang Masuk")
st.markdown("**📋 Input Data Barang Masuk**")

# --- Database ---
conn = get_connection()
cur = conn.cursor()

# --- Load Data ---
cur.execute("SELECT id_stock, nama_barang FROM data_stock ORDER BY nama_barang;")
barang_list = cur.fetchall()
cur.execute("SELECT DISTINCT kategori FROM data_stock ORDER BY kategori;")
kategori_list = cur.fetchall()

# --- Siapkan daftar untuk dropdown ---
barang_names = [b[1] for b in barang_list] + ["➕ Tambah Baru"]
kategori_names = [k[0] for k in kategori_list] + ["➕ Tambah Baru"]

# --- Inisialisasi state ---
defaults = {
    "barang_baru": "",
    "kategori_baru": "",
    "jumlah": 1,
    "harga": "",
    "selected_barang": barang_names[0] if barang_names else "➕ Tambah Baru",
    "selected_kategori": kategori_names[0] if kategori_names else "➕ Tambah Baru",
    "tanggal": date.today(),
    "reset_form": False,
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)

# --- RESET HANDLER ---
if st.session_state.get("reset_form", False):
    for k, v in defaults.items():
        if k != "reset_form":  # jangan reset flag-nya sendiri dulu
            st.session_state[k] = v
    st.session_state["reset_form"] = False
    # lanjut ke run berikutnya tanpa error
    st.rerun()

# --- Form ---
with st.container():
    col1, col2 = st.columns(2)
    with col1:
        selected_barang = st.selectbox("Nama Barang", barang_names, key="selected_barang")
        if selected_barang == "➕ Tambah Baru":
            barang_baru = st.text_input("Barang Baru", key="barang_baru")
        else:
            barang_baru = selected_barang

        jumlah = st.number_input("Jumlah Masuk", min_value=1, key="jumlah")

    with col2:
        selected_kategori = st.selectbox("Kategori", kategori_names, key="selected_kategori")
        if selected_kategori == "➕ Tambah Baru":
            kategori_baru = st.text_input("Kategori Baru", key="kategori_baru")
        else:
            kategori_baru = selected_kategori

        harga = st.text_input("Harga Satuan", key="harga")

    tanggal = st.date_input("Tanggal", value=st.session_state["tanggal"], key="tanggal", format="YYYY/MM/DD")

# --- Tombol Simpan ---
submitted = st.button("💾 Simpan")

if submitted:
    nama_barang = barang_baru if selected_barang == "➕ Tambah Baru" else selected_barang
    nama_kategori = kategori_baru if selected_kategori == "➕ Tambah Baru" else selected_kategori

    try:
        # Pastikan harga berupa angka
        harga_value = float(harga) if harga else 0.0

        # Insert ke tabel barang_masuk
        cur.execute("""
            INSERT INTO barang_masuk (nama_barang, jumlah, harga_barang, kategori, tanggal)
            VALUES (?, ?, ?, ?, ?)
        """, (nama_barang, jumlah, harga_value, nama_kategori, str(tanggal)))

        # Cek apakah barang sudah ada di stok
        cur.execute("SELECT jumlah_stock FROM data_stock WHERE nama_barang = ?", (nama_barang,))
        existing = cur.fetchone()

        if existing:
            cur.execute("""
                UPDATE data_stock
                SET jumlah_stock = jumlah_stock + ?, jumlah_masuk = jumlah_masuk + ?
                WHERE nama_barang = ?
            """, (jumlah, jumlah, nama_barang))
        else:
            cur.execute("""
                INSERT INTO data_stock (nama_barang, jumlah_stock, jumlah_masuk, jumlah_keluar, harga_beli, kategori, tanggal)
                VALUES (?, ?, ?, 0, ?, ?, ?)
            """, (nama_barang, jumlah, jumlah, harga_value, nama_kategori, str(tanggal)))

        conn.commit()
        

        # --- Set flag reset untuk run berikutnya ---
        st.session_state["reset_form"] = True
        st.rerun()
        st.success("✅ Data udah disimpan")

    except Exception as e:
        conn.rollback()
        st.error(f"❌ Terjadi kesalahan: {e}")
