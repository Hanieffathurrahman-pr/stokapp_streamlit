import streamlit as st

st.set_page_config(page_title="Inventori", page_icon="📦", layout="wide")

# List pages
pages = [
    st.Page('pages/dashboard.py', title="Dashboard", icon="📊"),
    st.Page('pages/masuk.py', title="Barang Masuk", icon="📥"),
    st.Page('pages/keluar.py', title="Barang Keluar", icon="📤"),
    st.Page('pages/stok.py', title="Persediaan", icon="📦"),
]

# Navigation
pg = st.navigation(pages)
pg.run()
