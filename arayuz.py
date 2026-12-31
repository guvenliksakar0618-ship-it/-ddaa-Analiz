from datetime import datetime, timedelta, timezone
import streamlit as st
import motor

TR_TZ = timezone(timedelta(hours=3))

st.set_page_config(
    page_title="3+ Gol & Kadro Analiz Paneli",
    page_icon="⚽",
    layout="wide",
)


def _önbellek_temizle():
    st.cache_data.clear()
    st.cache_resource.clear()
    for attr in ("_KADRO_TARIHCE", "_GOOGLE_RSS_CACHE", "_MK_DETAY_CACHE", "_ANALIZ_CACHE", "_WEB_CACHE"):
        cache_obj = getattr(motor, attr, None)
        if isinstance(cache_obj, dict):
            cache_obj.clear()


@st.cache_data(ttl=120, show_spinner=False)
def _maclari_getir(tarih_str):
    return motor.gunun_tum_maclarini_cek(tarih_str)


@st.cache_data(ttl=120, show_spinner=False)
def _analiz_getir(mac_json_key, tarih_str, mac_id):
    maclar = motor.gunun_tum_maclarini_cek(tarih_str)
    secili = next((m for m in maclar if str(m.get("id")) == str(mac_id)), None)
    if secili is None and maclar:
        secili = maclar[0]
    if secili is None:
        return None, None
    return secili, motor.gercek_veri_ve_analiz(secili, hizli_mod=False)


def _kadro_farki_bul(onceki_11, guncel_11):
    onceki_set = set(onceki_11 or [])
    guncel_set = set(guncel_11 or [])
    girenler = [x for x in (guncel_11 or []) if x not in onceki_set]
    cikanlar = [x for x in (onceki_11 or []) if x not in guncel_set]
    return girenler, cikanlar


def _takim_isimleri(mac):
    comp = (mac.get("competitions") or [{}])[0]
    comps = comp.get("competitors") or []
    ev = comps[0] if comps else {}
    dep = comps[1] if len(comps) > 1 else {}
    ev_ad = ((ev.get("team") or {}).get("displayName")) or "Ev Sahibi"
    dep_ad = ((dep.get("team") or {}).get("displayName")) or "Deplasman"
    return ev_ad, dep_ad


def main():
    st.title("⚽ Günlük Maç, Kadro & Hakem Analiz Paneli")

    bugun_tr = datetime.now(TR_TZ).date()
    col_t, col_b, col_info = st.columns([1.4, 1.4, 2.2])

    with col_t:
        secilen_tarih = st.date_input("Tarih Seç", value=bugun_tr)
    tarih_str = secilen_tarih.strftime("%Y%m%d")

    with col_b:
        st.write("")
        st.write("")
        if st.button("🔄 Kadro / Hakem Yenile", use_container_width=True):
            _önbellek_temizle()
            st.rerun()

    maclar = _maclari_getir(tarih_str)
    if not maclar:
        st.warning("Seçilen tarih için Nesine / Mackolik bülteninde maç bulunamadı.")
        return

    ligler = sorted({((m.get("league") or {}).get("name") or "Diğer") for m in maclar})
    secili_lig = st.selectbox("Lig Filtresi", ["Tümü"] + ligler)

    filtrelenmis = [
        m for m in maclar
        if secili_lig == "Tümü" or ((m.get("league") or {}).get("name") == secili_lig)
    ]
    if not filtrelenmis:
        filtrelenmis = maclar

    secenek_map = {}
    for m in filtrelenmis:
        ev_ad, dep_ad = _takim_isimleri(m)
        saat = m.get("tr_saat", "--:--")
        lig = (m.get("league") or {}).get("name", "")
        etiket = f"{saat} • {ev_ad} vs {dep_ad} ({lig})"
        secenek_map[etiket] = m

    secili_etiket = st.selectbox("Maç Seç", list(secenek_map.keys()))
    secili_mac = secenek_map[secili_etiket]
    mac_id = str(secili_mac.get("id", ""))

    cache_bust = st.session_state.get("cache_bust", 0)
    mac_obj, sonuc = _analiz_getir(f"{tarih_str}_{mac_id}_{cache_bust}", tarih_str, mac_id)
    if not sonuc:
        st.error("Seçilen maç için analiz verisi oluşturulamadı.")
        return

    ev_ad, dep_ad = _takim_isimleri(mac_obj or secili_mac)

    with col_info:
        st.caption(sonuc.get("kaynak", ""))
        st.caption(f"Kadro Durumu: {sonuc.get('kadro_durum', '-')}")
        st.caption(f"Son Güncelleme: {sonuc.get('kadro_guncelleme', '-')}")

    # Üst Özet Kartları
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("MS 1 Oran", f"{sonuc.get('o1', 0):.2f}")
    k2.metric("MS 0 Oran", f"{sonuc.get('o0', 0):.2f}")
    k3.metric("MS 2 Oran", f"{sonuc.get('o2', 0):.2f}")
    k4.metric("2.5 Üst Beklenti", f"%{sonuc.get('ust25', 0):.1f}")
    k5.metric("Son 6 Maç 3+ Gol", f"%{sonuc.get('son6_ust_orani', 0):.1f}")

    st.divider()

    # Hakem & Hava
    h_col, w_col = st.columns(2)
    with h_col:
        st.subheader("🧑‍⚖️ Hakem Analizi")
        st.write(f"**Hakem:** {sonuc.get('hakem_ad', '-')}")
        st.markdown(sonuc.get("hakem_analiz", ""))
    with w_col:
        st.subheader("⛅ Hava & Tempo")
        st.write(sonuc.get("hava_durum", "-"))
        st.caption(sonuc.get("hava_etki", ""))

    st.divider()

    # Sekmeler: Kadrolar, Sakat/Cezalı, Geçmiş Maçlar, Oran Hareketleri
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Güncel & Önceki İlk 11",
        "🚑 Sakat / Cezalı & Haberler",
        "🕒 Tarih-Saatli Geçmiş Maçlar",
        "📊 Oran & xG Detayları",
    ])

    with tab1:
        ev_11 = sonuc.get("ev_11", [])
        dep_11 = sonuc.get("dep_11", [])
        ev_onceki = sonuc.get("ev_onceki_11", [])
        dep_onceki = sonuc.get("dep_onceki_11", [])

        ev_giren, ev_cikan = _kadro_farki_bul(ev_onceki, ev_11)
        dep_giren, dep_cikan = _kadro_farki_bul(dep_onceki, dep_11)

        if ev_giren or ev_cikan or dep_giren or dep_cikan:
            st.info(
                f"🔄 Kadro Değişikliği Tespit Edildi — "
                f"{ev_ad}: +{len(ev_giren)}/-{len(ev_cikan)} | "
                f"{dep_ad}: +{len(dep_giren)}/-{len(dep_cikan)}"
            )

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"### {ev_ad} — Maça Çıkacak İlk 11")
            for p in ev_11:
                st.write(f"• {p}")
            with st.expander("Bir Önceki Kadro (Karşılaştırma)"):
                for p in ev_onceki:
                    st.write(f"• {p}")
                if ev_giren:
                    st.caption("Girenler: " + ", ".join(ev_giren))
                if ev_cikan:
                    st.caption("Çıkanlar: " + ", ".join(ev_cikan))

        with c2:
            st.markdown(f"### {dep_ad} — Maça Çıkacak İlk 11")
            for p in dep_11:
                st.write(f"• {p}")
            with st.expander("Bir Önceki Kadro (Karşılaştırma)"):
                for p in dep_onceki:
                    st.write(f"• {p}")
                if dep_giren:
                    st.caption("Girenler: " + ", ".join(dep_giren))
                if dep_cikan:
                    st.caption("Çıkanlar: " + ", ".join(dep_cikan))

    with tab2:
        e_col, d_col = st.columns(2)
        with e_col:
            st.markdown(f"### {ev_ad} — Sakat / Cezalı / Eksikler")
            for item in sonuc.get("ev_eksik", []):
                st.write(f"• {item}")
        with d_col:
            st.markdown(f"### {dep_ad} — Sakat / Cezalı / Eksikler")
            for item in sonuc.get("dep_eksik", []):
                st.write(f"• {item}")

        haberler = sonuc.get("haber_ozet", [])
        if haberler:
            st.markdown("### 📰 Google RSS Analiz Notları")
            for h in haberler:
                st.write(f"• {h}")

    with tab3:
        g1, g2, g3 = st.columns(3)
        with g1:
            st.markdown("### Kendi Aralarında (H2H)")
            for m_str in sonuc.get("h2h_son6", []):
                st.write(f"• {m_str}")
        with g2:
            st.markdown(f"### {ev_ad} Son 6 Maç")
            for m_str in sonuc.get("ev_son6", []):
                st.write(f"• {m_str}")
        with g3:
            st.markdown(f"### {dep_ad} Son 6 Maç")
            for m_str in sonuc.get("dep_son6", []):
                st.write(f"• {m_str}")

    with tab4:
        st.write(f"**xG Beklentisi:** {ev_ad} **{sonuc.get('ev_xg', 0):.2f}** — **{sonuc.get('dep_xg', 0):.2f}** {dep_ad}")
        st.write(f"**Öne Çıkan Tercih:** {sonuc.get('banko_ad', '-')} (%{sonuc.get('banko_oran', 0):.1f})")
        for s in sonuc.get("dusen_yazilar", []) + sonuc.get("yukselen_yazilar", []) + sonuc.get("sabit_yazilar", []):
            st.markdown(s)


if __name__ == "__main__":
    main()
