import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import motor
from motor import gunun_tum_maclarini_cek, gercek_veri_ve_analiz, tr_tarih_saat_bul


def kadin_maci_mi(metin):
    m = str(metin).lower()
    yasakli = [
        "(k)", "(w)", "women", "woman", "kadın", "bayan", "wsl",
        "feminino", "femenina", "femminile", "frauen", "damer", "kvinner"
    ]
    return any(k in m for k in yasakli)


def _tum_onbellekleri_temizle():
    st.cache_data.clear()
    st.cache_resource.clear()
    for attr in ("_KADRO_TARIHCE", "_GOOGLE_RSS_CACHE", "_MK_DETAY_CACHE", "_ANALIZ_CACHE", "_WEB_CACHE"):
        cache_obj = getattr(motor, attr, None)
        if isinstance(cache_obj, dict):
            cache_obj.clear()


def _kadro_farki(onceki_liste, guncel_liste):
    onceki_set = set(onceki_liste or [])
    guncel_set = set(guncel_liste or [])
    giren = [x for x in (guncel_liste or []) if x not in onceki_set]
    cikan = [x for x in (onceki_liste or []) if x not in guncel_set]
    return giren, cikan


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
    .oran-kart {
        background-color: #ffffff;
        border-radius: 16px 16px 0 0;
        padding: 20px 24px 12px 24px;
        margin-bottom: 0;
        border: 2px solid #f59e0b;
        border-bottom: none;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.oran-rapor-isaret) {
        background-color: #ffffff !important;
        border-radius: 0 0 16px 16px !important;
        padding: 8px 24px 18px 24px !important;
        margin-bottom: 18px !important;
        border: 2px solid #f59e0b !important;
        border-top: 1px solid #e2e8f0 !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04) !important;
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
    .skor-ana {
        display: inline-block;
        background: linear-gradient(135deg, #0f172a, #1e3a8a);
        color: #fde047;
        font-weight: 900;
        font-size: 17px;
        padding: 7px 16px;
        border-radius: 10px;
        margin: 4px 2px;
        border: 2px solid #38bdf8;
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
    div[data-testid="stPopover"] {
        position: fixed !important;
        bottom: 58px !important;
        right: 16px !important;
        width: auto !important;
        z-index: 999999 !important;
    }
    div[data-testid="stPopover"] button {
        background-color: #1d4ed8 !important;
        border: 2px solid #93c5fd !important;
        border-radius: 10px !important;
        padding: 6px 16px !important;
        height: 38px !important;
        min-height: 38px !important;
    }
    div[data-testid="stPopover"] button * {
        color: #ff2a2a !important;
        fill: #ff2a2a !important;
        font-weight: 900 !important;
        font-size: 14px !important;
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


def canli_baski_karti(dk_metin, lig_ad, ev_ad, dep_ad, skor_metin, ev_yuzde, dep_yuzde, gol_beklenti, ev_ozet, dep_ozet):
    ev_baskin = ev_yuzde >= dep_yuzde
    cerceve = "#10b981" if ev_baskin else "#ef4444"
    baskin_takim = ev_ad if ev_baskin else dep_ad
    mesaj = (
        f"⚽ <b>{baskin_takim}</b> ağır baskı kurdu, <b>gol an meselesi!</b>"
        if max(ev_yuzde, dep_yuzde) >= 62
        else f"⏳ Oyun dengeli, <b>{baskin_takim}</b> hafif üstün."
    )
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


st.markdown("## ⚽ **FutXG** — Nesine Resmi Bülten & 3+ Gol Özel Yapay Zeka Analiz Sistemi")

bugun_tr = (datetime.utcnow() + timedelta(hours=3)).date()
col_ust1, col_ust2, col_ust3 = st.columns([1, 2, 1])
with col_ust1:
    secilen_tarih = st.date_input("📅 Tarih Seçin (Günlük Otomatik Güncel):", bugun_tr)
with col_ust2:
    arama_kelime = st.text_input("🔍 Lig veya Takım Ara:", "").strip().lower()
with col_ust3:
    st.write("")
    if st.button("🔄 Kadro / Hakem Yenile", use_container_width=True):
        _tum_onbellekleri_temizle()
        st.rerun()

tarih_str = secilen_tarih.strftime("%Y%m%d")
secilen_tarih_yazili = secilen_tarih.strftime("%d.%m.%Y")

tum_maclar_ham = gunun_tum_maclarini_cek(tarih_str)
tum_maclar = [
    m for m in tum_maclar_ham
    if not kadin_maci_mi(f"{m.get('name', '')} {(m.get('league') or {}).get('name', '')} {(m.get('league') or {}).get('slug', '')}")
]

tum_maclar_filtreli = [
    m for m in tum_maclar
    if not arama_kelime
    or arama_kelime in m.get("name", "").lower()
    or arama_kelime in (m.get("league") or {}).get("name", "").lower()
]

baslamamis_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "pre"]
canli_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "in"]
biten_maclar = [m for m in tum_maclar_filtreli if m["status"]["type"]["state"] == "post"]

sekme1, sekme2, sekme3, sekme4 = st.tabs([
    f"📅 Günün Bülteni ({len(baslamamis_maclar)})",
    "🎫 Günlük 4 Lü Kombine (24 Kupon)",
    f"🔴 Canlı Maçlar ({len(canli_maclar)})",
    f"🏁 SONUÇLANAN MAÇLAR ({len(biten_maclar)})"
])

with sekme1:
    if not baslamamis_maclar:
        st.info("Bu tarihte başlamamış maç bulunmuyor.")
    else:
        adaylar = []
        for m in baslamamis_maclar:
            hizli = gercek_veri_ve_analiz(m, hizli_mod=True)
            _, saat_tr, dt_tr = tr_tarih_saat_bul(m)
            l_ad = (m.get("league") or {}).get("name", "")
            etiket = f"[🕒 {saat_tr} | 3+ Gol: %{hizli['ust25']:.0f}] {m['name']} ({l_ad})"
            adaylar.append((dt_tr, saat_tr, etiket, m))
        adaylar.sort(key=lambda x: (x[0], x[1]))

        secenekler = {x[2]: x[3] for x in adaylar}
        secim = st.selectbox(f"🟡 Maç Saatine Göre Sıralı Bülten ({len(adaylar)} Maç):", list(secenekler.keys()))
        mac = secenekler[secim]

        comp = mac["competitions"][0]
        comps = comp["competitors"]
        ev_t = comps[0] if comps[0]["homeAway"] == "home" else comps[1]
        dep_t = comps[1] if comps[1]["homeAway"] == "away" else comps[0]
        ev = ev_t["team"]["displayName"]
        dep = dep_t["team"]["displayName"]
        lig_baslik = (mac.get("league") or {}).get("name", "Lig")
        _, mac_saat, _ = tr_tarih_saat_bul(mac)

        sonuc = gercek_veri_ve_analiz(mac)
        ev_harf = "".join([k[0] for k in ev.split()[:2]]).upper() or "EV"
        dep_harf = "".join([k[0] for k in dep.split()[:2]]).upper() or "DP"

        st.markdown(f"""
        <div class="ana-kart">
            <div style="text-align:center; color:#64748b; font-size:13px; font-weight:700; margin-bottom:14px;">
                🏆 {lig_baslik} • {sonuc.get('kaynak', '')}
            </div>
            <div style="display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap; text-align:center;">
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #0284c7, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900;">{ev_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{ev}</span><br>
                    <span style="font-size:12px; color:#64748b;">xG: <b>{sonuc.get('ev_xg', 0):.2f}</b></span>
                </div>
                <div style="flex:1.4; min-width:240px; margin:12px 0;">
                    <div class="saat-rozet">📅 {secilen_tarih_yazili} • 🕒 {mac_saat} (TSİ)</div><br>
                    <div style="font-size:11px; color:#0284c7; font-weight:900; margin-top:6px;">SKOR TAHMİNİ</div>
                    <div><span class="skor-ana">🏆 {sonuc.get('en_yuksek_3arti_skor', '-')}</span></div>
                </div>
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #dc2626, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900;">{dep_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{dep}</span><br>
                    <span style="font-size:12px; color:#64748b;">xG: <b>{sonuc.get('dep_xg', 0):.2f}</b></span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="banko-kart">
            <div>
                <div style="font-size:12px; font-weight:800; color:#a7f3d0;">💎 3 GOL VE ÜZERİ ÖZEL BANKO TERCİH • {sonuc.get('banko_etiket', '')}</div>
                <div style="font-size:24px; font-weight:900; margin:4px 0;">{sonuc.get('banko_ad', '-')}</div>
                <div style="font-size:13px; color:#d1fae5;">{sonuc.get('banko_neden', '')}</div>
            </div>
            <div style="background:rgba(255,255,255,0.15); padding:10px 20px; border-radius:12px; text-align:center;">
                <div style="font-size:11px; color:#a7f3d0; font-weight:700;">3+ GOL GÜVEN ORANI</div>
                <div style="font-size:26px; font-weight:900;">%{sonuc.get('banko_oran', 0):.1f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
<div class="oran-kart">
<div style="font-size:15px; font-weight:900; color:#0f172a; margin-bottom:10px;">🟡 NESİNE GÜNCEL ORANLARI</div>
<div style="font-size:15px; color:#1e293b; line-height:1.8;">
• <b>Maç Sonu 1 ({ev} Kazanır) Oranı:</b> <span style="color:#0284c7; font-weight:900;">{sonuc.get('o1', 0):.2f}</span><br>
• <b>Beraberlik (MS 0) Oranı:</b> <span style="color:#d97706; font-weight:900;">{sonuc.get('o0', 0):.2f}</span><br>
• <b>Maç Sonucu 2 ({dep} Kazanır) Oranı:</b> <span style="color:#dc2626; font-weight:900;">{sonuc.get('o2', 0):.2f}</span>
</div>
<div style="font-size:11px; color:#64748b; margin-top:6px;">Kaynak: {sonuc.get('oran_kaynak', '')}</div>
</div>
""", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="oran-rapor-isaret"></div>', unsafe_allow_html=True)
            st.markdown("#### 📊 Nesine Anlık Düşen ve Yükselen Oranlar (Yazılı Rapor)")
            c_d, c_y = st.columns(2)
            with c_d:
                st.markdown("**📉 Düşen Oranlar**")
                for x in (sonuc.get("dusen_yazilar") or []):
                    st.markdown(str(x).replace("**", ""))
            with c_y:
                st.markdown("**📈 Yükselen Oranlar**")
                for x in (sonuc.get("yukselen_yazilar") or []):
                    st.markdown(str(x).replace("**", ""))
            if sonuc.get("sabit_yazilar"):
                st.caption(" • ".join(sonuc["sabit_yazilar"]))

        g3c1, g3c2, g3c3, g3c4 = st.columns(4)
        renkli_kutu_ciz(g3c1, "MS 2.5 ÜST", sonuc.get("ust25", 0), "En Az 3 Gol", "linear-gradient(135deg, #16a34a, #065f46)")
        renkli_kutu_ciz(g3c2, "MS 3.5 ÜST", sonuc.get("ust35", 0), "En Az 4 Gol", "linear-gradient(135deg, #2563eb, #1e40af)")
        renkli_kutu_ciz(g3c3, "MS 4.5 ÜST", sonuc.get("ust45", 0), "En Az 5 Gol", "linear-gradient(135deg, #7c3aed, #4c1d95)")
        renkli_kutu_ciz(g3c4, "+6 GOL", sonuc.get("gol_6_arti", 0), "6+ Gol", "linear-gradient(135deg, #e11d48, #881337)")

        with st.expander("📋 Son 6 Maç Analizi (Tarih & Saatli H2H ve Form Geçmişi)", expanded=True):
            st.success(f"📊 **3+ Gol (2.5 ÜST) Oranı: %{sonuc.get('son6_ust_orani', 0):.1f}**")
            s6_1, s6_2, s6_3 = st.columns(3)
            with s6_1:
                st.markdown("**🤝 H2H Geçmişi**")
                for m_yazi in (sonuc.get("h2h_son6") or []):
                    st.write(f"• {m_yazi}")
            with s6_2:
                st.markdown(f"**🏠 {ev} Son 6 Maç**")
                for m_yazi in (sonuc.get("ev_son6") or []):
                    st.write(f"• {m_yazi}")
            with s6_3:
                st.markdown(f"**✈️ {dep} Son 6 Maç**")
                for m_yazi in (sonuc.get("dep_son6") or []):
                    st.write(f"• {m_yazi}")

        with st.expander("👕 İlk 11 Kadrosu, Önceki Kadro, Sakat/Cezalı Eksikler & 🧑‍⚖️ Hakem Raporu", expanded=True):
            st.info(f"🧑‍⚖️ **Orta Hakem:** {sonuc.get('hakem_ad', '-')}\n\n{sonuc.get('hakem_analiz', '')}")
            st.caption(f"📌 Durum: {sonuc.get('kadro_durum', '-')} • Son Kontrol: {sonuc.get('kadro_guncelleme', '-')}")

            e1, e2 = st.columns(2)
            with e1:
                ev_eks = sonuc.get("ev_eksik") or ["Resmi sakat/cezalı bilgisi bekleniyor."]
                st.warning(f"**🚑 {ev} Sakat / Cezalı / Eksik Oyuncular**\n\n" + "\n".join([f"• {x}" for x in ev_eks]))
            with e2:
                dep_eks = sonuc.get("dep_eksik") or ["Resmi sakat/cezalı bilgisi bekleniyor."]
                st.warning(f"**🚑 {dep} Sakat / Cezalı / Eksik Oyuncular**\n\n" + "\n".join([f"• {x}" for x in dep_eks]))

            ev_11 = list(sonuc.get("ev_11") or [])
            dep_11 = list(sonuc.get("dep_11") or [])
            ev_onceki = list(sonuc.get("ev_onceki_11") or ev_11)
            dep_onceki = list(sonuc.get("dep_onceki_11") or dep_11)

            ev_giren, ev_cikan = _kadro_farki(ev_onceki, ev_11)
            dep_giren, dep_cikan = _kadro_farki(dep_onceki, dep_11)

            k1, k2 = st.columns(2)
            with k1:
                st.markdown(f"**🏠 {ev} Güncel İlk 11**")
                for oyuncu in ev_11:
                    etiket = " 🆕" if oyuncu in ev_giren else ""
                    st.write(f"• {oyuncu}{etiket}")
                with st.expander("⏮️ Maçtan Bir Önceki Kadro & Değişiklikler", expanded=False):
                    if ev_giren or ev_cikan:
                        if ev_giren:
                            st.success("Girenler: " + ", ".join(ev_giren))
                        if ev_cikan:
                            st.warning("Çıkanlar: " + ", ".join(ev_cikan))
                    else:
                        st.caption("Son kontrolden bu yana kadro farkı yok.")
                    for oyuncu in ev_onceki:
                        st.write(f"• {oyuncu}")
            with k2:
                st.markdown(f"**✈️ {dep} Güncel İlk 11**")
                for oyuncu in dep_11:
                    etiket = " 🆕" if oyuncu in dep_giren else ""
                    st.write(f"• {oyuncu}{etiket}")
                with st.expander("⏮️ Maçtan Bir Önceki Kadro & Değişiklikler", expanded=False):
                    if dep_giren or dep_cikan:
                        if dep_giren:
                            st.success("Girenler: " + ", ".join(dep_giren))
                        if dep_cikan:
                            st.warning("Çıkanlar: " + ", ".join(dep_cikan))
                    else:
                        st.caption("Son kontrolden bu yana kadro farkı yok.")
                    for oyuncu in dep_onceki:
                        st.write(f"• {oyuncu}")

        with st.expander("🚩 Korner İstatistikleri"):
            kc1, kc2, kc3 = st.columns(3)
            kc1.metric(f"🏠 {ev}", f"{sonuc.get('ev_korner_ort', 0)}")
            kc2.metric(f"✈️ {dep}", f"{sonuc.get('dep_korner_ort', 0)}")
            kc3.metric("🚩 Toplam", f"{sonuc.get('toplam_korner_ort', 0)}")

        st.markdown("<div class='ana-kart'><b>FutXG AI Gol Dakikası Yoğunluğu (%)</b>", unsafe_allow_html=True)
        grafik_df = pd.DataFrame(
            {ev: sonuc.get("ev_dk_yogunluk", []), dep: sonuc.get("dep_dk_yogunluk", [])},
            index=sonuc.get("dakika_araliklari", [])
        )
        st.area_chart(grafik_df, color=["#eab308", "#8b5cf6"])
        st.markdown("</div>", unsafe_allow_html=True)

with sekme2:
    st.info("Günlük 4'lü kombine görünümü aktif; maç seçimi için 1. sekmeyi kullanabilirsiniz.")

with sekme3:
    st.subheader("🔴 Canlı Maçlar")
    if not canli_maclar:
        st.info("Şu an canlı maç bulunmuyor.")
    for cm in canli_maclar:
        c_comp = cm["competitions"][0]
        c_comps = c_comp["competitors"]
        c_ev = c_comps[0]["team"]["displayName"]
        c_dep = c_comps[1]["team"]["displayName"]
        c_skor = f"{c_comps[0].get('score', '0')} - {c_comps[1].get('score', '0')}"
        c_sonuc = gercek_veri_ve_analiz(cm)
        canli_baski_karti(
            cm["status"]["type"]["shortDetail"],
            (cm.get("league") or {}).get("name", "Lig"),
            c_ev, c_dep, c_skor, c_sonuc["ev_hak"], 100 - c_sonuc["ev_hak"],
            c_sonuc["gol_beklentisi"], c_sonuc["canli_ozet_ev"], c_sonuc["canli_ozet_dep"]
        )

with sekme4:
    st.subheader(f"🏁 Sonuçlanan Maçlar ({secilen_tarih_yazili})")
    if not biten_maclar:
        st.info("Bu tarihte sonuçlanmış maç bulunmuyor.")
    for bm in biten_maclar:
        b_comp = bm["competitions"][0]
        b_comps = b_comp["competitors"]
        b_ev = b_comps[0]["team"]["displayName"]
        b_dep = b_comps[1]["team"]["displayName"]
        _, b_saat, _ = tr_tarih_saat_bul(bm)
        st.markdown(f"""
        <div class="sonuc-kart">
            <b>{secilen_tarih_yazili} {b_saat} TSİ</b> — 🏠 {b_ev} <b>{b_comps[0].get('score', '0')} - {b_comps[1].get('score', '0')}</b> ✈️ {b_dep}
        </div>
        """, unsafe_allow_html=True)
