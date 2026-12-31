import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from motor import gunun_tum_maclarini_cek, gercek_veri_ve_analiz, tr_tarih_saat_bul

def kadin_maci_mi(metin):
    m = str(metin).lower()
    yasakli = ["(k)", "(w)", "women", "woman", "kadın", "bayan", "wsl", "feminino", "femenina", "femminile", "frauen", "damer", "kvinner"]
    return any(k in m for k in yasakli)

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

if "oran_takip_hafiza" not in st.session_state:
    st.session_state["oran_takip_hafiza"] = {}

st.markdown("""
<style>
    .stApp { background-color: #f4f7fb; color: #1e293b; }
    button[data-baseweb="tab"] {
        color: #000000 !important;
        font-weight: 900 !important;
        font-size: 16px !important;
    }
    button[data-baseweb="tab"] p, button[data-baseweb="tab"] span, button[data-baseweb="tab"] div {
        color: #000000 !important;
        font-weight: 900 !important;
        font-size: 16px !important;
    }
    .ana-kart {
        background-color: #ffffff;
        border-radius: 18px;
        padding: 24px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
        margin-bottom: 18px;
        border: 1px solid #e2e8f0;
    }
    .oran-panel {
        background: linear-gradient(135deg, #0f172a, #1e293b);
        border-radius: 16px;
        padding: 18px 22px;
        color: #ffffff;
        margin-bottom: 18px;
        border: 2px solid #f59e0b;
    }
    .oran-kutu {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        border: 1px solid rgba(255, 255, 255, 0.15);
    }
    .banko-kart {
        background: linear-gradient(135deg, #064e3b, #047857);
        border-radius: 16px;
        padding: 18px 24px;
        color: #ffffff;
        margin-bottom: 20px;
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
        font-size: 17px;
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
        font-size: 14px;
        padding: 6px 12px;
        border-radius: 8px;
        margin: 2px;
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
    .sonuc-kart {
        background-color: #ffffff;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
        border: 1px solid #e2e8f0;
        border-left: 6px solid #3b82f6;
    }
    .kombine-kart {
        background: linear-gradient(135deg, #0f172a, #1e3a8a);
        color: #ffffff;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 14px;
        border: 2px solid #38bdf8;
    }
    div[data-testid="stPopover"] {
        position: fixed !important;
        bottom: 58px !important;
        right: 16px !important;
        width: auto !important;
        z-index: 999999 !important;
    }
    div[data-testid="stPopover"] button {
        background-color: #1d4ed8 !important;
        background: #1d4ed8 !important;
        border: 2px solid #93c5fd !important;
        border-radius: 10px !important;
        padding: 6px 16px !important;
        height: 38px !important;
        min-height: 38px !important;
        box-shadow: 0 6px 18px rgba(29, 78, 216, 0.45) !important;
    }
    div[data-testid="stPopover"] button * {
        color: #ff2a2a !important;
        fill: #ff2a2a !important;
        font-weight: 900 !important;
        font-size: 14px !important;
    }
    div[data-testid="stPopover"] button:hover {
        background-color: #1e40af !important;
        border-color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

def renkli_kutu_ciz(col, baslik, yuzde, alt_etiket, arka_renk, ondalik=0):
    with col:
        yuzde_str = f"%{yuzde:.2f}" if ondalik == 2 else f"%{yuzde:.0f}"
        st.markdown(f"""
        <div class="tahmin-kutu" style="background: {arka_renk};">
            {baslik} <span style="font-size:14px; opacity:0.9;">({yuzde_str})</span>
        </div>
        <div class="tahmin-alt">{alt_etiket}</div>
        """, unsafe_allow_html=True)

def oran_degisim_etiketi(mac_id, kod, guncel_oran):
    anahtar = f"{mac_id}_{kod}"
    hafiza = st.session_state["oran_takip_hafiza"]
    if anahtar not in hafiza:
        hafiza[anahtar] = guncel_oran
        return f"<span style='color:#94a3b8; font-size:12px;'>Açılış: {guncel_oran:.2f} • Sabit</span>"
    ilk_oran = hafiza[anahtar]
    if guncel_oran < ilk_oran - 0.005:
        fark = ilk_oran - guncel_oran
        return f"<span style='color:#34d399; font-weight:800; font-size:12px;'>📉 DÜŞÜYOR ({ilk_oran:.2f} ➔ {guncel_oran:.2f} | -{fark:.2f})</span>"
    elif guncel_oran > ilk_oran + 0.005:
        fark = guncel_oran - ilk_oran
        return f"<span style='color:#f87171; font-weight:800; font-size:12px;'>📈 YÜKSELİYOR ({ilk_oran:.2f} ➔ {guncel_oran:.2f} | +{fark:.2f})</span>"
    return f"<span style='color:#cbd5e1; font-size:12px;'>Açılış: {ilk_oran:.2f} • Sabit</span>"

def canli_baski_karti(dk_metin, lig_ad, ev_ad, dep_ad, skor_metin, ev_yuzde, dep_yuzde, gol_beklenti, ev_ozet, dep_ozet):
    ev_baskin = ev_yuzde >= dep_yuzde
    cerceve = "#10b981" if ev_baskin else "#ef4444"
    baskin_takim = ev_ad if ev_baskin else dep_ad
    mesaj = f"⚽ <b>{baskin_takim}</b> ağır baskı kurdu, <b>gol an meselesi!</b>" if max(ev_yuzde, dep_yuzde) >= 62 else f"⏳ Oyun dengeli, <b>{baskin_takim}</b> hafif üstün."

    st.markdown(f"""
    <div class="ana-kart" style="border-left: 6px solid {cerceve};">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <span style="color:#ef4444; font-weight:800;">● {dk_metin} | <span style="color:#64748b;">{lig_ad}</span></span>
            <span style="background:#fee2e2; color:#dc2626; padding:4px 12px; border-radius:20px; font-weight:800; font-size:12px;">🔥 %{gol_beklenti:.0f} GOL BEKLENTİSİ</span>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; margin:10px 0;">
            <div style="font-size:16px; font-weight:700; color:#0f172a;">🏠 {ev_ad} vs ✈️ {dep_ad}</div>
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
        <div style="font-size:12px; color:#64748b; margin-top:6px;">{ev_ozet} | {dep_ozet} — {mesaj}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("## ⚽ **FutXG** — Yapay Zeka Maç Analiz & Canlı Baskı Sistemi")

bugun_tr = (datetime.utcnow() + timedelta(hours=3)).date()
col_ust1, col_ust2 = st.columns([1, 2])
with col_ust1:
    secilen_tarih = st.date_input("📅 Tarih Seçin (Günlük Otomatik Güncel):", bugun_tr)
with col_ust2:
    arama_kelime = st.text_input("🔍 Lig veya Takım Ara (Örn: İngiltere, Portekiz, Türkiye, İspanya):", "").strip().lower()

tarih_str = secilen_tarih.strftime("%Y%m%d")

with st.spinner("Güncel futbol bülteni ve oranlar yükleniyor..."):
    tum_maclar_ham = gunun_tum_maclarini_cek(tarih_str)

tum_maclar = [
    m for m in tum_maclar_ham
    if not kadin_maci_mi(f"{m.get('name', '')} {(m.get('league') or {}).get('name', '')} {(m.get('league') or {}).get('slug', '')}")
]

tum_maclar_filtreli = tum_maclar
if arama_kelime:
    tum_maclar_filtreli = [
        m for m in tum_maclar
        if arama_kelime in m.get("name", "").lower() or arama_kelime in (m.get("league") or {}).get("name", "").lower()
    ]

baslamamis_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "pre"]
canli_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "in"]
biten_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "post"]

sekme1, sekme2, sekme3, sekme4 = st.tabs([
    f"📅 Günün Bülteni ({len(baslamamis_maclar)})",
    "🎫 GünLük Banko 4 Lü Kombine",
    f"🔴 Canlı Maçlar ({len(canli_maclar)})",
    f"🏁 SONUÇLANAN MAÇLAR ({len(biten_maclar)})"
])

with sekme1:
    if not baslamamis_maclar:
        st.info("Bu tarihte henüz başlamamış maç bulunmuyor.")
    else:
        col_s_ust, col_s_yenile = st.columns([4, 1])
        with col_s_ust:
            secenekler = {}
            for m in baslamamis_maclar:
                _, saat_tr, _ = tr_tarih_saat_bul(m)
                l_ad = (m.get("league") or {}).get("name", "")
                etiket = f"[🕒 {saat_tr}] {m['name']} ({l_ad})" if l_ad else f"[🕒 {saat_tr}] {m['name']}"
                secenekler[etiket] = m
            secim = st.selectbox(f"⚽ Başlamamış Maç Seçin ({len(baslamamis_maclar)} Maç):", list(secenekler.keys()))
        with col_s_yenile:
            st.write("")
            st.write("")
            if st.button("🔄 Oranları Güncelle", use_container_width=True):
                st.rerun()

        mac = secenekler[secim]
        mac_id_tek = str(mac.get("id", ""))

        comp = mac["competitions"][0]
        ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
        dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

        ev = ev_t["team"]["displayName"]
        dep = dep_t["team"]["displayName"]
        lig_baslik = (mac.get("league") or {}).get("name", "Lig")
        _, mac_saat, _ = tr_tarih_saat_bul(mac)

        sonuc = gercek_veri_ve_analiz(mac)

        ev_harf = "".join([k[0] for k in ev.split()[:2]]).upper() if ev else "EV"
        dep_harf = "".join([k[0] for k in dep.split()[:2]]).upper() if dep else "DP"

        st.markdown(f"""
        <div class="ana-kart">
            <div style="text-align:center; color:#64748b; font-size:13px; font-weight:700; margin-bottom:14px;">
                🏆 {lig_baslik} • {sonuc['kaynak']}
            </div>
            <div style="display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap; text-align:center;">
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #0284c7, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900; border:3px solid #bae6fd;">{ev_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{ev}</span><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['ev_form']} | xG: <b>{sonuc['ev_xg']:.2f}</b></span>
                </div>
                <div style="flex:1; min-width:200px; margin:12px 0;">
                    <div class="saat-rozet">🕒 {mac_saat} (TSİ)</div><br>
                    <div style="font-size:11px; color:#94a3b8; font-weight:700; margin:6px 0;">GENİŞ SKOR TAHMİNİ</div>
                    <div>
                        <span class="skor-hap">{sonuc['top3_skor'][0]}</span>
                        <span class="skor-hap">{sonuc['top3_skor'][1]}</span>
                        <span class="skor-hap">{sonuc['top3_skor'][2]}</span>
                    </div>
                </div>
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #dc2626, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900; border:3px solid #fecaca;">{dep_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{dep}</span><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['dep_form']} | xG: <b>{sonuc['dep_xg']:.2f}</b></span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        o1_val = sonuc["iddaa_o1"]
        o0_val = sonuc["iddaa_o0"]
        o2_val = sonuc["iddaa_o2"]
        etiket_1 = oran_degisim_etiketi(mac_id_tek, "MS1", o1_val)
        etiket_0 = oran_degisim_etiketi(mac_id_tek, "MS0", o0_val)
        etiket_2 = oran_degisim_etiketi(mac_id_tek, "MS2", o2_val)

        st.markdown(f"""
        <div class="oran-panel">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:12px;">
                <span style="font-size:14px; font-weight:900; color:#fbbf24;">📊 GÜNCEL İDDAA & BAYİ ORANLARI (İddaa • Nesine • Bilyoner • Misli)</span>
                <span style="font-size:12px; color:#93c5fd; font-weight:700;">{sonuc['oran_kaynak_etiket']}</span>
            </div>
            <div style="display:grid; grid-template-columns: repeat(3, 1fr); gap:12px;">
                <div class="oran-kutu">
                    <div style="font-size:12px; color:#94a3b8; font-weight:700;">MAÇ SONU 1 ({ev})</div>
                    <div style="font-size:28px; font-weight:900; color:#ffffff; margin:4px 0;">{o1_val:.2f}</div>
                    <div>{etiket_1}</div>
                </div>
                <div class="oran-kutu">
                    <div style="font-size:12px; color:#94a3b8; font-weight:700;">BERABERLİK (MS 0)</div>
                    <div style="font-size:28px; font-weight:900; color:#ffffff; margin:4px 0;">{o0_val:.2f}</div>
                    <div>{etiket_0}</div>
                </div>
                <div class="oran-kutu">
                    <div style="font-size:12px; color:#94a3b8; font-weight:700;">MAÇ SONUCU 2 ({dep})</div>
                    <div style="font-size:28px; font-weight:900; color:#ffffff; margin:4px 0;">{o2_val:.2f}</div>
                    <div>{etiket_2}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="banko-kart">
            <div>
                <div style="font-size:12px; font-weight:800; color:#a7f3d0;">💎 YAPAY ZEKA BANKO TERCİH • <span style="color:#fde68a;">{sonuc['banko_etiket']}</span></div>
                <div style="font-size:24px; font-weight:900; margin:4px 0;">{sonuc['banko_ad']}</div>
                <div style="font-size:13px; color:#d1fae5;">{sonuc['banko_neden']}</div>
            </div>
            <div style="background:rgba(255,255,255,0.15); padding:10px 20px; border-radius:12px; text-align:center;">
                <div style="font-size:11px; color:#a7f3d0; font-weight:700;">GÜVEN ORANI</div>
                <div style="font-size:26px; font-weight:900; color:#ffffff;">%{sonuc['banko_oran']:.1f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        ms_secenek = {"MS 1": sonuc["ms1"], "MS 0": sonuc["ms0"], "MS 2": sonuc["ms2"]}
        en_iyi_ms = max(ms_secenek, key=ms_secenek.get)

        r1c1, r1c2, r1c3, r1c4 = st.columns(4)
        renkli_kutu_ciz(r1c1, en_iyi_ms, ms_secenek[en_iyi_ms], "MS 1 X 2", "linear-gradient(135deg, #38bdf8, #0284c7)")
        renkli_kutu_ciz(r1c2, "İY 0.5 ÜST", sonuc["iy_05_ust"], "İY 0.5 A / Ü", "linear-gradient(135deg, #22c55e, #16a34a)")
        renkli_kutu_ciz(r1c3, "İY 1.5 ÜST", sonuc["iy_15_ust"], "İY 1.5 A / Ü", "linear-gradient(135deg, #f97316, #ea580c)")
        renkli_kutu_ciz(r1c4, "İY 2.5 ÜST", sonuc["iy_25_ust"], "İY 2.5 A / Ü", "linear-gradient(135deg, #dc2626, #991b1b)")

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        renkli_kutu_ciz(r2c1, "KG VAR", sonuc["kg"], "MS Karşılıklı Gol", "linear-gradient(135deg, #ec4899, #db2777)")
        renkli_kutu_ciz(r2c2, "1.5 ÜST", sonuc["ust15"], "MS 1.5 A / Ü", "linear-gradient(135deg, #8b5cf6, #6d28d9)")
        renkli_kutu_ciz(r2c3, "2.5 ÜST", sonuc["ust25"], "MS 2.5 A / Ü", "linear-gradient(135deg, #eab308, #ca8a04)")
        renkli_kutu_ciz(r2c4, "3.5 ALT", sonuc["alt35"], "MS 3.5 A / Ü", "linear-gradient(135deg, #14b8a6, #0d9488)")

        r3c1, r3c2, r3c3, r3c4 = st.columns(4)
        renkli_kutu_ciz(r3c1, "3.5 ÜST", sonuc["ust35"], "MS 3.5 A / Ü", "linear-gradient(135deg, #2563eb, #1e40af)")
        renkli_kutu_ciz(r3c2, "4.5 ÜST", sonuc["ust45"], "MS 4.5 A / Ü", "linear-gradient(135deg, #7c3aed, #4c1d95)")
        renkli_kutu_ciz(r3c3, "4.5 ALT", sonuc["alt45"], "MS 4.5 A / Ü", "linear-gradient(135deg, #059669, #065f46)")
        renkli_kutu_ciz(r3c4, "+6 GOL", sonuc["gol_6_arti"], "MS 6 ve Üzeri Gol", "linear-gradient(135deg, #e11d48, #881337)")

        r4c1, r4c2, r4c3, r4c4 = st.columns(4)
        renkli_kutu_ciz(r4c1, "0'DAN 0 (İY 0 / MS 0)", sonuc["iht_0_0"], "İlk Yarı & Maç Berabere", "linear-gradient(135deg, #0d9488, #115e59)", ondalik=2)
        renkli_kutu_ciz(r4c2, "1'DEN 2 (İY 1 / MS 2)", sonuc["iht_1_2"], "Maç Sonucu Sürpriz Dönüş", "linear-gradient(135deg, #334155, #0f172a)", ondalik=2)
        renkli_kutu_ciz(r4c3, "2'DEN 1 (İY 2 / MS 1)", sonuc["iht_2_1"], "Maç Sonucu Sürpriz Dönüş", "linear-gradient(135deg, #475569, #1e293b)", ondalik=2)
        renkli_kutu_ciz(r4c4, "0'DAN 1 (İY 0 / MS 1)", sonuc["iht_0_1"], "İlk Yarı Berabere / Ev Kazanır", "linear-gradient(135deg, #0369a1, #0c4a6e)", ondalik=2)

        r5c1, r5c2, r5c3 = st.columns(3)
        renkli_kutu_ciz(r5c1, "1'DEN 0 (İY 1 / MS 0)", sonuc["iht_1_0"], "İlk Yarı Ev Önde / Maç Berabere", "linear-gradient(135deg, #b45309, #78350f)", ondalik=2)
        renkli_kutu_ciz(r5c2, "0'DAN 2 (İY 0 / MS 2)", sonuc["iht_0_2"], "İlk Yarı Berabere / Dep Kazanır", "linear-gradient(135deg, #6d28d9, #3b0764)", ondalik=2)
        renkli_kutu_ciz(r5c3, "2'DEN 0 (İY 2 / MS 0)", sonuc["iht_2_0"], "İlk Yarı Dep Önde / Maç Berabere", "linear-gradient(135deg, #be123c, #4c0519)", ondalik=2)

        with st.expander("🌤️ Maç Hava Durumu & Zemin Analizi (Güncel Saatlik Veri)", expanded=True):
            st.info(f"**{sonuc['hava_durum']}** — {sonuc['hava_etki']}")

        with st.expander("🚩 Korner İstatistikleri & Tahminleri (Ev / Deplasman / İlk Yarı / Toplam Korner)"):
            st.caption("📊 Kendi aralarındaki (H2H) ve farklı rakiplerle oynadıkları son 10 maçın hücum baskısı sentezlenmiştir.")
            kc1, kc2, kc3 = st.columns(3)
            kc1.metric(f"🏠 Ev Sahibi Korner ({ev})", f"{sonuc['ev_korner_ort']} Korner")
            kc2.metric(f"✈️ Deplasman Korner ({dep})", f"{sonuc['dep_korner_ort']} Korner")
            kc3.metric("🚩 Maç Sonu Toplam Korner", f"{sonuc['toplam_korner_ort']} Korner")

            st.divider()
            ik1, ik2, ik3 = st.columns(3)
            ik1.metric("🏠 Ev İlk Yarı Korner", f"{sonuc['ev_iy_korner']} Korner")
            ik2.metric("✈️ Dep İlk Yarı Korner", f"{sonuc['dep_iy_korner']} Korner")
            ik3.metric("⏱️ İlk Yarı Toplam Korner", f"{sonuc['toplam_iy_korner']} Korner")

            st.divider()
            ko1, ko2, ko3, ko4 = st.columns(4)
            ko1.metric("İY 4.5 Korner ÜST", f"%{sonuc['iy_korner_45_ust']:.1f}")
            ko2.metric("MS 8.5 Korner ÜST", f"%{sonuc['korner_85_ust']:.1f}")
            ko3.metric("MS 9.5 Korner ÜST", f"%{sonuc['korner_95_ust']:.1f}")
            ko4.metric("MS 10.5 Korner ÜST", f"%{sonuc['korner_105_ust']:.1f}")

        with st.expander("⏱️ Detaylı İlk Yarı & Takım Gol İstatistikleri (2Y 0.5 Üst / Ev & Dep İY-MS Üst)"):
            d1, d2, d3, d4, d5 = st.columns(5)
            d1.metric("2Y 0.5 ÜST", f"%{sonuc['y2_05_ust']:.1f}")
            d2.metric("İY KG VAR", f"%{sonuc['iy_kg_var']:.1f}")
            d3.metric("İY DİĞER (4+)", f"%{sonuc['iy_diger']:.2f}")
            d4.metric("1'den 2 İhtimali", f"%{sonuc['iht_1_2']:.2f}")
            d5.metric("2'den 1 İhtimali", f"%{sonuc['iht_2_1']:.2f}")

            st.divider()
            t1, t2, t3, t4 = st.columns(4)
            t1.metric("Ev İY 0.5 ÜST", f"%{sonuc['ev_iy_05_ust']:.1f}")
            t2.metric("Ev İY 1.5 ÜST", f"%{sonuc['ev_iy_15_ust']:.1f}")
            t3.metric("Dep İY 0.5 ÜST", f"%{sonuc['dep_iy_05_ust']:.1f}")
            t4.metric("Dep İY 1.5 ÜST", f"%{sonuc['dep_iy_15_ust']:.1f}")

            t5, t6, t7, t8 = st.columns(4)
            t5.metric("Ev MS 1.5 ÜST", f"%{sonuc['ev_15_ust']:.1f}")
            t6.metric("Ev MS 2.5 ÜST", f"%{sonuc['ev_25_ust']:.1f}")
            t7.metric("Dep MS 1.5 ÜST", f"%{sonuc['dep_15_ust']:.1f}")
            t8.metric("Dep MS 2.5 ÜST", f"%{sonuc['dep_25_ust']:.1f}")

        with st.expander("👕 Sahaya Çıkacak İlk 11 Kadroları (Önceki Maç / Maç Saati) & 🧑‍⚖️ Güncel Hakem Analizi"):
            st.info(f"🧑‍⚖️ **Orta Hakem:** {sonuc['hakem_ad']} — {sonuc['hakem_analiz']}")
            st.caption(f"📌 Kadro Durumu: {sonuc['kadro_durum']}")
            k1, k2 = st.columns(2)
            with k1:
                st.markdown(f"**🏠 {ev} İlk 11**")
                for oyuncu in sonuc["ev_11"]:
                    st.write(f"• {oyuncu}")
            with k2:
                st.markdown(f"**✈️ {dep} İlk 11**")
                for oyuncu in sonuc["dep_11"]:
                    st.write(f"• {oyuncu}")

        st.markdown("<div class='ana-kart'><b>FutXG AI Gol Dakikası Yoğunluğu (%)</b>", unsafe_allow_html=True)
        grafik_df = pd.DataFrame({ev: sonuc["ev_dk_yogunluk"], dep: sonuc["dep_dk_yogunluk"]}, index=sonuc["dakika_araliklari"])
        st.area_chart(grafik_df, color=["#eab308", "#8b5cf6"])
        st.markdown("</div>", unsafe_allow_html=True)

        st.session_state["aktif_mac_bilgi"] = (ev, dep, sonuc)

with sekme2:
    st.markdown("### 🎫 GünLük Banko 4 Lü Kombine (İlk Yarı 1.5 ÜST Özel)")
    st.caption("🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Premier Lig • 🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Championship • 🇵🇹 Portekiz Premier Lig • 🇹🇷 Türkiye Süper Lig (Yüksek Olasılıklı İY 1.5 ÜST Seçkisi)")
    su_an_tr = datetime.utcnow() + timedelta(hours=3)
    saat_10_gecti = su_an_tr.hour >= 10 or secilen_tarih.strftime("%Y%m%d") != su_an_tr.strftime("%Y%m%d")

    def hedef_lig_mi(mac_obj):
        m_ad = mac_obj.get("name", "")
        slug = (mac_obj.get("league") or {}).get("slug", "").lower()
        l_ad = (mac_obj.get("league") or {}).get("name", "").lower()
        if kadin_maci_mi(f"{m_ad} {l_ad} {slug}"):
            return False
        if slug in ("eng.1", "eng.2", "por.1", "tur.1"):
            return True
        if ("ingiltere" in l_ad or "england" in l_ad) and ("premier" in l_ad or "championship" in l_ad):
            return True
        if ("portekiz" in l_ad or "portugal" in l_ad) and ("premier" in l_ad or "primeira" in l_ad or "1. lig" in l_ad):
            return True
        if ("türkiye" in l_ad or "turkey" in l_ad) and ("süper" in l_ad or "super" in l_ad):
            return True
        return False

    if not saat_10_gecti:
        st.warning(f"⏰ **GünLük Banko 4 Lü Kombine** her gün sabah **10:00 (TSİ)** itibarıyla **İngiltere Premier Lig, İngiltere Championship, Portekiz Premier Lig ve Türkiye Süper Lig** maçları arasından **İlk Yarı 1.5 ÜST** ihtimali en yüksek 4 maçla otomatik yayınlanır. (Şu an saat: {su_an_tr.strftime('%H:%M')})")
    else:
        aksam_iy15_adaylari = []
        gun_ici_iy15_yedekler = []
        for m in tum_maclar:
            if not hedef_lig_mi(m):
                continue
            _, s_tr, _ = tr_tarih_saat_bul(m)
            analiz_k = gercek_veri_ve_analiz(m, hizli_mod=True)
            iy15_yuzde = analiz_k["iy_15_ust"]
            if s_tr >= "18:00":
                aksam_iy15_adaylari.append((iy15_yuzde, s_tr, m, analiz_k))
            elif m["status"]["type"]["state"] == "pre":
                gun_ici_iy15_yedekler.append((iy15_yuzde, s_tr, m, analiz_k))

        aksam_iy15_adaylari.sort(key=lambda x: x[0], reverse=True)
        gun_ici_iy15_yedekler.sort(key=lambda x: x[0], reverse=True)

        secilen_4lu = aksam_iy15_adaylari[:4]
        if len(secilen_4lu) < 4:
            secilen_4lu.extend(gun_ici_iy15_yedekler[:(4 - len(secilen_4lu))])

        if not secilen_4lu:
            st.info("Bu tarihte İngiltere Premier Lig, İngiltere Championship, Portekiz Premier Lig veya Türkiye Süper Lig bülteninde İlk Yarı 1.5 ÜST için uygun maç bulunamadı.")
        else:
            st.success(f"✅ Sabah 10:00 Elit Lig Taraması Tamamlandı • **İlk Yarı 1.5 ÜST** gelme olasılığı en yüksek **{len(secilen_4lu)} Banko Maç** seçildi:")
            for idx, (iy15_p, saat_m, m_obj, an_obj) in enumerate(secilen_4lu, 1):
                lig_k = (m_obj.get("league") or {}).get("name", "Elit Lig")
                st.markdown(f"""
                <div class="kombine-kart">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                        <div>
                            <span style="background:#38bdf8; color:#0f172a; padding:3px 10px; border-radius:8px; font-weight:900; font-size:12px;">MAÇ #{idx} • 🕒 {saat_m} (TSİ)</span>
                            <span style="color:#cbd5e1; font-size:12px; font-weight:700; margin-left:8px;">🏆 {lig_k}</span>
                            <div style="font-size:20px; font-weight:900; margin-top:6px;">⚽ {m_obj['name']}</div>
                            <div style="font-size:15px; color:#fbbf24; font-weight:900; margin-top:4px;">🔥 Kombine Tercihi: İLK YARI 1.5 ÜST</div>
                            <div style="font-size:12px; color:#e2e8f0; margin-top:2px;">İddaa Oranları: <b>1: {an_obj['iddaa_o1']:.2f}</b> | <b>0: {an_obj['iddaa_o0']:.2f}</b> | <b>2: {an_obj['iddaa_o2']:.2f}</b> • Toplam xG: <b>{an_obj['ev_xg'] + an_obj['dep_xg']:.2f}</b></div>
                        </div>
                        <div style="background:rgba(255,255,255,0.12); padding:10px 18px; border-radius:12px; text-align:center;">
                            <div style="font-size:11px; color:#fde68a; font-weight:700;">İY 1.5 ÜST OLASILIĞI</div>
                            <div style="font-size:24px; font-weight:900; color:#ffffff;">%{iy15_p:.1f}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

