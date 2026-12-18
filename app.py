import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="ReaksiKu | Organic Reaction Explorer", page_icon="⚗️", layout="wide")

st.markdown("""
<style>
.stApp {background:#F6F9FC;}
[data-testid="stSidebar"] {background:#EAF2F8;}
.hero {background:linear-gradient(120deg,#102D46,#28658C);padding:1.6rem;border-radius:18px;color:white;margin-bottom:1.1rem}
.hero h1 {color:white;margin:0;font-size:2.25rem}
.hero p {color:#DCEBF5;margin:.4rem 0 0}
.panel {background:white;border:1px solid #DCE7F0;border-radius:14px;padding:1rem 1.1rem}
.smallcap {color:#547087;font-size:.83rem}
</style>
""", unsafe_allow_html=True)

REACTIONS = {
    "Substitusi": {
        "SN1": {
            "substrates": ["Alkil halida tersier", "Alkil halida sekunder"],
            "reagents": ["Nukleofil netral (contoh: H₂O)", "Nukleofil lemah"],
            "solvents": ["Pelarut polar protik", "Belum ditentukan"],
            "product": "Produk substitusi: gugus pergi pada karbon digantikan oleh nukleofil. Untuk contoh hidrolisis alkil halida, produk umumnya alkohol.",
            "mechanism": "Secara konseptual, gugus pergi terlepas terlebih dahulu dan membentuk intermediat karbokation. Nukleofil kemudian menyerang pusat karbon tersebut. Jalur ini dapat memungkinkan penataan ulang karbokation.",
            "note": "SN1 umumnya lebih sesuai dibahas untuk substrat yang dapat menstabilkan karbokation. Campuran produk stereokimia dapat terbentuk."
        },
        "SN2": {
            "substrates": ["Metil halida", "Alkil halida primer", "Alkil halida sekunder"],
            "reagents": ["Nukleofil kuat (contoh konseptual: OH⁻)", "Nukleofil bermuatan negatif"],
            "solvents": ["Pelarut polar aprotik", "Belum ditentukan"],
            "product": "Produk substitusi: nukleofil menggantikan gugus pergi pada atom karbon.",
            "mechanism": "Reaksi berlangsung secara satu tahap melalui serangan dari sisi berlawanan terhadap gugus pergi. Pembentukan ikatan baru dan pemutusan ikatan lama terjadi secara bersamaan, dengan inversi konfigurasi pada pusat kiral yang bereaksi.",
            "note": "Hambatan sterik substrat memengaruhi kemudahan jalur SN2. Ini merupakan prediksi konseptual, bukan jaminan hasil eksperimen."
        }
    },
    "Adisi": {
        "Adisi elektrofilik pada alkena": {
            "substrates": ["Alkena simetris", "Alkena tidak simetris"],
            "reagents": ["HX (contoh konseptual)", "Air dalam konteks hidrasi berkatalis asam"],
            "solvents": ["Pelarut polar", "Lingkungan berair", "Belum ditentukan"],
            "product": "Ikatan rangkap C=C berubah menjadi ikatan tunggal dan dua bagian pereaksi ditambahkan ke atom-atom karbon bekas ikatan rangkap.",
            "mechanism": "Ikatan π yang kaya elektron berinteraksi dengan komponen elektrofilik. Intermediat kemudian berinteraksi dengan nukleofil sehingga terbentuk ikatan σ baru.",
            "note": "Orientasi produk dapat dipengaruhi struktur alkena dan kondisi reaksi. Regioselektivitas tidak boleh disimpulkan tanpa konteks yang cukup."
        },
        "Adisi nukleofilik pada karbonil": {
            "substrates": ["Aldehida", "Keton"],
            "reagents": ["Nukleofil karbon (model umum)", "Nukleofil hidrogen (model umum)"],
            "solvents": ["Pelarut polar", "Belum ditentukan"],
            "product": "Nukleofil ditambahkan ke karbon karbonil; ikatan C=O berubah menjadi ikatan C–O dalam bentuk produk adisi yang sesuai.",
            "mechanism": "Nukleofil menyerang karbon karbonil yang bersifat elektrofilik. Elektron π pada C=O bergeser ke oksigen, kemudian intermediat dapat mengalami protonasi.",
            "note": "Jenis nukleofil dan kondisi asam/basa menentukan bentuk produk akhir."
        }
    },
    "Redoks": {
        "Oksidasi alkohol": {
            "substrates": ["Alkohol primer", "Alkohol sekunder"],
            "reagents": ["Oksidator (kategori umum)", "Sistem oksidasi selektif (kategori umum)"],
            "solvents": ["Tidak ditentukan", "Pelarut yang kompatibel dengan sistem"],
            "product": "Alkohol primer dapat teroksidasi menjadi aldehida atau asam karboksilat bergantung sistem; alkohol sekunder umumnya menjadi keton.",
            "mechanism": "Secara umum terjadi peningkatan tingkat oksidasi karbon yang mengikat oksigen, disertai perubahan ikatan C–O dan/atau C–H.",
            "note": "Produk tepat bergantung pada kekuatan dan selektivitas sistem oksidasi. Aplikasi ini tidak memberikan resep atau kondisi operasional."
        },
        "Reduksi gugus karbonil": {
            "substrates": ["Aldehida", "Keton"],
            "reagents": ["Agen pereduksi (kategori umum)"],
            "solvents": ["Pelarut protik yang kompatibel", "Belum ditentukan"],
            "product": "Aldehida dapat direduksi menjadi alkohol primer, sedangkan keton dapat direduksi menjadi alkohol sekunder.",
            "mechanism": "Pusat karbon karbonil menerima ekuivalen hidrogen/elektron sehingga ikatan C=O dikonversi menjadi gugus alkohol setelah tahap protonasi yang sesuai.",
            "note": "Pemilihan agen pereduksi menentukan selektivitas dan kompatibilitas gugus fungsi."
        }
    },
    "Eliminasi": {
        "E1": {
            "substrates": ["Alkil halida tersier", "Alkil halida sekunder"],
            "reagents": ["Basa lemah atau medium yang mendukung eliminasi"],
            "solvents": ["Pelarut polar protik", "Belum ditentukan"],
            "product": "Alkena terbentuk melalui pelepasan gugus pergi dan atom hidrogen dari karbon bersebelahan.",
            "mechanism": "Gugus pergi lepas terlebih dahulu membentuk karbokation. Basa kemudian mengambil proton beta sehingga terbentuk ikatan rangkap C=C.",
            "note": "Jalur E1 dapat bersaing dengan SN1. Struktur substrat dan kondisi memengaruhi distribusi produk."
        },
        "E2": {
            "substrates": ["Alkil halida primer", "Alkil halida sekunder", "Alkil halida tersier"],
            "reagents": ["Basa kuat (kategori umum)"],
            "solvents": ["Belum ditentukan", "Medium yang sesuai dengan substrat dan basa"],
            "product": "Alkena terbentuk ketika proton beta diambil dan gugus pergi terlepas dalam satu tahap.",
            "mechanism": "Pengambilan proton beta dan pelepasan gugus pergi berlangsung serentak. Geometri antiperiplanar umumnya mendukung jalur E2.",
            "note": "Orientasi geometri dan struktur substrat penting dalam menentukan alkena yang terbentuk."
        }
    }
}

if "history" not in st.session_state:
    st.session_state.history = []

st.markdown("""
<div class="hero">
<h1>⚗️ ReaksiKu</h1>
<p>Organic Reaction Explorer • Kelompok 7</p>
<p>Media pembelajaran untuk memahami kategori, prediksi produk, dan mekanisme reaksi organik.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚗️ ReaksiKu")
    st.caption("Kelompok 7")
    page = st.radio("Navigasi", ["Beranda", "Eksplorasi Reaksi", "Panduan Reaksi", "Riwayat"])
    st.divider()
    st.caption("Versi edukasi 1.0")

if page == "Beranda":
    st.subheader("Selamat datang di ReaksiKu")
    st.write("ReaksiKu membantu mempelajari empat kategori reaksi kimia organik fundamental melalui pemilihan subtipe, kelas substrat, pereaksi/katalis konseptual, dan lingkungan pelarut.")
    cols = st.columns(4)
    for col, (name, desc, icon) in zip(cols, [
        ("Substitusi","Penggantian gugus","🔁"),
        ("Adisi","Penambahan pada ikatan rangkap/gugus polar","➕"),
        ("Redoks","Perubahan tingkat oksidasi","⚡"),
        ("Eliminasi","Pelepasan gugus membentuk ikatan rangkap","↗️")
    ]):
        with col:
            st.markdown(f'<div class="panel"><div style="font-size:1.7rem">{icon}</div><b>{name}</b><p class="smallcap">{desc}</p></div>', unsafe_allow_html=True)
    st.info("Pilih menu Eksplorasi Reaksi untuk melihat prediksi produk dan penjelasan mekanisme berdasarkan contoh konseptual yang tersedia.")

elif page == "Eksplorasi Reaksi":
    st.subheader("Eksplorasi dan prediksi reaksi")
    st.warning("Mode pembelajaran: hasil merupakan prediksi kualitatif untuk contoh umum, bukan jaminan hasil eksperimen atau panduan prosedur sintesis.")
    category = st.selectbox("1. Pilih kategori reaksi", list(REACTIONS.keys()))
    subtype = st.selectbox("2. Pilih subtipe reaksi", list(REACTIONS[category].keys()))
    data = REACTIONS[category][subtype]
    c1, c2 = st.columns(2)
    with c1:
        substrate = st.selectbox("3. Kelas substrat", data["substrates"])
        reagent = st.selectbox("4. Pereaksi / katalis (kategori)", data["reagents"])
    with c2:
        solvent = st.selectbox("5. Kondisi pelarut", data["solvents"])
        st.markdown('<div class="panel"><b>Ringkasan pilihan</b><p class="smallcap">Kategori dan pilihan di atas digunakan untuk menampilkan uraian reaksi yang relevan.</p></div>', unsafe_allow_html=True)
    if st.button("TAMPILKAN PREDIKSI", type="primary", use_container_width=True):
        st.markdown("### Hasil eksplorasi")
        st.markdown("#### Prediksi produk utama")
        st.success(data["product"])
        st.markdown("#### Jalur mekanisme secara ringkas")
        st.write(data["mechanism"])
        st.markdown("#### Faktor yang perlu diperhatikan")
        st.info(data["note"])
        st.markdown("#### Parameter yang dipilih")
        st.write(f"**Kategori:** {category}  \n**Subtipe:** {subtype}  \n**Substrat:** {substrate}  \n**Pereaksi/katalis:** {reagent}  \n**Pelarut:** {solvent}")
        st.session_state.history.insert(0, {
            "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Kategori": category, "Subtipe": subtype, "Substrat": substrate,
            "Pereaksi/katalis": reagent, "Pelarut": solvent,
            "Prediksi": data["product"]
        })
        st.session_state.history = st.session_state.history[:50]

elif page == "Panduan Reaksi":
    st.subheader("Panduan kategori reaksi organik")
    guides = {
        "Substitusi": "Satu gugus pada molekul digantikan oleh gugus lain. SN1 berlangsung melalui intermediat karbokation, sedangkan SN2 berlangsung dalam satu tahap dengan serangan nukleofil.",
        "Adisi": "Atom atau gugus ditambahkan pada ikatan rangkap atau pusat tak jenuh. Contohnya adisi elektrofilik pada alkena dan adisi nukleofilik pada karbonil.",
        "Redoks": "Reaksi melibatkan perubahan tingkat oksidasi. Dalam kimia organik, contoh umum adalah oksidasi alkohol dan reduksi aldehida/keton.",
        "Eliminasi": "Dua atom atau gugus dilepaskan dari atom berdekatan sehingga terbentuk ikatan rangkap. E1 berlangsung melalui karbokation, sedangkan E2 berlangsung serentak."
    }
    for title, desc in guides.items():
        with st.expander(title):
            st.write(desc)
    st.caption("Materi disederhanakan untuk pengantar. Detail mekanisme dapat berbeda sesuai struktur, substituen, dan lingkungan reaksi.")

else:
    st.subheader("Riwayat eksplorasi")
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Download riwayat CSV", df.to_csv(index=False).encode("utf-8"), "riwayat_reaksiku.csv", "text/csv")
        if st.button("Hapus riwayat"):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("Belum ada eksplorasi reaksi pada sesi ini.")

st.divider()
st.caption("ReaksiKu • Kelompok 7 • Media pembelajaran kimia organik. Prediksi bersifat edukatif dan perlu diverifikasi dengan literatur kimia yang relevan.")
