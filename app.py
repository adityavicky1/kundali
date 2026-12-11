"""
Kundali website (Streamlit)
Run locally:   streamlit run app.py
"""
import datetime as dt
import os
import tempfile

import streamlit as st
import streamlit.components.v1 as components

from kundali_tool import CITIES, build_data, render_html, html_to_pdf

st.set_page_config(page_title="जन्म कुंडली", page_icon="🕉️", layout="centered")

# Optional: set BRAND in Streamlit secrets / env to print the astrologer's name on every report
def _default_brand():
    if os.environ.get("BRAND"):
        return os.environ["BRAND"]
    try:
        return st.secrets.get("BRAND", "")
    except Exception:  # no secrets file
        return ""


DEFAULT_BRAND = _default_brand()

st.markdown("<h1 style='text-align:center;color:#8b1a1a'>🕉️ जन्म कुंडली</h1>", unsafe_allow_html=True)
st.caption("जन्म विवरण भरें और हिंदी कुंडली PDF डाउनलोड करें")

city_names = sorted({c.title() for c in CITIES})
OTHER = "अन्य स्थान (अक्षांश/देशांतर डालें)"

with st.form("kundali"):
    name = st.text_input("नाम", placeholder="जैसे: राम कुमार")
    c1, c2 = st.columns(2)
    with c1:
        bdate = st.date_input("जन्म तिथि", value=dt.date(1990, 1, 1),
                              min_value=dt.date(1900, 1, 1), max_value=dt.date.today(),
                              format="DD/MM/YYYY")
    with c2:
        btime = st.time_input("जन्म समय", value=dt.time(12, 0), step=60)
    city = st.selectbox("जन्म स्थान", city_names + [OTHER],
                        index=city_names.index("Patna") if "Patna" in city_names else 0)
    c3, c4, c5 = st.columns(3)
    with c3:
        lat = st.number_input("अक्षांश (N) – केवल अन्य स्थान", value=25.59, format="%.4f")
    with c4:
        lon = st.number_input("देशांतर (E) – केवल अन्य स्थान", value=85.14, format="%.4f")
    with c5:
        tz = st.number_input("UTC अंतर (घंटे)", value=5.5, step=0.5)
    other_place = st.text_input("अन्य स्थान का नाम (केवल 'अन्य' चुनने पर)")
    brand = st.text_input("ज्योतिषी / केंद्र का नाम और संपर्क (रिपोर्ट पर छपेगा)", value=DEFAULT_BRAND)
    submitted = st.form_submit_button("कुंडली बनाएँ", type="primary", use_container_width=True)

if submitted:
    if not name.strip():
        st.error("कृपया नाम भरें।")
        st.stop()
    if city == OTHER:
        place, plat, plon = (other_place.strip() or "—"), lat, lon
    else:
        place = city
        plat, plon = CITIES[city.lower()]
    birth = dt.datetime.combine(bdate, btime)

    with st.spinner("कुंडली बन रही है..."):
        data = build_data(name.strip(), birth, tz, plat, plon, place)
        html = render_html(data, brand.strip())
        pdf_bytes = None
        with tempfile.TemporaryDirectory() as tmp:
            hp, pp = os.path.join(tmp, "k.html"), os.path.join(tmp, "k.pdf")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(html)
            try:
                if html_to_pdf(hp, pp):
                    with open(pp, "rb") as f:
                        pdf_bytes = f.read()
            except Exception:
                pdf_bytes = None

    fname = f"Kundali_{name.strip().replace(' ', '_')}"
    d1, d2 = st.columns(2)
    with d1:
        if pdf_bytes:
            st.download_button("📄 PDF डाउनलोड करें", pdf_bytes, fname + ".pdf",
                               "application/pdf", use_container_width=True)
        else:
            st.info("सर्वर पर PDF नहीं बन सका — HTML डाउनलोड करके ब्राउज़र से Print → Save as PDF करें।")
    with d2:
        st.download_button("🌐 HTML डाउनलोड करें", html.encode("utf-8"), fname + ".html",
                           "text/html", use_container_width=True)

    st.subheader("पूर्वावलोकन")
    components.html(html, height=1500, scrolling=True)
