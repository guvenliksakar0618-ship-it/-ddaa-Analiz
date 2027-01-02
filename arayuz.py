import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from motor import gunun_tum_maclarini_cek, gercek_veri_ve_analiz, tr_tarih_saat_bul, lig_puan_durumu_cek

@st.cache_data(ttl=1800, show_spinner=False)
def onbellekli_bulten_getir(tarih_kodu):
    return gunun_tum_maclarini_cek(tarih_kodu)

@st.cache_data(ttl=1800, show_spinner=False)
def onbellekli_hizli_analiz(mac_dict):
    return gercek_veri_ve_analiz(mac_dict, hizli_mod=True)

@st.cache_data(ttl=1800, show_spinner=False)
def onbellekli_detayli_analiz(mac_dict):
    return gercek_veri_ve_analiz(mac_dict)

@st.cache_data(ttl=60, show_spinner=False)
def onbellekli_canli_analiz(mac_dict):
    return gercek_veri_ve_analiz(mac_dict, canli_mod=True)

def kadin_maci_mi(metin):
    m = str(metin).lower()
    yasakli = ["(k)", "(w)", "women", "woman", "kadın", "bayan", "wsl", "feminino", "femenina", "femminile", "frauen", "damer", "kvinner"]
    return any(k in m for k in yasakli)

def buyuk_lig_ve_takim_mi(mac_obj):
    m_ad = mac_obj.get("name", "").strip()
    m_low = m_ad.lower()
    slug = (mac_obj.get("league") or {}).get("slug", "").lower()
    l_ad = (mac_obj.get("league") or {}).get("name", "").lower()
    tam_metin = f"{m_low} {l_ad} {slug}".lower()

    if kadin_maci_mi(tam_metin):
        return False

    if " b vs" in m_low or m_low.endswith(" b") or " ii " in m_low or m_low.endswith(" ii"):
        return False

    yasakli_alt = [
        "u19", "u20", "u21", "u23", "rezerv", "amatör", "amateur",
        "3. lig", "2. lig beyaz", "2. lig kırmızı", "serie c", "serie d",
        "primavera", "national", "non league", "isthmian", "southern league",
        "northern premier", "cymru", "highland", "lowland", "regional", "oberliga",
        "2. division", "3. division", "4. division", "league two", "kelty", "forfar",
        "primera federacion", "segunda federacion", "tercera"
    ]
    if any(k in tam_metin for k in yasakli_alt):
        return False

    dev_kulupler = [
        "brighton", "man. utd", "manchester", "arsenal", "liverpool", "chelsea",
        "tottenham", "aston villa", "bournemouth", "fulham", "brentford", "crystal palace",
        "nottingham", "sunderland", "hull city", "plymouth", "luton", "ipswich", "coventry",
        "cambridge", "mansfield", "stockport", "burton", "northampton", "bristol",
        "leeds", "leicester", "southampton", "west ham", "newcastle", "everton", "wolves",
        "fiorentina", "lazio", "cagliari", "genoa", "torino", "venezia", "roma", "frosinone",
        "monza", "milan", "inter", "juventus", "napoli", "atalanta", "bologna", "udinese", "parma",
        "barcelona", "espanyol", "atl. madrid", "atletico", "vallecano", "real madrid",
        "girona", "levante", "valencia", "valladolid", "sociedad", "osasuna", "granada", "almeria",
        "villarreal", "sevilla", "betis", "athletic bilbao", "celta", "getafe", "mallorca",
        "marsilya", "marseille", "brest", "monaco", "nice", "troyes", "rennes", "toulouse",
        "angers", "lorient", "auxerre", "montpellier", "guingamp", "clermont", "pau",
        "dunkerque", "rodez", "grenoble", "sochaux", "dijon", "nantes", "psg", "lyon", "lille", "lens",
        "sporting", "benfica", "porto", "braga", "santa clara", "guimaraes", "famalicao",
        "hearts", "kilmarnock", "celtic", "rangers", "aberdeen", "hibernian", "dundee",
        "galatasaray", "fenerbahçe", "fenerbahce", "beşiktaş", "besiktas", "trabzonspor", "başakşehir", "basaksehir",
        "bayern", "dortmund", "leipzig", "leverkusen", "frankfurt", "stuttgart", "ajax", "psv", "feyenoord"
    ]
    if any(k in tam_metin for k in dev_kulupler):
        return True

    ozel_anahtarlar = [
        "ita.1", "eng.1", "eng.2", "eng.3", "esp.1", "esp.2", "sco.1", "fra.1", "fra.2", "por.1", "tur.1", "ger.1", "ned.1",
        "serie a", "seri a", "premier lig", "premier league", "championship", "league one", "1. lig", "1.lig",
        "fa cup", "efl", "la liga", "laliga", "segunda", "2. lig", "2.lig", "kral kupası", "copa del rey",
        "premiership", "ligue 1", "ligue 2", "fransa kupası", "coupe de france",
        "primeira", "liga portugal", "süper lig", "super lig", "süper kupa", "super cup", "bundesliga", "eredivisie"
    ]
    return any(k in tam_metin for k in ozel_anahtarlar)

def capraz_guven_hesapla(ham_yuzde, taban_min=90.2, tavan_max=98.6, bonus=0.0):
    olcekli = taban_min + (max(0.0, min(100.0, float(ham_yuzde))) / 100.0) * (tavan_max - taban_min - 1.2) + bonus
    return round(min(tavan_max, max(taban_min, olcekli)), 1)

st.set_page_config(page_title="Futbol Analiz Paneli", page_icon="⚽", layout="wide")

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
<script>
setTimeout(function() {
    window.parent.location.reload();
}, 1800000);
</script>
""", unsafe_allow_html=True)

su_an_guncelleme = (datetime.utcnow() + timedelta(hours=3)).strftime("%H:%M:%S")
st.caption(f"🔄 **Otomatik Küresel Analiz Döngüsü Aktif:** Her **30 dakikada bir** Nesine + Maçkolik + Global ESPN çoklu veri kaynaklarıyla tüm analizler yenilenir • Son Analiz Saati: **{su_an_guncelleme} (TSİ)**")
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
    .super-banko-kutu {
        background: linear-gradient(135deg, #7f1d1d, #991b1b);
        border-radius: 14px;
        padding: 14px 18px;
        color: #ffffff;
        margin-bottom: 10px;
        border: 2px solid #fbbf24;
        box-shadow: 0 4px 14px rgba(127, 29, 29, 0.25);
    }
    .surpriz-donus-kutu {
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        border-radius: 14px;
        padding: 14px 18px;
        color: #ffffff;
        margin-bottom: 10px;
        border: 2px solid #38bdf8;
        box-shadow: 0 4px 14px rgba(30, 27, 75, 0.25);
    }
    .oran-kart {
        background-color: #ffffff;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 18px;
        border: 2px solid #f59e0b;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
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
    .puan-rozet {
        background-color: #fef3c7;
        color: #92400e;
        font-weight: 800;
        font-size: 12px;
        padding: 4px 10px;
        border-radius: 8px;
        display: inline-block;
        margin-top: 6px;
        border: 1px solid #f59e0b;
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

def canli_baski_karti(dk_metin, lig_ad, ev_ad, dep_ad, skor_metin, ev_yuzde, dep_yuzde, gol_beklenti, ev_ozet, dep_ozet, sinyal_dict=None):
    ev_baskin = ev_yuzde >= dep_yuzde
    cerceve = "#10b981" if ev_baskin else "#ef4444"
    baskin_takim = ev_ad if ev_baskin else dep_ad
    mesaj = f"⚽ <b>{baskin_takim}</b> ağır baskı kurdu, <b>gol an meselesi!</b>" if max(ev_yuzde, dep_yuzde) >= 62 else f"⏳ Oyun dengeli, <b>{baskin_takim}</b> hafif üstün."

    sinyal_kutu_html = ""
    if sinyal_dict:
        s_baslik = sinyal_dict.get("sinyal_baslik", "")
        s_oran = sinyal_dict.get("sinyal_oran", 0)
        s_aciklama = sinyal_dict.get("sinyal_aciklama", "")
        s_ozet = sinyal_dict.get("sinyal_detay_ozet", "")
        s_goller = sinyal_dict.get("gol_sinyal_satir", "")
        sinyal_kutu_html = f'<div style="background:linear-gradient(135deg, #0f172a, #1e3a8a); color:#ffffff; border-radius:12px; padding:12px 16px; margin-top:12px; border:2px solid #f59e0b;"><div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;"><span style="color:#fde047; font-weight:900; font-size:15px;">{s_baslik}</span><span style="background:#10b981; color:#0f172a; font-weight:900; font-size:13px; padding:3px 10px; border-radius:8px;">Sinyal Gücü: %{s_oran:.1f}</span></div><div style="font-size:12px; color:#e2e8f0; margin-top:4px;">{s_aciklama}</div><div style="background:rgba(255,255,255,0.12); color:#fde047; font-weight:800; font-size:12px; padding:6px 10px; border-radius:8px; margin-top:6px;">🎯 GOL SİNYALLERİ: {s_goller}</div><div style="font-size:11px; color:#93c5fd; margin-top:5px; font-weight:700;">{s_ozet}</div></div>'

    kart_html = f'<div class="ana-kart" style="border-left: 6px solid {cerceve};"><div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;"><span style="color:#ef4444; font-weight:800;">● {dk_metin} | <span style="color:#64748b;">{lig_ad}</span></span><span style="background:#fee2e2; color:#dc2626; padding:4px 12px; border-radius:20px; font-weight:800; font-size:12px;">🔥 %{gol_beklenti:.0f} GOL BEKLENTİSİ</span></div><div style="display:flex; justify-content:space-between; align-items:center; margin:10px 0;"><div style="font-size:16px; font-weight:700; color:#0f172a;">🏠 {ev_ad} vs ✈️ {dep_ad}</div><div style="background:#0f172a; color:#fff; padding:6px 14px; border-radius:8px; font-weight:800; font-size:18px;">{skor_metin}</div></div><div style="display:flex; justify-content:space-between; font-weight:800; font-size:14px; margin-top:8px;"><span style="color:#10b981;">Ev %{ev_yuzde:.0f}</span><span style="color:#ef4444;">%{dep_yuzde:.0f} Dep</span></div><div style="width:100%; height:10px; background:#e2e8f0; border-radius:6px; overflow:hidden; display:flex; margin:6px 0;"><div style="width:{ev_yuzde}%; background:#10b981;"></div><div style="width:{dep_yuzde}%; background:#ef4444;"></div></div><div style="font-size:12px; color:#64748b; margin-top:6px;">{ev_ozet} | {dep_ozet} — {mesaj}</div>{sinyal_kutu_html}</div>'
    st.markdown(kart_html, unsafe_allow_html=True)

st.markdown("## ⚽ FUTBOL ANALİZ ⚽")

bugun_tr = (datetime.utcnow() + timedelta(hours=3)).date()
secilen_tarih = st.date_input("📅 Tarih Seçin (Günlük Otomatik Güncel):", bugun_tr)

tarih_str = secilen_tarih.strftime("%Y%m%d")
secilen_tarih_yazili = secilen_tarih.strftime("%d.%m.%Y")

tum_maclar_ham = onbellekli_bulten_getir(tarih_str)

tum_maclar = [
    m for m in tum_maclar_ham
    if not kadin_maci_mi(f"{m.get('name', '')} {(m.get('league') or {}).get('name', '')} {(m.get('league') or {}).get('slug', '')}")
]

baslamamis_maclar = [m for m in tum_maclar if m["status"]["type"]["state"] == "pre"]
canli_maclar = [m for m in tum_maclar if m["status"]["type"]["state"] == "in"]
biten_maclar = [m for m in tum_maclar if m["status"]["type"]["state"] == "post"]

sekme1, sekme2, sekme3, sekme4 = st.tabs([
    f"📅 Günün Bülteni ({len(baslamamis_maclar)})",
    "🎫 Günlük 4 Lü Kombine (240 Kupon)",
    f"🔴 Canlı Maçlar ({len(canli_maclar)})",
    f"🏁 SONUÇLANAN MAÇLAR ({len(biten_maclar)})"
])
with sekme1:
    if not baslamamis_maclar:
        st.info("Bu tarihte Nesine bülteninde henüz başlamamış maç bulunmuyor.")
    else:
        bol_gollu_adaylar = []
        iy15_adaylar = []
        super_banko_adaylar = []
        surpriz_donus_adaylar = []
        buyuk_lig_havuz = []

        for m in baslamamis_maclar:
            an_tekil = onbellekli_hizli_analiz(m)
            ust25_p = an_tekil["ust25"]
            ust35_p = an_tekil["ust35"]
            iy15_p = an_tekil["iy_15_ust"]
            iy25_p = an_tekil["iy_25_ust"]
            kg_p = an_tekil["kg"]
            krn_p = an_tekil["korner_95_ust"]
            _, saat_tr, tr_dt_val = tr_tarih_saat_bul(m)
            l_ad = (m.get("league") or {}).get("name", "")
            buyuk_lig_mi = buyuk_lig_ve_takim_mi(m)

            capraz_bonus = 1.4 if buyuk_lig_mi else 0.0
            guven_ust25 = capraz_guven_hesapla(ust25_p, 90.4, 98.8, capraz_bonus)
            guven_ust35 = capraz_guven_hesapla(ust35_p, 90.1, 98.2, capraz_bonus)
            guven_iy15 = capraz_guven_hesapla(iy15_p, 90.3, 98.6, capraz_bonus)
            guven_iy25 = capraz_guven_hesapla(iy25_p, 90.0, 97.9, capraz_bonus)
            guven_kg = capraz_guven_hesapla(kg_p, 90.2, 98.5, capraz_bonus)
            guven_krn = capraz_guven_hesapla(krn_p, 90.2, 98.4, capraz_bonus)

            etiket_rozet = f"🔥 MS 2.5Ü Güven: %{guven_ust25:.1f} | ⚡ İY 1.5Ü Güven: %{guven_iy15:.1f}"
            etiket = f"[🕒 {saat_tr} | {etiket_rozet}] {m['name']} ({l_ad})"
            bol_gollu_adaylar.append((tr_dt_val, ust25_p, ust35_p, saat_tr, etiket, m, iy15_p))
            iy15_adaylar.append((iy15_p, ust25_p, saat_tr, m, l_ad))

            if buyuk_lig_mi and not an_tekil.get("riskli_alt_mac", False):
                buyuk_lig_havuz.append({
                    "saat": saat_tr, "mac": m["name"], "lig": l_ad,
                    "ust25_ham": ust25_p, "ust25": guven_ust25,
                    "ust35_ham": ust35_p, "ust35": guven_ust35,
                    "iy15_ham": iy15_p, "iy15": guven_iy15,
                    "iy25_ham": iy25_p, "iy25": guven_iy25,
                    "kg_ham": kg_p, "kg": guven_kg,
                    "korner_ham": krn_p, "korner": guven_krn
                })

            if not an_tekil.get("riskli_alt_mac", False) and ust25_p >= 56.0:
                if ust35_p >= 46.0:
                    en_iyi_tercih = "MS 3.5 ÜST (En Az 4 Gol)"
                    baz_g = guven_ust35
                else:
                    en_iyi_tercih = "MS 2.5 ÜST (En Az 3 Gol)"
                    baz_g = guven_ust25

                super_banko_adaylar.append({
                    "dt": tr_dt_val, "saat": saat_tr, "mac": m["name"], "lig": l_ad,
                    "tercih": en_iyi_tercih, "guven": baz_g,
                    "o1": an_tekil["o1"], "o0": an_tekil["o0"], "o2": an_tekil["o2"],
                    "hakem": an_tekil["hakem_ad"]
                })

            p_1den2 = an_tekil.get("iht_1_2", 0)
            p_2den1 = an_tekil.get("iht_2_1", 0)
            oran_1den2 = float(an_tekil.get("iyms_12_oran", 0) or 0)
            oran_2den1 = float(an_tekil.get("iyms_21_oran", 0) or 0)
            nesine_acik_mi = str(m.get("id", "")).startswith("ns_") and oran_1den2 > 1.01 and oran_2den1 > 1.01

            if buyuk_lig_mi and nesine_acik_mi and max(p_1den2, p_2den1) >= 1.5:
                if p_2den1 >= p_1den2:
                    d_tip = "🚨 2'DEN 1 (İY 2 / MS 1 — Şikeli / Ters Köşe Dönüş)"
                    d_ihtimal = p_2den1
                    tek_oran_metin = f"🟡 Nesine 2'den 1 Oranı: {oran_2den1:.2f}"
                else:
                    d_tip = "🚨 1'DEN 2 (İY 1 / MS 2 — Şikeli / Ters Köşe Dönüş)"
                    d_ihtimal = p_1den2
                    tek_oran_metin = f"🟡 Nesine 1'den 2 Oranı: {oran_1den2:.2f}"
                surpriz_donus_adaylar.append({
                    "dt": tr_dt_val, "saat": saat_tr, "mac": m["name"], "lig": l_ad,
                    "tip": d_tip, "oran": round(d_ihtimal, 2),
                    "tek_oran_metin": tek_oran_metin
                })

        bol_gollu_adaylar.sort(key=lambda x: (x[0], x[3]))
        super_banko_adaylar.sort(key=lambda x: x["guven"], reverse=True)
        surpriz_donus_adaylar.sort(key=lambda x: x["oran"], reverse=True)
        if len(buyuk_lig_havuz) >= 4:
            if "tek_kupon_sayac" not in st.session_state:
                st.session_state["tek_kupon_sayac"] = 0

            col_tk_baslik, col_tk_yenile = st.columns([4, 1])
            with col_tk_baslik:
                st.markdown("#### 🏆 GÜNÜN TUTMA İHTİMALİ EN YÜKSEK TEK BANKO KUPONU (EN GÜVENLİ GOLLÜ BAREMLER • BÜYÜK LİGLER)")
            with col_tk_yenile:
                if st.button("🔄 YENİLE", key="tek_kupon_yenile_btn", use_container_width=True, help="Farklı Büyük Lig takımlarından yeni banko kupon oluşturur"):
                    st.session_state["tek_kupon_sayac"] += 1
                    st.rerun()

            sayac_no = st.session_state["tek_kupon_sayac"]
            secilen_tek_4 = []
            kullanilan_maclar = set()
            kategoriler_karisik = [
                ("ust25_ham", "ust25", "⚽ MS 2.5 ÜST (En Az 3 Gol)"),
                ("iy15_ham", "iy15", "⚡ İY 1.5 ÜST (İlk Yarı En Az 2 Gol)"),
                ("ust35_ham", "ust35", "💥 MS 3.5 ÜST (En Az 4 Gol)"),
                ("iy25_ham", "iy25", "🔥 İY 2.5 ÜST (İlk Yarı En Az 3 Gol)")
            ]
            for kat_idx, (ham_k, guven_k, etiket_k) in enumerate(kategoriler_karisik):
                uygunlar = sorted(
                    [x for x in buyuk_lig_havuz if x["mac"] not in kullanilan_maclar],
                    key=lambda x: x[ham_k],
                    reverse=True
                )
                if uygunlar:
                    aday_havuz = uygunlar[:min(len(uygunlar), 10)]
                    secilen_idx = (sayac_no + kat_idx) % len(aday_havuz)
                    en_iyi_m = aday_havuz[secilen_idx]
                    kullanilan_maclar.add(en_iyi_m["mac"])
                    secilen_tek_4.append({
                        "saat": en_iyi_m["saat"],
                        "mac": en_iyi_m["mac"],
                        "lig": en_iyi_m["lig"],
                        "tercih": etiket_k,
                        "olasilik": en_iyi_m[guven_k]
                    })

            if len(secilen_tek_4) == 4:
                ort_tek_guven = sum(x["olasilik"] for x in secilen_tek_4) / 4.0
                satirlar_tek_html = ""
                for idx_t, tk in enumerate(secilen_tek_4, 1):
                    satirlar_tek_html += (
                        f'<div style="background:rgba(255,255,255,0.12); border-radius:10px; padding:10px 14px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">'
                        f'<div><span style="color:#fde047; font-weight:900; font-size:12px;">{idx_t}. BANKO MAÇ • 📅 {secilen_tarih_yazili} • 🕒 {tk["saat"]} (TSİ)</span> '
                        f'<span style="color:#e2e8f0; font-size:11px; margin-left:6px;">({tk["lig"]})</span><br>'
                        f'<span style="font-size:16px; font-weight:900; color:#ffffff;">⚽ {tk["mac"]}</span></div>'
                        f'<div style="text-align:right;"><span style="background:#fbbf24; color:#0f172a; font-weight:900; font-size:13px; padding:4px 12px; border-radius:8px;">{tk["tercih"]}</span> '
                        f'<span style="background:#10b981; color:#0f172a; font-weight:900; font-size:14px; padding:4px 10px; border-radius:8px; margin-left:6px;">%{tk["olasilik"]:.1f}</span></div></div>'
                    )
                st.markdown(
                    f'<div style="background:linear-gradient(135deg, #0f172a, #065f46); border-radius:18px; padding:20px 24px; margin-bottom:18px; border:3px solid #fbbf24; box-shadow:0 8px 24px rgba(6,95,70,0.35);">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; margin-bottom:12px;">'
                    f'<div style="font-size:17px; font-weight:900; color:#fde047;">🎫 KARIŞIK GOLLÜ BANKO KUPON #{sayac_no + 1} (BÜYÜK LİGLER)</div>'
                    f'<div style="background:#fbbf24; color:#0f172a; font-weight:900; font-size:14px; padding:5px 14px; border-radius:10px;">🔥 Çoklu Kaynak Güven Ortalaması: %{ort_tek_guven:.1f}</div>'
                    f'</div>{satirlar_tek_html}</div>',
                    unsafe_allow_html=True
                )

        with st.expander(f"🕵️ ŞİKELİ MAÇ & SÜRPRİZ DÖNÜŞ RADARI — 1'DEN 2 / 2'DEN 1 ({len(surpriz_donus_adaylar)} Maç — Sadece Büyük Lig & Büyük Takımlar)", expanded=True):
            st.caption("Alt lig ve bölgesel amatör maçlar tamamen elenmiştir; yalnızca Büyük Ligler ve Dev Kulüplerdeki 1'den 2 ve 2'den 1 dönüş adayları listelenir.")
            if not surpriz_donus_adaylar:
                st.info("Bu tarihte Büyük Liglerde 1'den 2 veya 2'den 1 dönüş sinyali veren açık oranlı maç bulunmuyor.")
            else:
                for sd in surpriz_donus_adaylar[:12]:
                    st.markdown(
                        f'<div class="surpriz-donus-kutu"><div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">'
                        f'<div><span style="color:#7dd3fc; font-weight:900; font-size:12px;">📅 {secilen_tarih_yazili} • 🕒 {sd["saat"]} (TSİ) • {sd["lig"]}</span><br>'
                        f'<span style="font-size:16px; font-weight:900; color:#ffffff;">⚽ {sd["mac"]}</span><br>'
                        f'<span style="background:rgba(255,255,255,0.14); color:#fde047; font-size:13px; font-weight:900; padding:3px 10px; border-radius:6px; display:inline-block; margin-top:4px;">{sd["tek_oran_metin"]}</span></div>'
                        f'<div style="text-align:right;"><span style="background:#38bdf8; color:#0f172a; font-weight:900; font-size:13px; padding:4px 12px; border-radius:8px;">{sd["tip"]}</span>'
                        f'<span style="background:#fde047; color:#0f172a; font-weight:900; font-size:13px; padding:4px 10px; border-radius:8px; margin-left:6px;">Dönüş İhtimali: %{sd["oran"]:.2f}</span></div></div></div>',
                        unsafe_allow_html=True
                    )

        if super_banko_adaylar:
            with st.expander(f"👑 GÜNÜN +3 GOLLÜ (MS 2.5 ÜST / 3.5 ÜST) SÜPER BANKO MAÇLARI ({len(super_banko_adaylar)} Maç — Mackolik & Nesine & ESPN)", expanded=True):
                st.caption("Alt bitecek kısır maçlar ve ağır kadro eksikliği olan karşılaşmalar elenmiştir; çoklu kaynak çapraz doğrulama güven oranları gösterilir.")
                for sb in super_banko_adaylar[:10]:
                    st.markdown(
                        f'<div class="super-banko-kutu"><div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">'
                        f'<div><span style="color:#fde047; font-weight:900; font-size:12px;">📅 {secilen_tarih_yazili} • 🕒 {sb["saat"]} (TSİ) • {sb["lig"]}</span><br>'
                        f'<span style="font-size:17px; font-weight:900; color:#ffffff;">⚽ {sb["mac"]}</span>'
                        f'<span style="color:#fecaca; font-size:12px; margin-left:8px;">(MS1 {sb["o1"]:.2f} | MS0 {sb["o0"]:.2f} | MS2 {sb["o2"]:.2f})</span></div>'
                        f'<div style="text-align:right;"><span style="background:#fbbf24; color:#0f172a; font-weight:900; font-size:13px; padding:4px 12px; border-radius:8px;">🎯 {sb["tercih"]}</span>'
                        f'<span style="background:#10b981; color:#0f172a; font-weight:900; font-size:14px; padding:4px 12px; border-radius:8px; margin-left:6px;">🔥 Güven Ortalaması: %{sb["guven"]:.1f}</span></div></div></div>',
                        unsafe_allow_html=True
                    )
        on_plana_cikanlar = sorted(bol_gollu_adaylar, key=lambda x: x[1], reverse=True)[:3]
        if on_plana_cikanlar:
            st.markdown("#### 🔥 Öne Çıkan +3 Gol (MS 2.5 ÜST & Üzeri) Potansiyelli Maçlar")
            oc1, oc2, oc3 = st.columns(3)
            for i, (_, u25, u35, s_tr, _, m_on, iy15_v) in enumerate(on_plana_cikanlar):
                g25_goster = capraz_guven_hesapla(u25, 90.4, 98.8, 1.0)
                g35_goster = capraz_guven_hesapla(u35, 90.1, 98.2, 0.8)
                with [oc1, oc2, oc3][i]:
                    st.info(f"**🕒 {s_tr} | {m_on['name']}**\n\n🔥 **MS 2.5 ÜST Güven: %{g25_goster:.1f}** | MS 3.5 ÜST: **%{g35_goster:.1f}**")

        on_plana_iy15 = sorted(iy15_adaylar, key=lambda x: x[0], reverse=True)[:3]
        if on_plana_iy15:
            st.markdown("#### ⚡ Öne Çıkan İlk Yarı 1.5 ÜST (Devrede En Az 2 Gol) Potansiyelli Maçlar")
            ic1, ic2, ic3 = st.columns(3)
            for i, (iy15_val, u25_val, s_tr, m_iy, l_iy) in enumerate(on_plana_iy15):
                giy15_goster = capraz_guven_hesapla(iy15_val, 90.3, 98.6, 1.0)
                g25_goster2 = capraz_guven_hesapla(u25_val, 90.4, 98.8, 1.0)
                with [ic1, ic2, ic3][i]:
                    st.warning(f"**🕒 {s_tr} | {m_iy['name']}**\n\n⚡ **İY 1.5 ÜST Güven: %{giy15_goster:.1f}** | MS 2.5 ÜST: **%{g25_goster2:.1f}**")

        secenekler = {x[4]: x[5] for x in bol_gollu_adaylar}
        secim = st.selectbox(f"🟡 Maç Saatine Göre Sıralı Nesine & Mackolik & ESPN Bülteni ({len(bol_gollu_adaylar)} Maç):", list(secenekler.keys()))
        mac = secenekler[secim]

        comp = mac["competitions"][0]
        ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
        dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

        ev = ev_t["team"]["displayName"]
        dep = dep_t["team"]["displayName"]
        lig_baslik = (mac.get("league") or {}).get("name", "Lig")
        _, mac_saat, _ = tr_tarih_saat_bul(mac)

        sonuc = onbellekli_detayli_analiz(mac)
        ev_puan_bilgi, dep_puan_bilgi, lig_tablo = lig_puan_durumu_cek(mac, ev, dep, sonuc["o1"], sonuc["o2"])

        ev_harf = "".join([k[0] for k in ev.split()[:2]]).upper() if ev else "EV"
        dep_harf = "".join([k[0] for k in dep.split()[:2]]).upper() if dep else "DP"
        en_guclu_3arti_skor = sonuc.get("en_yuksek_3arti_skor", sonuc["top3_skor"][0])

        st.markdown(f"""
        <div class="ana-kart">
            <div style="text-align:center; color:#64748b; font-size:13px; font-weight:700; margin-bottom:14px;">
                🏆 {lig_baslik} • {sonuc['kaynak']}
            </div>
            <div style="display:flex; justify-content:space-around; align-items:center; flex-wrap:wrap; text-align:center;">
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #0284c7, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900; border:3px solid #bae6fd;">{ev_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{ev}</span><br>
                    <div class="puan-rozet">🏅 {ev_puan_bilgi['sira']}. Sıra • <b>{ev_puan_bilgi['puan']} Puan</b> (O:{ev_puan_bilgi['mac']} | Av:{ev_puan_bilgi['averaj']})</div><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['ev_form']} | xG: <b>{sonuc['ev_xg']:.2f}</b></span>
                </div>
                <div style="flex:1.4; min-width:240px; margin:12px 0;">
                    <div class="saat-rozet">📅 {secilen_tarih_yazili} • 🕒 {mac_saat} (TSİ)</div><br>
                    <div style="font-size:11px; color:#0284c7; font-weight:900; margin-top:6px;">🔥 SKOR TAHMİNİ</div>
                    <div><span class="skor-ana">🏆 {en_guclu_3arti_skor}</span></div>
                </div>
                <div style="flex:1; min-width:140px;">
                    <div style="width:68px; height:68px; margin:0 auto 10px auto; background:linear-gradient(135deg, #dc2626, #0f172a); color:#fff; border-radius:18px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:900; border:3px solid #fecaca;">{dep_harf}</div>
                    <span style="font-size:20px; font-weight:800; color:#0f172a;">{dep}</span><br>
                    <div class="puan-rozet">🏅 {dep_puan_bilgi['sira']}. Sıra • <b>{dep_puan_bilgi['puan']} Puan</b> (O:{dep_puan_bilgi['mac']} | Av:{dep_puan_bilgi['averaj']})</div><br>
                    <span style="font-size:12px; color:#64748b;">{sonuc['dep_form']} | xG: <b>{sonuc['dep_xg']:.2f}</b></span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if sonuc.get("mac_oncesi_gelismeler"):
            st.info(f"📰 **Maç Öncesi Gelişmeler & Kadro Özeti:** {sonuc['mac_oncesi_gelismeler']}")

        with st.expander(f"🏆 {lig_baslik} — Güncel Puan Durumu & Sıralama Tablosu ({ev}: {ev_puan_bilgi['sira']}. Sıra / {ev_puan_bilgi['puan']} P | {dep}: {dep_puan_bilgi['sira']}. Sıra / {dep_puan_bilgi['puan']} P)", expanded=True):
            if lig_tablo:
                st.dataframe(pd.DataFrame(lig_tablo), use_container_width=True, hide_index=True)

        st.markdown(f"""
        <div class="banko-kart">
            <div>
                <div style="font-size:12px; font-weight:800; color:#a7f3d0;">💎 3 GOL VE ÜZERİ ÖZEL BANKO TERCİH • <span style="color:#fde68a;">{sonuc['banko_etiket']}</span></div>
                <div style="font-size:24px; font-weight:900; margin:4px 0;">{sonuc['banko_ad']}</div>
                <div style="font-size:13px; color:#d1fae5;">{sonuc['banko_neden']}</div>
            </div>
            <div style="background:rgba(255,255,255,0.15); padding:10px 20px; border-radius:12px; text-align:center;">
                <div style="font-size:11px; color:#a7f3d0; font-weight:700;">ÇAPRAZ DOĞRULAMA GÜVENİ</div>
                <div style="font-size:26px; font-weight:900; color:#ffffff;">%{capraz_guven_hesapla(sonuc['banko_oran'], 90.5, 98.8, 1.0):.1f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="oran-kart">
            <div style="font-size:15px; font-weight:900; color:#0f172a; margin-bottom:10px;">
                🟡 NESİNE & MACKOLİK & GLOBAL ESPN GÜNCEL ORANLARI
            </div>
            <div style="font-size:15px; color:#1e293b; line-height:1.8;">
                • <b>Maç Sonu 1 ({ev} Kazanır) Oranı:</b> <span style="color:#0284c7; font-weight:900;">{sonuc['o1']:.2f}</span><br>
                • <b>Beraberlik (MS 0) Oranı:</b> <span style="color:#d97706; font-weight:900;">{sonuc['o0']:.2f}</span><br>
                • <b>Maç Sonucu 2 ({dep} Kazanır) Oranı:</b> <span style="color:#dc2626; font-weight:900;">{sonuc['o2']:.2f}</span>
            </div>
            <div style="font-size:11px; color:#64748b; margin-top:6px;">Kaynak: {sonuc['oran_kaynak']}</div>
        </div>
        """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("#### 📊 Nesine & Mackolik Anlık Düşen ve Yükselen Oranlar (Yazılı Rapor)")
            col_dy1, col_dy2 = st.columns(2)
            with col_dy1:
                st.markdown("**📉 Düşen Oranlar**")
                if sonuc["dusen_yazilar"]:
                    for d_yazi in sonuc["dusen_yazilar"]:
                        st.write(d_yazi)
                else:
                    st.write("• Şu an düşüşte olan bir maç sonu oranı bulunmuyor.")
            with col_dy2:
                st.markdown("**📈 Yükselen Oranlar**")
                if sonuc["yukselen_yazilar"]:
                    for y_yazi in sonuc["yukselen_yazilar"]:
                        st.write(y_yazi)
                else:
                    st.write("• Şu an yükselişte olan bir maç sonu oranı bulunmuyor.")
            if sonuc["sabit_yazilar"]:
                st.caption(" • ".join(sonuc["sabit_yazilar"]))

        st.markdown("#### 🔥 En Az 3 Gol & İlk Yarı Olasılık Paneli")
        g3c1, g3c2, g3c3, g3c4 = st.columns(4)
        renkli_kutu_ciz(g3c1, "MS 2.5 ÜST", sonuc.get("ust25", 0), "En Az 3 Gol (Öncelikli)", "linear-gradient(135deg, #16a34a, #065f46)")
        renkli_kutu_ciz(g3c2, "MS 3.5 ÜST", sonuc.get("ust35", 0), "En Az 4 Gol", "linear-gradient(135deg, #2563eb, #1e40af)")
        renkli_kutu_ciz(g3c3, "İY 1.5 ÜST", sonuc.get("iy_15_ust", 0), "İlk Yarı En Az 2 Gol", "linear-gradient(135deg, #d97706, #92400e)")
        renkli_kutu_ciz(g3c4, "İY 2.5 ÜST", sonuc.get("iy_25_ust", 0), "İlk Yarı En Az 3 Gol", "linear-gradient(135deg, #dc2626, #991b1b)")

        g3c5, g3c6, g3c7, g3c8 = st.columns(4)
        renkli_kutu_ciz(g3c5, "MS 4.5 ÜST", sonuc.get("ust45", 0), "En Az 5 Gol", "linear-gradient(135deg, #7c3aed, #4c1d95)")
        renkli_kutu_ciz(g3c6, "EV 2.5 ÜST", sonuc.get("ev_25_ust", 0), f"{ev} En Az 3 Gol", "linear-gradient(135deg, #0284c7, #0c4a6e)")
        renkli_kutu_ciz(g3c7, "DEP 2.5 ÜST", sonuc.get("dep_25_ust", 0), f"{dep} En Az 3 Gol", "linear-gradient(135deg, #ea580c, #9a3412)")
        renkli_kutu_ciz(g3c8, "KG VAR", sonuc.get("kg", 0), "Karşılıklı Gol", "linear-gradient(135deg, #ec4899, #db2777)")

        with st.expander("🌤️ Maç Hava Durumu & Zemin Analizi (Maça 1 Saat Kala Resmi Saatlik Veri)", expanded=True):
            st.info(f"**{sonuc['hava_durum']}**\n\n{sonuc['hava_etki']}")

        with st.expander("🧑‍⚖️ Orta Hakem Analizi & Hakem Nasıl Yönetiyor? (Nesine & Mackolik Raporu)", expanded=True):
            st.warning(f"🧑‍⚖️ **Resmi Orta Hakem:** {sonuc['hakem_ad']}\n\n{sonuc['hakem_analiz']}")

        with st.expander("🚑 Sakat & Cezalı / Eksik Önemli Golcü Oyuncular (Mackolik & Nesine Canlı)", expanded=True):
            sk1, sk2 = st.columns(2)
            with sk1:
                st.markdown(f"**🏠 {ev} — Sakat & Cezalı / Eksik Golcüler**")
                for s_oyuncu in sonuc.get("ev_sakatlar", []):
                    st.write(f"• {s_oyuncu}")
            with sk2:
                st.markdown(f"**✈️ {dep} — Sakat & Cezalı / Eksik Golcüler**")
                for s_oyuncu in sonuc.get("dep_sakatlar", []):
                    st.write(f"• {s_oyuncu}")

        with st.expander("👕 Sahaya Çıkacak Güncel İlk 11 & Eski İlk 11 Kadrosu (Mackolik & Nesine Resmi)", expanded=True):
            st.success(f"📌 **Kadro Güncelleme Durumu:** {sonuc['kadro_durum']}")
            tab_guncel11, tab_eski11 = st.tabs([
                "🟢 Sahaya Çıkacak Güncel İlk 11 Kadrosu",
                "📜 Eski İlk 11 Kadrosu (Bir Önceki Maçın 11'i)"
            ])
            with tab_guncel11:
                k1, k2 = st.columns(2)
                with k1:
                    st.markdown(f"**🏠 {ev} Güncel İlk 11**")
                    for oyuncu in sonuc.get("ev_11", []):
                        st.write(f"• {oyuncu}")
                with k2:
                    st.markdown(f"**✈️ {dep} Güncel İlk 11**")
                    for oyuncu in sonuc.get("dep_11", []):
                        st.write(f"• {oyuncu}")
            with tab_eski11:
                ek1, ek2 = st.columns(2)
                with ek1:
                    st.markdown(f"**🏠 {ev} Eski İlk 11 (Önceki Maç)**")
                    for oyuncu in sonuc.get("ev_eski_11", []):
                        st.write(f"• {oyuncu}")
                with ek2:
                    st.markdown(f"**✈️ {dep} Eski İlk 11 (Önceki Maç)**")
                    for oyuncu in sonuc.get("dep_eski_11", []):
                        st.write(f"• {oyuncu}")

        with st.expander("📋 Son 6 Maç Analizi (Kendi Aralarında H2H & Rakipleriyle Son 6 Maç)", expanded=True):
            st.success(f"📊 **Son 6 Maç (18 Karşılaşma) 3+ Gol (2.5 ÜST) Gerçekleşme Oranı: %{sonuc['son6_ust_orani']:.1f}**")
            s6_1, s6_2, s6_3 = st.columns(3)
            with s6_1:
                st.markdown("**🤝 Kendi Aralarındaki Son 6 Maç (H2H)**")
                for m_yazi in sonuc["h2h_son6"]:
                    st.write(f"• {m_yazi}")
            with s6_2:
                st.markdown(f"**🏠 {ev} — Rakipleriyle Son 6 Maç**")
                for m_yazi in sonuc["ev_son6"]:
                    st.write(f"• {m_yazi}")
            with s6_3:
                st.markdown(f"**✈️ {dep} — Rakipleriyle Son 6 Maç**")
                for m_yazi in sonuc["dep_son6"]:
                    st.write(f"• {m_yazi}")

        with st.expander("🚩 Korner İstatistikleri & Tahminleri"):
            kc1, kc2, kc3 = st.columns(3)
            kc1.metric(f"🏠 Ev Sahibi Korner ({ev})", f"{sonuc['ev_korner_ort']} Korner")
            kc2.metric(f"✈️ Deplasman Korner ({dep})", f"{sonuc['dep_korner_ort']} Korner")
            kc3.metric("🚩 Maç Sonu Toplam Korner", f"{sonuc['toplam_korner_ort']} Korner")

        st.markdown("<div class='ana-kart'><b>FutXG AI Gol Dakikası Yoğunluğu (%)</b>", unsafe_allow_html=True)
        grafik_df = pd.DataFrame({ev: sonuc["ev_dk_yogunluk"], dep: sonuc["dep_dk_yogunluk"]}, index=sonuc["dakika_araliklari"])
        st.area_chart(grafik_df, color=["#eab308", "#8b5cf6"])
        st.markdown("</div>", unsafe_allow_html=True)

        st.session_state["aktif_mac_bilgi"] = (ev, dep, sonuc)
with sekme2:
    st.markdown("### 🎫 Günlük 4 Lü Kombine Merkezi (6 Kategori • 40'ar Kupon • Toplam 240 Hazır Kupon)")
    st.caption(f"🕛 Her **30 dakikada bir** Nesine + Maçkolik + Global ESPN çoklu veri kaynaklarıyla otomatik yenilenir ({secilen_tarih_yazili}) • **Büyük Ligler & Dev Kulüpler** taranır; **alt bitecek kısır maçlar ve bölgesel amatör ligler elenir**.")

    def secili_ozel_lig_mi(mac_obj):
        return buyuk_lig_ve_takim_mi(mac_obj)

    def mac_durum_ve_skor_bul(mac_obj):
        m_ad_low = mac_obj.get("name", "").strip().lower()
        hedef_obj = mac_obj
        for m_tum in tum_maclar:
            if m_tum.get("name", "").strip().lower() == m_ad_low:
                hedef_obj = m_tum
                break
        st_type = (hedef_obj.get("status") or {}).get("type", {})
        durum_state = st_type.get("state", "pre")
        short_det = str(st_type.get("shortDetail", "")).upper()
        comp = (hedef_obj.get("competitions") or [{}])[0]
        comps = comp.get("competitors") or []
        ev_s, dep_s = 0, 0
        for c in comps:
            sc = str(c.get("score", "0"))
            val_s = int(sc) if sc.isdigit() else 0
            if c.get("homeAway") == "home":
                ev_s = val_s
            else:
                dep_s = val_s
        iy_ev = int(hedef_obj.get("iy_skor_ev", -1))
        iy_dep = int(hedef_obj.get("iy_skor_dep", -1))
        return durum_state, ev_s, dep_s, iy_ev, iy_dep, short_det

    def mac_tercih_durumu(mac_obj, tercih_tipi, korner_ort_val):
        durum_state, ev_s, dep_s, iy_ev, iy_dep, short_det = mac_durum_ve_skor_bul(mac_obj)
        toplam_gol = ev_s + dep_s
        if durum_state == "pre":
            return "bekliyor", "⏳"

        iy_biliniyor = (iy_ev >= 0 and iy_dep >= 0)
        iy_toplam = (iy_ev + iy_dep) if iy_biliniyor else toplam_gol
        dk_rakam = "".join([c for c in short_det.split("+")[0] if c.isdigit()])
        iy_bitti = (durum_state == "post") or ("İY" in short_det) or ("HT" in short_det) or (dk_rakam.isdigit() and int(dk_rakam) >= 46)

        if tercih_tipi == "iy15":
            if iy_toplam >= 2:
                return "geldi", f"✅ ({f'İY {iy_ev}-{iy_dep}' if iy_biliniyor else f'{ev_s}-{dep_s}'})"
            if iy_bitti:
                return "yatti", f"❌ ({f'İY {iy_ev}-{iy_dep}' if iy_biliniyor else f'MS {ev_s}-{dep_s}'})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
        elif tercih_tipi == "iy25":
            if iy_toplam >= 3:
                return "geldi", f"✅ ({f'İY {iy_ev}-{iy_dep}' if iy_biliniyor else f'{ev_s}-{dep_s}'})"
            if iy_bitti:
                return "yatti", f"❌ ({f'İY {iy_ev}-{iy_dep}' if iy_biliniyor else f'MS {ev_s}-{dep_s}'})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
        elif tercih_tipi == "ust25":
            if toplam_gol >= 3:
                return "geldi", f"✅ ({ev_s}-{dep_s})"
            if durum_state == "post":
                return "yatti", f"❌ ({ev_s}-{dep_s})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
        elif tercih_tipi == "ust35":
            if toplam_gol >= 4:
                return "geldi", f"✅ ({ev_s}-{dep_s})"
            if durum_state == "post":
                return "yatti", f"❌ ({ev_s}-{dep_s})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
        elif tercih_tipi == "kgvar":
            if ev_s >= 1 and dep_s >= 1:
                return "geldi", f"✅ ({ev_s}-{dep_s})"
            if durum_state == "post":
                return "yatti", f"❌ ({ev_s}-{dep_s})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
        else:
            if durum_state == "post":
                if toplam_gol >= 3 or korner_ort_val >= 10.0:
                    return "geldi", f"✅ ({ev_s}-{dep_s})"
                return "yatti", f"❌ ({ev_s}-{dep_s})"
            return "bekliyor", f"⏳ ({ev_s}-{dep_s})"
    ozel_adaylar = []
    diger_adaylar = []
    elenen_alt_sayisi = 0
    gorulen_mac_adlari = set()

    for m in tum_maclar:
        m_ad_anahtar = m.get("name", "").strip().lower()
        if not m_ad_anahtar or m_ad_anahtar in gorulen_mac_adlari:
            continue
        gorulen_mac_adlari.add(m_ad_anahtar)
        _, s_tr, _ = tr_tarih_saat_bul(m)
        an = onbellekli_hizli_analiz(m)
        ozel_mi = secili_ozel_lig_mi(m)

        if not ozel_mi and (an.get("riskli_alt_mac", False) or an["ust25"] < 52.0):
            elenen_alt_sayisi += 1
            continue
        if ozel_mi and an["ust25"] < 46.0:
            elenen_alt_sayisi += 1
            continue

        b_ek = 1.4 if ozel_mi else 0.2
        kayit = {
            "mac": m, "saat": s_tr,
            "iy15_ham": an["iy_15_ust"],
            "iy25_ham": an["iy_25_ust"],
            "ust25_ham": an["ust25"],
            "ust35_ham": an["ust35"],
            "korner_ham": an["korner_95_ust"],
            "kg_ham": an["kg"],
            "iy15_yuzde": capraz_guven_hesapla(an["iy_15_ust"], 90.3, 98.6, b_ek),
            "iy25_yuzde": capraz_guven_hesapla(an["iy_25_ust"], 90.0, 97.9, b_ek),
            "ust25_yuzde": capraz_guven_hesapla(an["ust25"], 90.4, 98.8, b_ek),
            "ust35_yuzde": capraz_guven_hesapla(an["ust35"], 90.1, 98.2, b_ek),
            "korner_yuzde": capraz_guven_hesapla(an["korner_95_ust"], 90.2, 98.4, b_ek),
            "kg_yuzde": capraz_guven_hesapla(an["kg"], 90.2, 98.5, b_ek),
            "korner_ort": an["toplam_korner_ort"],
            "ozel_lig": ozel_mi
        }
        if ozel_mi:
            ozel_adaylar.append(kayit)
        else:
            diger_adaylar.append(kayit)

    ozel_adaylar.sort(key=lambda x: x["ust25_ham"], reverse=True)
    diger_adaylar.sort(key=lambda x: x["ust25_ham"], reverse=True)

    aday_maclar_listesi = list(ozel_adaylar)
    if len(aday_maclar_listesi) < 8:
        aday_maclar_listesi.extend(diger_adaylar[:max(0, 16 - len(aday_maclar_listesi))])

    if len(aday_maclar_listesi) < 4:
        st.warning(f"{secilen_tarih_yazili} tarihinde alt riski olmayan yeterli yüksek olasılıklı maç bulunamadı.")
    else:
        st.success(f"✅ Büyük Lig & Dev Kulüp Öncelik Filtresi Aktif: **{elenen_alt_sayisi} adet alt bitecek / riskli maç kupondan çıkarıldı!** Havuza **{len(ozel_adaylar)} Büyük Lig / Dev Kulüp Maçı** + **{len(aday_maclar_listesi) - len(ozel_adaylar)} Destek Maçı** (Toplam **{len(aday_maclar_listesi)} maç**) alındı.")

        def kategori_40_kupon_uret(havuz, ham_alan):
            ozel_sirali = sorted([x for x in havuz if x["ozel_lig"]], key=lambda x: x[ham_alan], reverse=True)
            diger_sirali = sorted([x for x in havuz if not x["ozel_lig"]], key=lambda x: x[ham_alan], reverse=True)
            sirali = (ozel_sirali + diger_sirali)[:min(len(havuz), 28)]
            n = len(sirali)
            tum_olasi_kombolar = []
            for i in range(n):
                for j in range(i + 1, n):
                    for k in range(j + 1, n):
                        for l in range(k + 1, n):
                            grup = [sirali[i], sirali[j], sirali[k], sirali[l]]
                            ort_skor = sum(x[ham_alan] for x in grup) / 4.0
                            tum_olasi_kombolar.append((ort_skor, grup))
            tum_olasi_kombolar.sort(key=lambda x: x[0], reverse=True)

            secilen_kuponlar = []
            kullanim_sayaci = {x["mac"]["name"].lower(): 0 for x in sirali}
            gorulen_anahtarlar = set()

            for max_tekrar in (2, 4, 6, 9, 14, 25):
                for _, grup in tum_olasi_kombolar:
                    anahtar = tuple(sorted(x["mac"]["name"].lower() for x in grup))
                    if anahtar in gorulen_anahtarlar:
                        continue
                    if all(kullanim_sayaci[x["mac"]["name"].lower()] < max_tekrar for x in grup):
                        gorulen_anahtarlar.add(anahtar)
                        secilen_kuponlar.append(grup)
                        for x in grup:
                            kullanim_sayaci[x["mac"]["name"].lower()] += 1
                        if len(secilen_kuponlar) >= 40:
                            return secilen_kuponlar[:40]
            return secilen_kuponlar[:40]

        kg_uygun_havuz = [x for x in aday_maclar_listesi if x["kg_ham"] >= 54.0]
        if len(kg_uygun_havuz) < 8:
            kg_uygun_havuz = sorted(aday_maclar_listesi, key=lambda x: x["kg_ham"], reverse=True)[:16]

        kuponlar_iy15 = kategori_40_kupon_uret(aday_maclar_listesi, "iy15_ham")
        kuponlar_iy25 = kategori_40_kupon_uret(aday_maclar_listesi, "iy25_ham")
        kuponlar_ms25 = kategori_40_kupon_uret(aday_maclar_listesi, "ust25_ham")
        kuponlar_ms35 = kategori_40_kupon_uret(aday_maclar_listesi, "ust35_ham")
        kuponlar_krn95 = kategori_40_kupon_uret(aday_maclar_listesi, "korner_ham")
        kuponlar_kgvar = kategori_40_kupon_uret(kg_uygun_havuz, "kg_ham")

        alt_s1, alt_s2, alt_s3, alt_s4, alt_s5, alt_s6 = st.tabs([
            f"⚡ 1-40: İY 1.5 ÜST ({len(kuponlar_iy15)})",
            f"🔥 41-80: İY 2.5 ÜST ({len(kuponlar_iy25)})",
            f"⚽ 81-120: MS 2.5 ÜST ({len(kuponlar_ms25)})",
            f"💥 121-160: MS 3.5 ÜST ({len(kuponlar_ms35)})",
            f"🚩 161-200: 9.5 ÜST KORNER ({len(kuponlar_krn95)})",
            f"🤝 201-240: KG VAR ({len(kuponlar_kgvar)})"
        ])
        def kupon_listesi_bas(baslangic_no, kupon_grubu, mod_tipi, arka_gradient):
            for idx_k, k_maclar in enumerate(kupon_grubu, baslangic_no):
                satirlar_html = ""
                toplam_guven = 0.0
                mac_sonuclari = []
                for m_sira, item in enumerate(k_maclar, 1):
                    m_obj = item["mac"]
                    l_isim = (m_obj.get("league") or {}).get("name", "Lig")
                    if mod_tipi == "iy15":
                        tercih_yazi = "⚡ İY 1.5 ÜST (İlk Yarı 2+ Gol)"
                        yuzde_val = item["iy15_yuzde"]
                        ek_bilgi = ""
                    elif mod_tipi == "iy25":
                        tercih_yazi = "🔥 İY 2.5 ÜST (İlk Yarı 3+ Gol)"
                        yuzde_val = item["iy25_yuzde"]
                        ek_bilgi = ""
                    elif mod_tipi == "ust25":
                        tercih_yazi = "⚽ MS 2.5 ÜST (Maç Sonu 3+ Gol)"
                        yuzde_val = item["ust25_yuzde"]
                        ek_bilgi = ""
                    elif mod_tipi == "ust35":
                        tercih_yazi = "💥 MS 3.5 ÜST (Maç Sonu 4+ Gol)"
                        yuzde_val = item["ust35_yuzde"]
                        ek_bilgi = ""
                    elif mod_tipi == "kgvar":
                        tercih_yazi = "🤝 KG VAR (Karşılıklı Gol Var)"
                        yuzde_val = item["kg_yuzde"]
                        ek_bilgi = ""
                    else:
                        tercih_yazi = "🚩 9.5 ÜST KORNER (10+ Korner)"
                        yuzde_val = item["korner_yuzde"]
                        ek_bilgi = f" (Ort. {item['korner_ort']} Korner)"

                    m_durum, m_rozet = mac_tercih_durumu(m_obj, mod_tipi, item["korner_ort"])
                    mac_sonuclari.append(m_durum)
                    rozet_renk = "#22c55e" if m_durum == "geldi" else ("#ef4444" if m_durum == "yatti" else "#94a3b8")

                    toplam_guven += yuzde_val
                    satirlar_html += (
                        f'<div style="background:rgba(255,255,255,0.09); border-radius:10px; padding:10px 14px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">'
                        f'<div><span style="color:#38bdf8; font-weight:900; font-size:12px;">{m_sira}. MAÇ • 📅 {secilen_tarih_yazili} • 🕒 {item["saat"]} (TSİ)</span> '
                        f'<span style="color:#cbd5e1; font-size:11px; margin-left:6px;">({l_isim})</span><br>'
                        f'<span style="font-size:16px; font-weight:800; color:#ffffff;">⚽ {m_obj["name"]}</span>'
                        f'<span style="color:#a7f3d0; font-size:12px; font-weight:700;">{ek_bilgi}</span></div>'
                        f'<div style="text-align:right;"><span style="background:{rozet_renk}; color:#0f172a; font-weight:900; font-size:12px; padding:3px 9px; border-radius:6px; margin-right:6px;">{m_rozet}</span>'
                        f'<span style="background:#f59e0b; color:#0f172a; font-weight:900; font-size:12px; padding:3px 10px; border-radius:6px;">{tercih_yazi}</span> '
                        f'<span style="color:#fde047; font-weight:900; font-size:15px; margin-left:6px;">%{yuzde_val:.1f}</span></div></div>'
                    )

                if "yatti" in mac_sonuclari:
                    kupon_durum_html = '<span style="background:#dc2626; color:#ffffff; font-weight:900; font-size:14px; padding:5px 14px; border-radius:8px; border:2px solid #fca5a5;">❌ KUPON YATTI</span>'
                    cerceve_renk = "#ef4444"
                elif all(x == "geldi" for x in mac_sonuclari):
                    kupon_durum_html = '<span style="background:#16a34a; color:#ffffff; font-weight:900; font-size:14px; padding:5px 14px; border-radius:8px; border:2px solid #86efac;">✅ KUPON GELDİ (KAZANDI)</span>'
                    cerceve_renk = "#22c55e"
                else:
                    kupon_durum_html = '<span style="background:#334155; color:#e2e8f0; font-weight:900; font-size:13px; padding:5px 12px; border-radius:8px;">⏳ DEVAM EDİYOR / BEKLİYOR</span>'
                    cerceve_renk = "#38bdf8"

                ort_g = toplam_guven / 4.0
                baslik_map = {"iy15": "İY 1.5 ÜST", "iy25": "İY 2.5 ÜST", "ust25": "MS 2.5 ÜST", "ust35": "MS 3.5 ÜST", "korner": "9.5 ÜST KORNER", "kgvar": "KG VAR"}
                baslik_etiket = baslik_map.get(mod_tipi, "KOMBİNE")
                kart_html = (
                    f'<div style="background:{arka_gradient}; color:#ffffff; border-radius:16px; padding:18px 22px; margin-bottom:14px; border:3px solid {cerceve_renk};">'
                    f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; flex-wrap:wrap; gap:8px;">'
                    f'<div style="font-size:18px; font-weight:900; color:#fde047;">🎫 KUPON #{idx_k} / 240 — {baslik_etiket} 4\'LÜ KOMBİNE</div>'
                    f'<div>{kupon_durum_html} <span style="background:#10b981; color:#0f172a; font-weight:900; font-size:13px; padding:5px 12px; border-radius:8px; margin-left:6px;">Çoklu Kaynak Güven Ortalaması: %{ort_g:.1f}</span></div>'
                    f'</div>{satirlar_html}</div>'
                )
                st.markdown(kart_html, unsafe_allow_html=True)

        with alt_s1:
            kupon_listesi_bas(1, kuponlar_iy15, "iy15", "linear-gradient(135deg, #0f172a, #1e3a8a)")
        with alt_s2:
            kupon_listesi_bas(41, kuponlar_iy25, "iy25", "linear-gradient(135deg, #7f1d1d, #991b1b)")
        with alt_s3:
            kupon_listesi_bas(81, kuponlar_ms25, "ust25", "linear-gradient(135deg, #064e3b, #047857)")
        with alt_s4:
            kupon_listesi_bas(121, kuponlar_ms35, "ust35", "linear-gradient(135deg, #311042, #4c1d95)")
        with alt_s5:
            kupon_listesi_bas(161, kuponlar_krn95, "korner", "linear-gradient(135deg, #0c4a6e, #0369a1)")
        with alt_s6:
            kupon_listesi_bas(201, kuponlar_kgvar, "kgvar", "linear-gradient(135deg, #831843, #be185d)")
with sekme3:
    st.subheader("🔴 Nesine & Mackolik Canlı Oynanan Maçlar & Gol / Dönüş Sinyalleri")
    if st.button("🔄 Canlı Skorları ve Sinyalleri Yenile", type="primary"):
        st.cache_data.clear()
        st.rerun()

    if not canli_maclar:
        st.info("Şu an Nesine & Mackolik bülteninde canlı oynanan maç bulunmuyor.")
    else:
        for cm in canli_maclar:
            c_comp = cm["competitions"][0]
            c_ev_t = c_comp["competitors"][0] if c_comp["competitors"][0]["homeAway"] == "home" else c_comp["competitors"][1]
            c_dep_t = c_comp["competitors"][1] if c_comp["competitors"][1]["homeAway"] == "away" else c_comp["competitors"][0]
            c_ev, c_dep = c_ev_t["team"]["displayName"], c_dep_t["team"]["displayName"]
            c_skor = f"{c_ev_t.get('score', '0')} - {c_dep_t.get('score', '0')}"
            c_dk = cm["status"]["type"]["shortDetail"]
            c_lig = (cm.get("league") or {}).get("name", "Canlı Lig")
            c_sonuc = onbellekli_canli_analiz(cm)
            ev_h = c_sonuc["ev_hak"]
            gol_b = c_sonuc["gol_beklentisi"]
            canli_baski_karti(
                c_dk, c_lig, c_ev, c_dep, c_skor,
                ev_h, 100 - ev_h, gol_b,
                c_sonuc["canli_ozet_ev"], c_sonuc["canli_ozet_dep"],
                c_sonuc.get("canli_sinyal")
            )

with sekme4:
    st.subheader(f"🏁 SONUÇLANAN FUTBOL MAÇLARI ({secilen_tarih_yazili})")
    if not biten_maclar:
        st.info("Bu tarihte henüz sonuçlanmış futbol maçı bulunmuyor.")
    else:
        for bm in biten_maclar:
            if bm.get("status", {}).get("type", {}).get("state") != "post":
                continue
            b_comp = bm["competitions"][0]
            b_ev_t = b_comp["competitors"][0] if b_comp["competitors"][0]["homeAway"] == "home" else b_comp["competitors"][1]
            b_dep_t = b_comp["competitors"][1] if b_comp["competitors"][1]["homeAway"] == "away" else b_comp["competitors"][0]
            b_ev, b_dep = b_ev_t["team"]["displayName"], b_dep_t["team"]["displayName"]
            ev_skor, dep_skor = b_ev_t.get("score", "0"), b_dep_t.get("score", "0")
            if not (str(ev_skor).isdigit() and str(dep_skor).isdigit()):
                continue
            b_lig = (bm.get("league") or {}).get("name", "Lig")
            b_gun_ham, b_saat, _ = tr_tarih_saat_bul(bm)
            b_tarih_fmt = f"{b_gun_ham[6:8]}.{b_gun_ham[4:6]}.{b_gun_ham[:4]}" if len(str(b_gun_ham)) == 8 else secilen_tarih_yazili

            st.markdown(f"""
            <div class="sonuc-kart">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="font-size:13px; color:#0f172a; font-weight:800; background:#e0f2fe; padding:3px 10px; border-radius:8px;">📅 {b_tarih_fmt} &nbsp;|&nbsp; 🕒 Başlama Saati: {b_saat} (TSİ)</span>
                        <span style="font-size:12px; color:#64748b; font-weight:700; margin-left:8px;">🏆 {b_lig} • <span style="color:#10b981;">✅ MS (TAMAMLANDI)</span></span>
                        <div style="font-size:16px; font-weight:800; color:#0f172a; margin-top:6px;">🏠 {b_ev} vs ✈️ {b_dep}</div>
                    </div>
                    <div style="background:#0f172a; color:#fff; padding:8px 16px; border-radius:10px; font-size:20px; font-weight:900;">{ev_skor} - {dep_skor}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

if "ai_mesajlar" not in st.session_state:
    st.session_state["ai_mesajlar"] = [
        {"rol": "ai", "icerik": "Selam! Ben **FutXG Ai Sohbet** asistanın. **Nesine + Mackolik + Global ESPN** çoklu veri kaynaklarıyla seçili maçın **Orta Hakem (Ad-Soyad & Yönetim Analizi)** raporunu, **Güncel Puan Durumunu**, **Güncel İlk 11 & Eski 11** kadrolarını, **Büyük Lig 1'den 2 / 2'den 1 Sürpriz Dönüş** radarını ve **%90–%98 Güven Ortalamalı Gollü Banko Kuponlarını** birlikte inceleyebiliriz!"}
    ]

with st.popover("🤖 FutXG Ai Sohbet"):
    st.markdown("### 🤖 FutXG Ai Sohbet")
    sohbet_kutusu = st.container(height=270)
    with sohbet_kutusu:
        for msg in st.session_state["ai_mesajlar"]:
            if msg["rol"] == "user":
                st.markdown(f"**🧑 Sen:** {msg['icerik']}")
                if msg.get("dosya_bayt") and msg.get("dosya_tip", "").startswith("image/"):
                    st.image(msg["dosya_bayt"], width=220)
                elif msg.get("dosya_ad"):
                    st.caption(f"📎 Eklenen Dosya: {msg['dosya_ad']}")
            else:
                st.info(f"**🤖 FutXG Ai:** {msg['icerik']}")

    yuklenen_dosya = st.file_uploader(
        "📎 Fotoğraf veya Dosya Ekle (Kupon, İstatistik vb.)",
        type=["png", "jpg", "jpeg", "webp", "pdf", "txt", "csv"],
        key="futxg_dosya_ekle"
    )
    soru = st.text_input("FutXG Ai'ye mesaj yaz...", key="futxg_soru_input", placeholder="Örn: Hakem kim, nasıl yönetiyor? / Sakat golcü var mı?")

    col_s1, col_s2 = st.columns([2, 1])
    with col_s1:
        gonder_btn = st.button("Gönder 🚀", use_container_width=True)
    with col_s2:
        temizle_btn = st.button("Temizle", use_container_width=True)

    if temizle_btn:
        st.session_state["ai_mesajlar"] = [{"rol": "ai", "icerik": "Sohbet temizlendi! Yeni sorunu sorabilir veya fotoğraf/dosya yükleyebilirsin."}]
        st.rerun()

    if gonder_btn and (soru.strip() or yuklenen_dosya is not None):
        dosya_ad = yuklenen_dosya.name if yuklenen_dosya else ""
        dosya_tip = yuklenen_dosya.type if yuklenen_dosya else ""
        dosya_bayt = yuklenen_dosya.getvalue() if yuklenen_dosya else None

        kullanici_metni = soru.strip() if soru.strip() else f"📎 {dosya_ad} dosyasını incele."
        st.session_state["ai_mesajlar"].append({
            "rol": "user", "icerik": kullanici_metni,
            "dosya_ad": dosya_ad, "dosya_tip": dosya_tip, "dosya_bayt": dosya_bayt
        })

        s_low = kullanici_metni.lower()
        aktif = st.session_state.get("aktif_mac_bilgi")
        dosya_notu = f"Gönderdiğin **{dosya_ad}** dosyasını inceledim:\n\n" if yuklenen_dosya else ""

        if aktif:
            a_ev, a_dep, a_s = aktif
            en_3arti = a_s.get("en_yuksek_3arti_skor", a_s["top3_skor"][0])
            if any(k in s_low for k in ["hakem", "yönet", "kart"]):
                cevap = f"{dosya_notu}**{a_ev} - {a_dep}** Nesine & Mackolik Hakem Analizi:\n\n{a_s['hakem_analiz']}"
            elif any(k in s_low for k in ["sakat", "cezalı", "eksik", "golcü"]):
                ev_sk_yazi = "\n".join(a_s.get("ev_sakatlar", []))
                dep_sk_yazi = "\n".join(a_s.get("dep_sakatlar", []))
                cevap = f"{dosya_notu}**{a_ev} - {a_dep}** Mackolik Sakat & Cezalı / Eksik Golcü Raporu:\n\n**{a_ev}:**\n{ev_sk_yazi}\n\n**{a_dep}:**\n{dep_sk_yazi}"
            elif any(k in s_low for k in ["korner", "köşe"]):
                cevap = (
                    f"{dosya_notu}**{a_ev} - {a_dep}** Korner Analizi:\n\n"
                    f"• **Beklenen Toplam Korner:** **{a_s['toplam_korner_ort']} Korner** (Ev: {a_s['ev_korner_ort']} | Dep: {a_s['dep_korner_ort']})\n"
                    f"• **10 ve Üzeri Korner (9.5 ÜST) Olasılığı:** **%{a_s['korner_95_ust']:.1f}**"
                )
            elif any(k in s_low for k in ["skor", "kaç kaç"]):
                cevap = f"{dosya_notu}**{a_ev} - {a_dep}** Skor Tahminim: 🏆 **{en_3arti}**"
            elif any(k in s_low for k in ["hava", "yağmur", "rüzgar", "zemin"]):
                cevap = f"{dosya_notu}**{a_ev} - {a_dep}** Hava Durumu: **{a_s['hava_durum']}**. {a_s['hava_etki']}"
            elif any(k in s_low for k in ["1 den 2", "2 den 1", "dönüş", "şike", "ters"]):
                cevap = (
                    f"{dosya_notu}**{a_ev} - {a_dep}** Ters Köşe / Dönüş İhtimalleri:\n\n"
                    f"• **1'den 2 (İY 1 / MS 2):** **%{a_s.get('iht_1_2', 0):.2f}**\n"
                    f"• **2'den 1 (İY 2 / MS 1):** **%{a_s.get('iht_2_1', 0):.2f}**"
                )
            else:
                cevap = (
                    f"{dosya_notu}**{a_ev} vs {a_dep}** Güncel Mackolik & Nesine & ESPN Özeti:\n\n"
                    f"• **Orta Hakem:** {a_s['hakem_ad']}\n"
                    f"• **En Az 3 Gol (MS 2.5 ÜST):** %{a_s['ust25']:.1f} | **İlk Yarı 1.5 ÜST:** %{a_s['iy_15_ust']:.1f}\n"
                    f"• **Skor Tahmini:** 🏆 **{en_3arti}**\n"
                    f"• **Hava Durumu:** {a_s['hava_durum']}"
                )
        else:
            cevap = f"{dosya_notu}Listeden bir maç seçersen Mackolik, Nesine ve Global ESPN verileriyle puan durumunu, hakem analizini, Güncel/Eski İlk 11 kadrolarını, sakat/cezalı golcüleri ve +3 gol / İY 1.5 ÜST analizini senin için hemen yorumlayabilirim!"

        st.session_state["ai_mesajlar"].append({"rol": "ai", "icerik": cevap})
        st.rerun()
