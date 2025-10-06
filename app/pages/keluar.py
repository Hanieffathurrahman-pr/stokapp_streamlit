import streamlit as st
import sqlite3

DB_PATH = "database/inventori.db"

def show():
    st.title("📤 Barang Keluar")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Ambil daftar barang, rak, asal
    cur.execute("SELECT id_barang, nama FROM barang ORDER BY nama;")
    barang_list = cur.fetchall()
    cur.execute("SELECT id_rak, nama_rak FROM rak ORDER BY nama_rak;")
    rak_list = cur.fetchall()
    cur.execute("SELECT id_asal, nama_asal FROM asal_barang ORDER BY nama_asal;")
    asal_list = cur.fetchall()

    with st.form("form_keluar"):
        # Dropdown Barang
        barang_names = [b[1] for b in barang_list]
        selected_barang = st.selectbox("Nama Barang", barang_names)

        # Dropdown Rak
        rak_names = [r[1] for r in rak_list]
        selected_rak = st.selectbox("Rak", rak_names)

        # Dropdown Asal
        asal_names = [a[1] for a in asal_list]
        selected_asal = st.selectbox("Asal Barang", asal_names)

        jumlah = st.number_input("Jumlah Keluar", min_value=1)
        submitted = st.form_submit_button("Simpan")

        if submitted:
            # Ambil ID dari nama yang dipilih
            cur.execute("SELECT id_barang FROM barang WHERE nama=?", (selected_barang,))
            id_barang = cur.fetchone()[0]
            cur.execute("SELECT id_rak FROM rak WHERE nama_rak=?", (selected_rak,))
            id_rak = cur.fetchone()[0]
            cur.execute("SELECT id_asal FROM asal_barang WHERE nama_asal=?", (selected_asal,))
            id_asal = cur.fetchone()[0]

            # Cek stok tersedia
            cur.execute("""
                SELECT 
                    COALESCE(SUM(bm.jumlah),0) - COALESCE(SUM(bk.jumlah),0) AS stok
                FROM barang_masuk bm
                LEFT JOIN barang_keluar bk 
                    ON bm.id_barang = bk.id_barang 
                    AND bm.id_rak = bk.id_rak 
                    AND bm.id_asal = bk.id_asal
                WHERE bm.id_barang=? AND bm.id_rak=? AND bm.id_asal=?;
            """, (id_barang, id_rak, id_asal))
            stok = cur.fetchone()[0]

            if jumlah > stok:
                st.error(f"Stok tidak cukup! Stok tersedia: {stok}")
            else:
                # Insert Barang Keluar
                cur.execute("""
                    INSERT INTO barang_keluar (id_barang, id_rak, id_asal, jumlah)
                    VALUES (?, ?, ?, ?);
                """, (id_barang, id_rak, id_asal, jumlah))
                conn.commit()
                st.success(f"Barang keluar berhasil disimpan ✅ (Stok tersisa: {stok - jumlah})")

    conn.close()

show()
