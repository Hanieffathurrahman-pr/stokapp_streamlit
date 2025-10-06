import streamlit as st
from st_aggrid import AgGrid, GridOptionsBuilder, GridUpdateMode
from database import get_connection
import pandas as pd

# --- Koneksi database ---
conn = get_connection()

# --- Load data ---
barangMasuk = pd.read_sql("SELECT * FROM data_stock ORDER BY id_stock DESC", conn)

st.title("📦 Data Barang Masuk")
st.markdown("Menampilkan data barang masuk terbaru (maksimal 10 per halaman)")

# --- Konfigurasi AgGrid ---
gb = GridOptionsBuilder.from_dataframe(barangMasuk)
gb.configure_pagination(paginationAutoPageSize=False, paginationPageSize=5)  # tampilkan 10 baris per halaman
gb.configure_default_column(
    resizable=False,       # kolom tidak bisa diubah lebarnya
    editable=False,        # non-editable
    sortable=True,         # masih bisa disortir
    filter=True,           # masih bisa difilter
    cellStyle={"lineHeight": "30px"}  # jarak antar baris lebih lebar
)
gb.configure_grid_options(domLayout="normal")  # layout stabil, tidak auto-expand

grid_options = gb.build()

# --- Tampilkan AgGrid ---
AgGrid(
    barangMasuk,
    gridOptions=grid_options,
    height=240,
    fit_columns_on_grid_load=True,
    update_mode=GridUpdateMode.NO_UPDATE,
    theme="streamlit",  # bisa diganti: "alpine", "balham", "material"
)
