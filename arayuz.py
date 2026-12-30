import streamlit as st
from datetime import datetime
from motor import LIGLER, maclari_cek, gercek_veri_ve_analiz, tr_saati_bul

st.set_page_config(page_title="AI Canlı Baskı Radarı", page_icon="📡", layout="wide")

if "giris_yapildi" not in st.session_state:
    st.session_state["giris_yapildi"] = False

if not st.session_state["giris_yapildi"]:
    st.title("🔒 Özel Erişim Paneli")
    girilen_sifre = st.text_input("Sisteme girmek için özel şifreyi girin:", type="password")
    if st.button("Giriş Yap", type="primary"):
        if girilen_sifre == "75062506":
            st.session_state["giris_yapildi"] = True
            st.rerun()
        else:
            st.error("❌ Hatalı şifre!")
    st.stop()

st.markdown("""
<style>
    .stApp { background-color: #0b0f17; color: #e2e8f0; }
    .radar-kart {
        background-color: #131924;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 16px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.4);
    }
    .baski-bar-arkaplan {
        width: 100%;
        height: 10px;
        background-color: #242f42;
        border-radius: 6px;
        overflow: hidden;
        display: flex;
        margin: 10px 0;
    }
    .sinyal-kutu {
        background-color: #1b2332;
        padding: 10px 14px;
        border-radius: 8px;
        font-size: 14px;
        margin-top: 8px;
        font-weight: 500;
    }
    .gol-rozet {
        background-color: rgba(255, 59, 92, 0.15);
        border: 1px solid #ff3b5c;
        color: #ff6b84;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def baski_karti_ciz(dk_metin, lig_ad, ev_ad, dep_ad, skor_metin, ev_yuzde, dep_yuzde, gol_beklenti, ev_ozet, dep_ozet):
    ev_baskin = ev_yuzde >= dep_yuzde
    cerceve_renk = "#00ff88" if ev_baskin else "#ff3b5c"
    baskin_takim = ev_ad if ev_baskin else dep_ad
    baskin_yuzde = ev_yuzde if ev_baskin else dep_yuzde

    if baskin_yuzde >= 62:
        sinyal_mesaj = f"⚽ <b>{baskin_takim}</b> ceza sahasına ağır baskı kurdu, <b>gol an meselesi!</b>"
    else:
        sinyal_mesaj = f"⏳ Maç dengeli ilerliyor, <b>{baskin_takim}</b> hafif üstünlük kurmuş durumda."

    html_kod = f"""
    <div class="radar-kart" style="border: 1.5px solid {cerceve_renk};">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <div>
                <span style="color:#ff6b84; font-weight:bold;">● {dk_metin}</span>
                <span style="color:#94a3b8; margin-left:12px; font-size:14px;">{lig_ad}</span>
            </div>
            <span class="gol-rozet">🔥 %{gol_beklenti:.0f} GOL BEKLENTİSİ</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin:12px 0;">
            <div style="font-size:17px; font-weight:bold; line-height:1.6;">
                🏠 {ev_ad}<br>✈️ {dep_ad}
            </div>
            <div style="background:#1e2636; padding:8px 16px; border-radius:10px; font-size:20px; font-weight:bold;">
                {skor_metin}
            </div>
        </div>
        <div style="display:flex; justify-content:space-between; font-weight:bold; font-size:15px;">
            <span style="color:#00ff88;">Ev %{ev_yuzde:.0f}</span>
            <span style="color:#ff3b5c;">%{dep_yuzde:.0f} Dep</span>
        </div>
        <div class="baski-bar-arkaplan">
            <div style="width:{ev_yuzde}%; background-color:#00ff88;"></div>
            <div style="width:{dep_yuzde}%; background-color:#ff3b5c;"></div>
        </div>
        <div style="font-size:12px; color:#94a3b8; margin-bottom:6px;">
            {ev_ozet} &nbsp;|&nbsp; {dep_ozet}
        </div>
        <div class="sinyal-kutu" style="border-left: 4px solid {cerceve_renk};">
            {sinyal_mesaj}
        </div>
    </div>
    """
    st.markdown(html_kod, unsafe_allow_html=True)
st.title("📡 AI Canlı Baskı Radarı & Maç Analiz")
sekme1, sekme2 = st.tabs(["🎯 Tek Maç Analizi", "📡 AI Canlı Baskı Radarı"])

with sekme1:
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        secilen_tarih = st.date_input("📅 Tarih Seçin:", datetime.now())
    with col_s2:
        lig_adi = st.selectbox("🏆 Lig Seçin:", list(LIGLER.keys()))

    tarih_str = secilen_tarih.strftime("%Y%m%d")
    lig_bilgi = LIGLER[lig_adi]
    maclar = maclari_cek(lig_bilgi, tarih_str)

    if not maclar:
        st.warning("Bu tarihte seçili kategoride maç bulunamadı.")
    else:
        secenekler = {}
        for m in maclar:
            saat_tr = tr_saati_bul(m)
            durum_kod = m["status"]["type"]["state"]
            if durum_kod == "pre":
                durum_etiket = f"🕒 Saat {saat_tr}"
            elif durum_kod == "in":
                durum_etiket = f"🔴 CANLI ({m['status']['type']['shortDetail']})"
            else:
                durum_etiket = f"✅ Bitti ({saat_tr})"

            l_ad = m.get("league", {}).get("name", "")
            etiket = f"[{durum_etiket}] ({l_ad}) {m['name']}" if l_ad else f"[{durum_etiket}] {m['name']}"
            secenekler[etiket] = m

        secim = st.selectbox("⚽ Analiz Edilecek Maçı Seçin:", list(secenekler.keys()))
        mac = secenekler[secim]

        comp = mac["competitions"][0]
        ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
        dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

        ev = ev_t["team"]["displayName"]
        dep = dep_t["team"]["displayName"]
        skor = f"{ev_t.get('score', '0')} - {dep_t.get('score', '0')}"
        durum = mac["status"]["type"]["state"]
        dk_detay = mac["status"]["type"]["shortDetail"]
        lig_baslik = mac.get("league", {}).get("name", lig_adi)
        mac_saat = tr_saati_bul(mac)

        sonuc = gercek_veri_ve_analiz(mac, lig_bilgi)

        st.caption(f"📅 {secilen_tarih.strftime('%d.%m.%Y')} | 🕒 Başlama Saati (TSİ): {mac_saat} | {sonuc['kaynak']}")
        c1, c2 = st.columns(2)
        c1.info(f"🏠 **{ev}** | {sonuc['ev_form']} | xG: **{sonuc['ev_xg']:.2f}**")
        c2.info(f"✈️ **{dep}** | {sonuc['dep_form']} | xG: **{sonuc['dep_xg']:.2f}**")

        st.subheader("⚡ Canlı Baskı Durumu")
        if durum in ("in", "post"):
            gol_bek = min(98.0, max(5.0, (sonuc["ev_baski"] + sonuc["dep_baski"]) * 45))
            baski_karti_ciz(
                dk_detay, lig_baslik, ev, dep, skor,
                sonuc["ev_hak"], 100 - sonuc["ev_hak"], gol_bek,
                sonuc["canli_ozet_ev"], sonuc["canli_ozet_dep"]
            )
        else:
            st.info(f"⏳ Maç henüz başlamadı (Başlama Saati: {mac_saat}). Başladığı an Yeşil/Kırmızı canlı baskı kartı burada aktif olacaktır.")

        st.subheader("📊 Maç Sonucu & Genel Gol İhtimalleri")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("MS 1", f"%{sonuc['ms1']:.1f}")
        m2.metric("MS 0", f"%{sonuc['ms0']:.1f}")
        m3.metric("MS 2", f"%{sonuc['ms2']:.1f}")
        m4.metric("2.5 ÜST", f"%{sonuc['ust25']:.1f}")
        m5.metric("KG VAR", f"%{sonuc['kg']:.1f}")

        st.subheader("⏱️ İlk Yarı (İY) Tüm Gol & KG Analizleri")
        iy1, iy2, iy3, iy4, iy5 = st.columns(5)
        iy1.metric("İY 0.5 ÜST", f"%{sonuc['iy_05_ust']:.1f}")
        iy2.metric("İY 1.5 ÜST", f"%{sonuc['iy_15_ust']:.1f}")
        iy3.metric("İY 2.5 ÜST", f"%{sonuc['iy_25_ust']:.1f}")
        iy4.metric("İY KG VAR", f"%{sonuc['iy_kg_var']:.1f}")
        iy5.metric("İY DİĞER (4+)", f"%{sonuc['iy_diger']:.2f}")

        st.divider()
        st.subheader("🔄 Devre Arası Geri Dönüş (1'den 2 / 2'den 1)")
        g1, g2 = st.columns(2)
        g1.metric("1'den 2 İhtimali", f"%{sonuc['iht_1_2']:.2f}")
        g2.metric("2'den 1 İhtimali", f"%{sonuc['iht_2_1']:.2f}")

with sekme2:
    st.subheader("📡 AI Canlı Baskı Radarı (Otomatik Tarama)")
    st.caption("Şu an dünyada canlı oynanan tüm maçları tarar; ev sahibi baskı kurduysa YEŞİL, deplasman bastırıyorsa KIRMIZI kart olarak listeler.")

    if st.button("🔄 Canlı Maçları Şimdi Tara", type="primary"):
        bugun_str = datetime.now().strftime("%Y%m%d")
        tum_maclar = maclari_cek("all", bugun_str)
        canli_maclar = [m for m in tum_maclar if m["status"]["type"]["state"] == "in"]

        if not canli_maclar:
            st.warning("Şu an canlı oynanan maç bulunamadı.")
        else:
            st.success(f"Toplam {len(canli_maclar)} canlı maç taranıyor...")
            bulunan = 0
            for cm in canli_maclar:
                c_comp = cm["competitions"][0]
                c_ev_t = c_comp["competitors"][0] if c_comp["competitors"][0]["homeAway"] == "home" else c_comp["competitors"][1]
                c_dep_t = c_comp["competitors"][1] if c_comp["competitors"][1]["homeAway"] == "away" else c_comp["competitors"][0]

                c_ev = c_ev_t["team"]["displayName"]
                c_dep = c_dep_t["team"]["displayName"]
                c_skor = f"{c_ev_t.get('score', '0')} - {c_dep_t.get('score', '0')}"
                c_dk = cm["status"]["type"]["shortDetail"]
                c_lig = cm.get("league", {}).get("name", "Canlı Lig")

                c_sonuc = gercek_veri_ve_analiz(cm, "all")
                ev_h = c_sonuc["ev_hak"]
                dep_h = 100 - ev_h

                if ev_h >= 60 or dep_h >= 60:
                    bulunan += 1
                    gol_b = min(98.0, max(5.0, (c_sonuc["ev_baski"] + c_sonuc["dep_baski"]) * 45))
                    baski_karti_ciz(
                        c_dk, c_lig, c_ev, c_dep, c_skor,
                        ev_h, dep_h, gol_b,
                        c_sonuc["canli_ozet_ev"], c_sonuc["canli_ozet_dep"]
                    )
            if bulunan == 0:
                st.info("Canlı maçlar oynanıyor ancak şu an %60 üzeri tek taraflı ağır baskı kuran bir takım yok.")
