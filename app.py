import streamlit as st
from datetime import date, timedelta
from pypdf import PdfReader
import re

st.set_page_config(page_title="İnfaz AI", page_icon="⚖️", layout="wide")
st.title("⚖️ İnfaz AI")
st.caption("Hukukçu kontrolünde infaz hesabı ve müddetname kontrol prototipi")

st.warning("Bu uygulama karar destek prototipidir. Suç tarihi, suç türü, özel kanun, tekerrür, mahsup ve geçici hükümler hukukçu tarafından doğrulanmadan sonuç kesin kabul edilmemelidir.")

tab1, tab2 = st.tabs(["📄 Belge Analizi", "🧮 Hesaplama"])

with tab1:
    f = st.file_uploader("UYAP ilamı / müddetname PDF yükle", type=["pdf"])
    if f:
        try:
            reader = PdfReader(f)
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
            st.success(f"{len(reader.pages)} sayfa okundu.")
            dates = sorted(set(re.findall(r"\b\d{2}[./-]\d{2}[./-]\d{4}\b", text)))
            tcks = sorted(set(re.findall(r"\bTCK\s*(?:m\.?|madde)?\s*(\d+(?:/\d+)*)", text, flags=re.I)))
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Bulunan tarihler")
                st.write(dates or "Otomatik tarih bulunamadı.")
            with c2:
                st.subheader("Bulunan TCK atıfları")
                st.write(tcks or "Otomatik TCK maddesi bulunamadı.")
            with st.expander("Çıkarılan metni göster"):
                st.text_area("PDF metni", text, height=350)
        except Exception as e:
            st.error(f"PDF okunamadı: {e}")

with tab2:
    st.subheader("Temel infaz hesabı")
    c1, c2, c3 = st.columns(3)
    with c1:
        baslangic = st.date_input("İnfaza esas başlangıç tarihi", value=date.today())
        yil = st.number_input("Ceza — yıl", 0, 100, 0)
    with c2:
        ay = st.number_input("Ceza — ay", 0, 11, 0)
        gun = st.number_input("Ceza — gün", 0, 364, 0)
    with c3:
        mahsup = st.number_input("Mahsup — gün", 0, 50000, 0)
        oran = st.selectbox("Koşullu salıverme oranı", ["1/2", "2/3", "3/4", "Manuel"])

    manuel = None
    if oran == "Manuel":
        manuel = st.number_input("Manuel oran (%)", 1.0, 100.0, 50.0) / 100

    st.info("Aşağıdaki 365/30 dönüşümü teknik prototip hesabıdır. Gerçek dosyada infaz mevzuatı, suç tarihi, özel hükümler, içtima ve savcılık hesabı ayrıca kontrol edilmelidir.")

    if st.button("Hesapla", type="primary"):
        toplam = int(yil)*365 + int(ay)*30 + int(gun)
        net = max(0, toplam - int(mahsup))
        ratio = manuel if manuel is not None else {"1/2": .5, "2/3": 2/3, "3/4": .75}[oran]
        ks_gun = round(net * ratio)
        ks = baslangic + timedelta(days=ks_gun)
        bihak = baslangic + timedelta(days=net)
        a,b,c = st.columns(3)
        a.metric("Net teknik ceza", f"{net} gün")
        b.metric("Taslak KS tarihi", ks.strftime("%d.%m.%Y"))
        c.metric("Taslak bihakkın", bihak.strftime("%d.%m.%Y"))
        st.error("Sonucu dosyada doğrudan kullanmadan önce ilgili 5275 hükümleri, geçici maddeler, 3713/özel kanunlar, tekerrür ve mahsup yönünden doğrulayın.")
