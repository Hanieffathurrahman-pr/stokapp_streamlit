import streamlit as st
import subprocess
import sys

st.title("Pip installer Package")
package = st.text_input("Masukan Nama Library yang ingin di install")

if st.button("install"):
    if package.strip() != "":
        st.write(f"Sedang menginstall package: {package}")

        try:
            result = subprocess.run(
                [sys.executable,"-m","pip","install",package],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                st.success(f"Library {package} berhasil di install")
                st.text(result.stdout)
            else:
                st.error(f"gagal menginstall library {package}")
                st.text(result.stdout)
        except Exception as e:
            st.error(f'error {e}')
    else:
        st.write(f"harap masukan nama library terlebih dahulu")