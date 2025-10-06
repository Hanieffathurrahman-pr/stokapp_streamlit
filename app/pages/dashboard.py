import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode
from database import get_connection
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# --- Koneksi database ---
conn = get_connection()

# --- Load data ---
barangMasuk = pd.read_sql("SELECT * FROM barang_masuk ORDER BY id_barang DESC", conn)

st.title("📦 Data Barang Masuk")
st.markdown("Gunakan filter di bawah ini untuk menyaring data yang tampil.")

#visualisasi
if barangMasuk.empty:
    st.warning("Belum ada data barang masuk di database.")
    st.stop()

# Pastikan tanggal jadi datetime
barangMasuk["tanggal"] = pd.to_datetime(barangMasuk["tanggal"] , errors="coerce")

# --- PILIH FILTER ---
col1, col2 = st.columns(2)
with col1:
    kategori_list = barangMasuk["kategori"].dropna().unique().tolist()
    kategori_filter = st.multiselect("🏷️ Pilih Kategori", options=kategori_list, default=kategori_list)
with col2:
    date_min, date_max = barangMasuk["tanggal"].min(), barangMasuk["tanggal"].max()
    tgl_filter = st.date_input("📅 Rentang Tanggal", [date_min, date_max])

# --- FILTER DATA ---
filtered_df = barangMasuk.copy()
if kategori_filter:
    filtered_df = filtered_df[filtered_df["kategori"].isin(kategori_filter)]
if len(tgl_filter) == 2:
    start, end = tgl_filter
    filtered_df = filtered_df[(filtered_df["tanggal"] >= pd.Timestamp(start)) & (filtered_df["tanggal"] <= pd.Timestamp(end))]

# --- STATISTIK RINGKAS ---
st.subheader("📊 Statistik Ringkas")
colA, colB, colC = st.columns(3)
with colA:
    st.metric("Total Barang Masuk", f"{filtered_df['jumlah'].sum():,}")
with colB:
    st.metric("Total Jenis Barang", filtered_df["nama_barang"].nunique())
with colC:
    st.metric("Kategori Aktif", filtered_df["kategori"].nunique())

st.divider()

# --- 1️⃣ Grafik Jumlah per Kategori ---
with st.container(border=True):
    colPerkategori, colTren, colTop = st.columns(3)
    with colPerkategori:
        # --- GRAFIK 1: Jumlah Barang per Kategori (pakai legenda saja) ---
        st.markdown("### 🏷️ Jumlah Barang Masuk per Kategori")

        kategori_data = filtered_df.groupby("kategori")["jumlah"].sum().sort_values(ascending=False)
        fig1, ax1 = plt.subplots(figsize=(3.5, 3))
        bars = ax1.bar(kategori_data.index, kategori_data.values, color=["#2E86AB", "#F6C85F", "#6FB98F", "#9B59B6", "#E74C3C"])

        # Hapus label sumbu biar clean
        ax1.set_xlabel("")
        ax1.set_ylabel("")
        ax1.set_xticks([])
        ax1.set_title("")
        ax1.legend(bars, kategori_data.index, title="Kategori", fontsize=8, loc="upper right", frameon=False)
        st.pyplot(fig1)


     

    # --- 2️⃣ Grafik Tren Waktu ---
    with colTren:
        st.subheader("📈 Tren Barang Masuk Berdasarkan Tanggal")
        time_data = (
            filtered_df.groupby(filtered_df["tanggal"].dt.date)["jumlah"]
            .sum()
            .sort_index()
        )

        # --- GRAFIK TREND: hanya tanggal ---
        fig2, ax2 = plt.subplots(figsize=(3.5, 3))
        ax2.plot(time_data.index, time_data.values, marker="o", linestyle="-")

        # Format sumbu X agar hanya tampil tanggal (tanpa jam)
        ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax2.xaxis.set_major_locator(mdates.AutoDateLocator())

        plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")

        ax2.set_ylabel("Jumlah Barang")
        ax2.set_xlabel("Tanggal")
        ax2.set_title("📅 Pergerakan Barang Masuk dari Waktu ke Waktu")
        ax2.grid(True, alpha=0.3)
        st.pyplot(fig2)



    # --- 3️⃣ Top 5 Barang ---
    with colTop:
        st.subheader("🥇 Top 5 Barang dengan Jumlah Masuk Terbanyak")
        top_barang = (
            filtered_df.groupby("nama_barang")["jumlah"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )

        fig3, ax3 = plt.subplots()
        top_barang.plot(kind="barh", ax=ax3, color="skyblue")
        ax3.invert_yaxis()
        ax3.set_xlabel("Jumlah Masuk")
        ax3.set_title("Top 5 Barang Paling Banyak Masuk")
        st.pyplot(fig3)



#data
# --- FILTER AREA ---
col1, col2, col3 = st.columns(3)
with col1:
    nama_filter = st.text_input("🔍 Cari Nama Barang", placeholder="misal: gula")
with col2:
    kategori_filter = st.text_input("🏷️ Kategori", placeholder="misal: minuman seduh")
with col3:
    tgl_range = st.date_input("📅 Rentang Tanggal", [])

# --- PROSES FILTER ---
df_filtered = barangMasuk.copy()

if nama_filter:
    df_filtered = df_filtered[df_filtered["nama_barang"].str.contains(nama_filter, case=False, na=False)]

if kategori_filter:
    df_filtered = df_filtered[df_filtered["kategori"].str.contains(kategori_filter, case=False, na=False)]

if len(tgl_range) == 2:
    start_date, end_date = tgl_range
    df_filtered["tanggal"] = pd.to_datetime(df_filtered["tanggal"])
    df_filtered = df_filtered[(df_filtered["tanggal"] >= pd.Timestamp(start_date)) & (df_filtered["tanggal"] <= pd.Timestamp(end_date))]

# --- GRID CONFIG ---
gb = GridOptionsBuilder.from_dataframe(df_filtered)
gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=10)
gb.configure_default_column(
    resizable=False,
    editable=False,
    sortable=True,
    filter=True,
    cellStyle={"lineHeight": "30px"}
)
gb.configure_grid_options(domLayout="normal")

grid_options = gb.build()

# --- TOMBOL AKSI ---
colA, colB = st.columns([6,1])
with colA:
    if st.button("🔄 Refresh"):
        st.rerun()
with colB:
    file_name = f"data_barang_masuk_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df_filtered.to_excel(file_name, index=False)
    with open(file_name, "rb") as f:
        st.download_button("Klik untuk Unduh", f, file_name, mime="application/vnd.ms-excel")

# --- TABEL AGGRID ---
AgGrid(
    df_filtered,
    gridOptions=grid_options,
    height=420,
    fit_columns_on_grid_load=True,
    update_mode=GridUpdateMode.NO_UPDATE,
    theme="dark",
)
