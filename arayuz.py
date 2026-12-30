import streamlit as st
import pandas as pd
from datetime import datetime
from motor import gunun_tum_maclarini_cek, gercek_veri_ve_analiz, tr_tarih_saat_bul

st.set_page_config(page_title="FutXG AI Analiz Paneli", page_icon="⚽", layout="wide")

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
    .stApp { background-color: #f4f7fb; color: #1e293b; }
    .ana-kart {
        background-color: #ffffff;
        border-radius: 18px;
        padding: 24px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        margin-bottom: 18px;
        border: 1px solid #e2e8f0;
    }
    .banko-kart {
        background: linear-gradient(135deg, #064e3b, #047857);
        border-radius: 16px;
        padding: 18px 24px;
        color: #ffffff;
        margin-bottom: 20px;
        box-shadow: 0 8px 20px rgba(4, 120, 87, 0.25);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        border: 2px solid #34d399;
    }
    .tahmin-kutu {
        border-radius: 12px;
        padding: 16px 10px;
        text-align: center;
        color: #ffffff;
        font-weight: 800;
        font-size: 18px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.08);
        margin-bottom: 6px;
    }
    .tahmin-alt {
        text-align: center;
        color: #64748b;
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 14px;
    }
    .skor-hap {
        display: inline-block;
        background-color: #f1f5f9;
        color: #0f172a;
        font-weight: 800;
        font-size: 15px;
        padding: 6px 14px;
        border-radius: 8px;
        margin: 0 4px;
        border: 1px solid #cbd5e1;
    }
    .saat-rozet {
        background-color: #e0f2fe;
        color: #0284c7;
        font-weight: 700;
        font-size: 13px;
        padding: 4px 12px;
        border-radius: 12px;
        display: inline-block;
        margin-bottom: 6px;
    }
</style>
""", unsafe_allow_html=True)

def renkli_kutu_ciz(col, baslik, yuzde, alt_etiket, arka_renk):
    with col:
        st.markdown(f"""
        <div class="tahmin-kutu" style="background: {arka_renk};">
            {baslik} <span style="font-size:14px; opacity:0.9;">(%{yuzde:.0f})</span>
        </div>
        <div class="tahmin-alt">{alt_etiket}</div>
        """, unsafe_allow_html=True)

def canli_baski_karti(dk_metin, lig_ad, ev_ad, dep_ad, skor_metin, ev_yuzde, dep_yuzde, gol_beklenti, ev_ozet, dep_ozet):
    ev_baskin = ev_yuzde >= dep_yuzde
    cerceve = "#10b981" if ev_baskin else "#ef4444"
    baskin_takim = ev_ad if ev_baskin else dep_ad
    mesaj = f"⚽ <b>{baskin_takim}</b> ceza sahasına ağır baskı kurdu, <b>gol an meselesi!</b>" if max(ev_yuzde, dep_yuzde) >= 62 else f"⏳ Oyun dengeli ilerliyor, <b>{baskin_takim}</b> hafif üstün."

    st.markdown(f"""
    <div class="ana-kart" style="border-left: 6px solid {cerceve};">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <span style="color:#ef4444; font-weight:800;">● {dk_metin} &nbsp;|&nbsp; <span style="color:#64748b;">{lig_ad}</span></span>
            <span style="background:#fee2e2; color:#dc2626; padding:4px 12px; border-radius:20px; font-weight:800; font-size:12px;">🔥 %{gol_beklenti:.0f} GOL BEKLENTİSİ</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin:10px 0;">
            <div style="font-size:16px; font-weight:700; color:#0f172a;">🏠 {ev_ad} &nbsp;vs&nbsp; ✈️ {dep_ad}</div>
            <div style="background:#0f172a; color:#fff; padding:6px 14px; border-radius:8px; font-weight:800; font-size:18px;">{skor_metin}</div>
        </div>
        <div style="display:flex; justify-content:space-between; font-weight:800; font-size:14px; margin-top:8px;">
            <span style="color:#10b981;">Ev %{ev_yuzde:.0f}</span>
            <span style="color:#ef4444;">%{dep_yuzde:.0f} Dep</span>
        </div>
        <div style="width:100%; height:10px; background:#e2e8f0; border-radius:6px; overflow:hidden; display:flex; margin:6px 0;">
            <div style="width:{ev_yuzde}%; background:#10b981;"></div>
            <div style="width:{dep_yuzde}%; background:#ef4444;"></div>
        </div>
        <div style="font-size:12px; color:#64748b; margin-top:6px;">{ev_ozet} &nbsp;|&nbsp; {dep_ozet} &nbsp;—&nbsp; {mesaj}</div>
    </div>
    """, unsafe_allow_html=True)
st.markdown("## ⚽ **FutXG** — Yapay Zeka Maç Analiz & Canlı Baskı Radarı")
sekme1, sekme2 = st.tabs(["📊 Maç Analizi", "📡 AI Canlı Baskı Radarı"])

with sekme1:
    c_tarih, c_mac = st.columns([1, 3])
    with c_tarih:
        secilen_tarih = st.date_input("📅 Tarih Seçin:", datetime.now())
    tarih_str = secilen_tarih.strftime("%Y%m%d")

    with st.spinner("Günün tüm maçları saat sırasına göre yükleniyor..."):
        maclar = gunun_tum_maclarini_cek(tarih_str)

    if not maclar:
        st.warning("Bu tarihte oynanan veya planlanan maç bulunamadı.")
    else:
        secenekler = {}
        for m in maclar:
            _, saat_tr, _ = tr_tarih_saat_bul(m)
            durum_kod = m["status"]["type"]["state"]
            if durum_kod == "pre":
                d_etiket = f"🕒 {saat_tr}"
            elif durum_kod == "in":
                d_etiket = f"🔴 CANLI {m['status']['type']['shortDetail']}"
            else:
                d_etiket = f"✅ Bitti ({saat_tr})"

            l_ad = m.get("league", {}).get("name", "")
            etiket = f"[{d_etiket}] {m['name']} ({l_ad})" if l_ad else f"[{d_etiket}] {m['name']}"
            secenekler[etiket] = m

        with c_mac:
            secim = st.selectbox(f"⚽ Maç Seçin ({len(maclar)} Maç - Saate Göre Sıralı):", list(secenekler.keys()))
        mac = secenekler[secim]

        comp = mac["competitions"][0]
        ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
        dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

        ev = ev_t["team"]["displayName"]
        dep = dep_t["team"]["displayName"]
        skor = f"{ev_t.get('score', '0')} - {dep_t.get('score', '0')}"
        durum = mac["status"]["type"]["state"]
        dk_detay = mac["status"]["type"]["shortDetail"]
        lig_baslik = mac.get("league", {}).get("name", "Lig")
        _, mac_saat, _ = tr_tarih_saat_bul(mac)

        sonuc = gercek_veri_ve_analiz(mac)

        # --- FUTXG ÜST MAÇ BAŞLIK VE SKOR TAHMİNİ KARTI ---
        st.markdown(f"""
        <div class="ana-kart">
            <div style="text-align:center; color:#64748b; font-size:13px; font-weight:700; margin-bottom:12px;">
                🏆 {lig_baslik} &nbsp;•&nbsp; {sonuc['kaynak']}
            </div>
            <div style="display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap; text-align:center;">
                <div style="flex:1; min-width:140px;">
                    <img src="{sonuc['ev_logo']}" width="68" style="margin-bottom:8px;"><br>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{ev}</span><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['ev_form']} | xG: <b>{sonuc['ev_xg']:.2f}</b></span>
                </div>
                <div style="flex:1; min-width:180px; margin:12px 0;">
                    <div class="saat-rozet">🕒 {mac_saat} (TSİ)</div><br>
                    <div style="font-size:11px; color:#94a3b8; font-weight:700; letter-spacing:1px; margin:6px 0;">SKOR TAHMİNİ</div>
                    <div>
                        <span class="skor-hap">{sonuc['top3_skor'][0]}</span>
                        <span class="skor-hap">{sonuc['top3_skor'][1]}</span>
                        <span class="skor-hap">{sonuc['top3_skor'][2]}</span>
                    </div>
                </div>
                <div style="flex:1; min-width:140px;">
                    <img src="{sonuc['dep_logo']}" width="68" style="margin-bottom:8px;"><br>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{dep}</span><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['dep_form']} | xG: <b>{sonuc['dep_xg']:.2f}</b></span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- ÖZEL BANKO TERCİH VURGU KARTI ---
        st.markdown(f"""
        <div class="banko-kart">
            <div>
                <div style="font-size:12px; font-weight:800; letter-spacing:1.2px; color:#a7f3d0; text-transform:uppercase;">💎 YAPAY ZEKA BANKO TERCİH</div>
                <div style="font-size:24px; font-weight:900; margin:4px 0;">{sonuc['banko_ad']}</div>
                <div style="font-size:13px; color:#d1fae5;">{sonuc['banko_neden']}</div>
            </div>
            <div style="background:rgba(255,255,255,0.15); padding:10px 20px; border-radius:12px; text-align:center; border:1px solid rgba(255,255,255,0.3);">
                <div style="font-size:11px; color:#a7f3d0; font-weight:700;">GÜVEN ORANI</div>
                <div style="font-size:26px; font-weight:900; color:#ffffff;">%{sonuc['banko_oran']:.1f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- FUTXG 2 SIRA X 4 RENKLİ TAHMİN KARTLARI ---
        ms_secenek = {"MS 1": sonuc["ms1"], "MS 0": sonuc["ms0"], "MS 2": sonuc["ms2"]}
        en_iyi_ms = max(ms_secenek, key=ms_secenek.get)

        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        renkli_kutu_ciz(r1c1, en_iyi_ms, ms_secenek[en_iyi_ms], "MS 1 X 2", "linear-gradient(135deg, #38bdf8, #0284c7)")
        renkli_kutu_ciz(r1c2, "İY 0.5 ÜST", sonuc["iy_05_ust"], "İY 0.5 A / Ü", "linear-gradient(135deg, #22c55e, #16a34a)")
        renkli_kutu_ciz(r1c3, "İY 1.5 ÜST", sonuc["iy_15_ust"], "İY 1.5 A / Ü", "linear-gradient(135deg, #f97316, #ea580c)")
        renkli_kutu_ciz(r1c4, "KG VAR", sonuc["kg"], "MS Karşılıklı Gol", "linear-gradient(135deg, #ec4899, #db2777)")

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        renkli_kutu_ciz(r2c1, "2Y 0.5 ÜST", sonuc["y2_05_ust"], "2Y 0.5 A / Ü", "linear-gradient(135deg, #991b1b, #7f1d1d)")
        renkli_kutu_ciz(r2c2, "1.5 ÜST", sonuc["ust15"], "MS 1.5 A / Ü", "linear-gradient(135deg, #8b5cf6, #6d28d9)")
        renkli_kutu_ciz(r2c3, "2.5 ÜST", sonuc["ust25"], "MS 2.5 A / Ü", "linear-gradient(135deg, #eab308, #ca8a04)")
        renkli_kutu_ciz(r2c4, "3.5 ALT", sonuc["alt35"], "MS 3.5 A / Ü", "linear-gradient(135deg, #14b8a6, #0d9488)")

        with st.expander("⏱️ Detaylı İlk Yarı (2.5 Üst / KG / Diğer) & 1'den 2 / 2'den 1 Oranları"):
            d1, d2, d3, d4, d5 = st.columns(5)
            d1.metric("İY 2.5 ÜST", f"%{sonuc['iy_25_ust']:.1f}")
            d2.metric("İY KG VAR", f"%{sonuc['iy_kg_var']:.1f}")
            d3.metric("İY DİĞER (4+)", f"%{sonuc['iy_diger']:.2f}")
            d4.metric("1'den 2 İhtimali", f"%{sonuc['iht_1_2']:.2f}")
            d5.metric("2'den 1 İhtimali", f"%{sonuc['iht_2_1']:.2f}")

        st.markdown("""
        <div class="ana-kart">
            <div style="font-size:18px; font-weight:800; color:#0f172a;">FutXG AI Gol Dakikası</div>
            <div style="font-size:13px; color:#64748b; margin-bottom:12px;">Takımların dakika aralıklarına göre gol yoğunluğu beklentisi (%)</div>
        """, unsafe_allow_html=True)
        grafik_df = pd.DataFrame({
            ev: sonuc["ev_dk_yogunluk"],
            dep: sonuc["dep_dk_yogunluk"]
        }, index=sonuc["dakika_araliklari"])
        st.area_chart(grafik_df, color=["#eab308", "#8b5cf6"])
        st.markdown("</div>", unsafe_allow_html=True)

        if durum in ("in", "post"):
            gol_bek = min(98.0, max(5.0, (sonuc["ev_baski"] + sonuc["dep_baski"]) * 45))
            canli_baski_karti(
                dk_detay, lig_baslik, ev, dep, skor,
                sonuc["ev_hak"], 100 - sonuc["ev_hak"], gol_bek,
                sonuc["canli_ozet_ev"], sonuc["canli_ozet_dep"]
            )

with sekme2:
    st.subheader("📡 AI Canlı Baskı Radarı (Otomatik Tarama)")
    st.caption("Şu an dünyada canlı oynanan tüm maçları tarar; ev sahibi baskı kurduysa YEŞİL, deplasman bastırıyorsa KIRMIZI kart olarak listeler.")

    if st.button("🔄 Canlı Maçları Şimdi Tara", type="primary"):
        bugun_str = datetime.now().strftime("%Y%m%d")
        tum_maclar = gunun_tum_maclarini_cek(bugun_str)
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

                c_sonuc = gercek_veri_ve_analiz(cm)
                ev_h = c_sonuc["ev_hak"]
                dep_h = 100 - ev_h

                if ev_h >= 60 or dep_h >= 60:
                    bulunan += 1
                    gol_b = min(98.0, max(5.0, (c_sonuc["ev_baski"] + c_sonuc["dep_baski"]) * 45))
                    canli_baski_karti(
                        c_dk, c_lig, c_ev, c_dep, c_skor,
                        ev_h, dep_h, gol_b,
                        c_sonuc["canli_ozet_ev"], c_sonuc["canli_ozet_dep"]
                    )
            if bulunan == 0:
                st.info("Canlı maçlar oynanıyor ancak şu an %60 üzeri tek taraflı ağır baskı kuran bir takım yok.")
