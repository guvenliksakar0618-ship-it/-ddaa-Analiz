import requests
import numpy as np
import pandas as pd
from scipy.stats import poisson
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

ESPN_ANA = "https://" + "site.api." + "espn.com"
ESPN_BASE = ESPN_ANA + "/apis/site/v2/sports/soccer/"

EKSTRA_LIGLER = [
    "all", "tur.1", "eng.1", "eng.2", "eng.3", "eng.4", "eng.5",
    "por.1", "por.2", "esp.1", "ita.1", "ger.1", "fra.1",
    "ned.1", "bel.1", "sco.1", "nir.1", "wal.1", "ksa.1",
    "egy.1", "uae.1", "alg.1", "mar.1", "aus.1", "aus.w.1",
    "tha.1", "jam.1", "bra.1", "arg.1", "usa.1", "fifa.friendly.u20",
    "uefa.champions", "uefa.europa", "uefa.europa.conf"
]

def tr_tarih_saat_bul(mac_obj):
    try:
        ham = mac_obj.get("date", "")[:16]
        utc_dt = datetime.strptime(ham, "%Y-%m-%dT%H:%M")
        tr_dt = utc_dt + timedelta(hours=3)
        return tr_dt.strftime("%Y%m%d"), tr_dt.strftime("%H:%M"), tr_dt
    except Exception:
        return "", "--:--", datetime.max

def tek_url_cek(url):
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            return res.json().get("events", [])
    except Exception:
        pass
    return []

def gunun_tum_maclarini_cek(tarih_str):
    secilen_dt = datetime.strptime(tarih_str, "%Y%m%d")
    gunler = [
        (secilen_dt - timedelta(days=1)).strftime("%Y%m%d"),
        tarih_str,
        (secilen_dt + timedelta(days=1)).strftime("%Y%m%d")
    ]

    urller = []
    for g in gunler:
        for lig in EKSTRA_LIGLER:
            limit_ek = "&limit=300" if lig == "all" else ""
            urller.append(f"{ESPN_BASE}{lig}/scoreboard?dates={g}{limit_ek}")

    bulunan_maclar = []
    eklenen_idler = set()

    with ThreadPoolExecutor(max_workers=15) as havuz:
        sonuclar = havuz.map(tek_url_cek, urller)
        for liste in sonuclar:
            for m in liste:
                mid = m.get("id")
                if mid and mid not in eklenen_idler:
                    tr_gun, _, _ = tr_tarih_saat_bul(m)
                    if tr_gun == tarih_str:
                        bulunan_maclar.append(m)
                        eklenen_idler.add(mid)

    bulunan_maclar.sort(key=lambda x: tr_tarih_saat_bul(x)[2])
    return bulunan_maclar
def takim_son_maclar_cek(lig_kodu, takim_id):
    if not lig_kodu or lig_kodu == "all":
        return None
    url = f"{ESPN_BASE}{lig_kodu}/teams/{takim_id}/schedule"
    res = requests.get(url, timeout=8)
    if res.status_code == 200:
        events = res.json().get("events", [])
        atilan, yenilen, form = [], [], []
        for e in events:
            comp = e.get("competitions", [{}])[0]
            if comp.get("status", {}).get("type", {}).get("state") == "post":
                comps = comp.get("competitors", [])
                if len(comps) == 2:
                    t1 = comps[0] if comps[0]["team"]["id"] == takim_id else comps[1]
                    t2 = comps[1] if comps[0]["team"]["id"] == takim_id else comps[0]
                    s1 = float(t1.get("score", {}).get("value", 0))
                    s2 = float(t2.get("score", {}).get("value", 0))
                    atilan.append(s1)
                    yenilen.append(s2)
                    form.append("G" if s1 > s2 else ("B" if s1 == s2 else "M"))
        if atilan:
            return {"at_ort": np.mean(atilan[-6:]), "ye_ort": np.mean(yenilen[-6:]), "form": "".join(form[-5:])}
    return None

def puan_tablosu_cek(lig_kodu):
    if not lig_kodu or lig_kodu == "all":
        return {}
    standings_yol = ESPN_ANA + "/apis/v2/sports/soccer/"
    url = f"{standings_yol}{lig_kodu}/standings"
    res = requests.get(url, timeout=8)
    tablo = {}
    if res.status_code == 200:
        children = res.json().get("children", [])
        if children:
            entries = children[0].get("standings", {}).get("entries", [])
            for idx, e in enumerate(entries, 1):
                tid = e["team"]["id"]
                stats = {s.get("name"): s.get("value", 0) for s in e.get("stats", [])}
                oynanan = max(1, stats.get("gamesPlayed", 1))
                tablo[tid] = {
                    "sira": idx,
                    "puan": int(stats.get("points", 0)),
                    "at_ort": stats.get("pointsFor", 0) / oynanan,
                    "ye_ort": stats.get("pointsAgainst", 0) / oynanan
                }
    return tablo
def gercek_veri_ve_analiz(mac):
    comp = mac["competitions"][0]
    ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
    dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

    gercek_lig = mac.get("league", {}).get("slug") or "all"
    ev_id, dep_id = ev_t["team"]["id"], dep_t["team"]["id"]
    ev_ad = ev_t["team"]["displayName"]
    dep_ad = dep_t["team"]["displayName"]
    ev_logo = ev_t["team"].get("logo") or "https://espncdn.com"
    dep_logo = dep_t["team"].get("logo") or "https://espncdn.com"

    tablo = puan_tablosu_cek(gercek_lig)
    ev_son = takim_son_maclar_cek(gercek_lig, ev_id)
    dep_son = takim_son_maclar_cek(gercek_lig, dep_id)

    if ev_id in tablo and dep_id in tablo:
        et, dt = tablo[ev_id], tablo[dep_id]
        t_ev = (et["at_ort"] + dt["ye_ort"]) / 2
        t_dep = (dt["at_ort"] + et["ye_ort"]) / 2
        if ev_son and dep_son:
            ev_xg = max(0.3, ((t_ev + (ev_son["at_ort"] + dep_son["ye_ort"]) / 2) / 2) * 1.08)
            dep_xg = max(0.3, ((t_dep + (dep_son["at_ort"] + ev_son["ye_ort"]) / 2) / 2) * 0.95)
            ev_form = f"Sıra: {et['sira']}. ({et['puan']} P) | Form: {ev_son['form']}"
            dep_form = f"Sıra: {dt['sira']}. ({dt['puan']} P) | Form: {dep_son['form']}"
            kaynak = f"2026-2027 Puan Tablosu + Son 6 Maç ({gercek_lig.upper()})"
        else:
            ev_xg = max(0.3, t_ev * 1.08)
            dep_xg = max(0.3, t_dep * 0.95)
            ev_form = f"Sıra: {et['sira']}. ({et['puan']} P) | Ort: {et['at_ort']:.2f}"
            dep_form = f"Sıra: {dt['sira']}. ({dt['puan']} P) | Ort: {dt['at_ort']:.2f}"
            kaynak = f"2026-2027 Gerçek Puan Tablosu ({gercek_lig.upper()})"
    elif ev_son and dep_son:
        ev_xg = max(0.3, ((ev_son["at_ort"] + dep_son["ye_ort"]) / 2) * 1.08)
        dep_xg = max(0.3, ((dep_son["at_ort"] + ev_son["ye_ort"]) / 2) * 0.95)
        ev_form = f"Son 5 Maç: {ev_son['form']} | Ort: {ev_son['at_ort']:.2f}"
        dep_form = f"Son 5 Maç: {dep_son['form']} | Ort: {dep_son['at_ort']:.2f}"
        kaynak = f"Son 6 Maç Gerçek Skor Geçmişi ({gercek_lig.upper()})"
    else:
        ev_xg, dep_xg = 1.45, 1.15
        ev_form, dep_form = "Bölgesel / Alt Lig", "Bölgesel / Alt Lig"
        kaynak = f"Bölgesel Lig Baz Analizi ({gercek_lig.upper()})"

    ev_g = [poisson.pmf(i, ev_xg) for i in range(6)]
    dep_g = [poisson.pmf(i, dep_xg) for i in range(6)]
    mat = np.outer(ev_g, dep_g)

    skorlar = []
    for e in range(6):
        for d in range(6):
            skorlar.append((mat[e][d], f"{e}:{d}"))
    skorlar.sort(reverse=True)
    top3_skor = [s[1] for s in skorlar[:3]]

    ms1 = np.sum(np.tril(mat, -1)) * 100
    ms0 = np.sum(np.diag(mat)) * 100
    ms2 = np.sum(np.triu(mat, 1)) * 100
    cs_1x = ms1 + ms0
    cs_x2 = ms2 + ms0

    ust15 = (1 - sum(mat[e][d] for e in range(6) for d in range(6) if e + d <= 1)) * 100
    alt25 = sum(mat[e][d] for e in range(6) for d in range(6) if e + d <= 2) * 100
    ust25 = 100 - alt25
    alt35 = sum(mat[e][d] for e in range(6) for d in range(6) if e + d <= 3) * 100
    kg = sum(mat[e][d] for e in range(1, 6) for d in range(1, 6)) * 100

    iy_m = np.outer([poisson.pmf(i, ev_xg * 0.45) for i in range(5)], [poisson.pmf(i, dep_xg * 0.45) for i in range(5)])
    y2_m = np.outer([poisson.pmf(i, ev_xg * 0.55) for i in range(5)], [poisson.pmf(i, dep_xg * 0.55) for i in range(5)])

    iy_05_ust = 100 - (iy_m[0][0] * 100)
    iy_15_ust = (1 - sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d <= 1)) * 100
    iy_25_ust = sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d >= 3) * 100
    iy_kg_var = sum(iy_m[e][d] for e in range(1, 5) for d in range(1, 5)) * 100
    iy_diger = sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d >= 4) * 100
    y2_05_ust = 100 - (y2_m[0][0] * 100)

    iht_1_2 = (np.sum(np.tril(iy_m, -1)) * np.sum(np.triu(y2_m, 2))) * 100
    iht_2_1 = (np.sum(np.triu(iy_m, 1)) * np.sum(np.tril(y2_m, -2))) * 100

    banko_havuzu = [
        ("MS 1 (Ev Sahibi Kazanır)", ms1, f"{ev_ad} hücum ve saha avantajıyla öne çıkıyor."),
        ("MS 2 (Deplasman Kazanır)", ms2, f"{dep_ad} form ve gol beklentisiyle üstün."),
        ("1X Çifte Şans", cs_1x, f"{ev_ad} kendi sahasında yenilgiye çok uzak."),
        ("X2 Çifte Şans", cs_x2, f"{dep_ad} deplasmanda puan çıkarmaya çok yakın."),
        ("MS 1.5 ÜST", ust15, f"Toplam {ev_xg + dep_xg:.2f} xG beklentisiyle en az 2 gol çok yüksek olasılık."),
        ("MS 2.5 ÜST", ust25, f"İki takımın açık futbolu ve yüksek gol ortalaması 3+ gole işaret ediyor."),
        ("MS 3.5 ALT", alt35, f"Maçın kontrollü temposu nedeniyle 4 gol barajının aşılması zor."),
        ("İY 0.5 ÜST", iy_05_ust, f"İlk yarıda erken baskı ile en az 1 gol çıkma ihtimali çok güçlü."),
        ("KG VAR (Karşılıklı Gol)", kg, f"Her iki takımın da gol bulma potansiyeli dengeli ve yüksek.")
    ]
    en_iyi_banko = max(banko_havuzu, key=lambda x: x[1])
    banko_ad, banko_oran, banko_neden = en_iyi_banko

    dakika_araliklari = ["0-15'", "16-30'", "31-45'", "46-60'", "61-75'", "76-90'"]
    agirliklar = [0.12, 0.15, 0.18, 0.16, 0.18, 0.21]
    ev_dk_yogunluk = [round(ev_xg * w * 100, 1) for w in agirliklar]
    dep_dk_yogunluk = [round(dep_xg * w * 100, 1) for w in agirliklar]

    def stat_bul(t_obj, ad):
        for s in t_obj.get("statistics", []):
            if s.get("name") == ad:
                return float(s.get("displayValue", 0))
        return 0.0

    ev_sut, ev_isb, ev_kor = stat_bul(ev_t, "totalShots"), stat_bul(ev_t, "shotsOnTarget"), stat_bul(ev_t, "wonCorners")
    dep_sut, dep_isb, dep_kor = stat_bul(dep_t, "totalShots"), stat_bul(dep_t, "shotsOnTarget"), stat_bul(dep_t, "wonCorners")

    durum_tip = mac["status"]["type"]["state"]
    dk = 90 if durum_tip == "post" else max(1, mac["status"].get("clock", 45) / 60)

    ev_baski = ((ev_isb * 3.5) + ((ev_sut - ev_isb) * 1.5) + (ev_kor * 1.2)) / dk
    dep_baski = ((dep_isb * 3.5) + ((dep_sut - dep_isb) * 1.5) + (dep_kor * 1.2)) / dk
    toplam_b = ev_baski + dep_baski
    ev_hak = (ev_baski / toplam_b * 100) if toplam_b > 0 else 50.0

    return {
        "kaynak": kaynak, "ev_xg": ev_xg, "dep_xg": dep_xg,
        "ev_logo": ev_logo, "dep_logo": dep_logo, "top3_skor": top3_skor,
        "ev_form": ev_form, "dep_form": dep_form,
        "banko_ad": banko_ad, "banko_oran": banko_oran, "banko_neden": banko_neden,
        "ms1": ms1, "ms0": ms0, "ms2": ms2,
        "ust15": ust15, "alt25": alt25, "ust25": ust25, "alt35": alt35, "kg": kg,
        "iy_05_ust": iy_05_ust, "iy_15_ust": iy_15_ust,
        "iy_25_ust": iy_25_ust, "iy_kg_var": iy_kg_var, "iy_diger": iy_diger,
        "y2_05_ust": y2_05_ust, "iht_1_2": iht_1_2, "iht_2_1": iht_2_1,
        "dakika_araliklari": dakika_araliklari,
        "ev_dk_yogunluk": ev_dk_yogunluk, "dep_dk_yogunluk": dep_dk_yogunluk,
        "ev_baski": ev_baski, "dep_baski": dep_baski, "ev_hak": ev_hak,
        "canli_ozet_ev": f"{int(ev_isb)} İsabetli Şut | {int(ev_sut)} Toplam Şut | {int(ev_kor)} Korner",
        "canli_ozet_dep": f"{int(dep_isb)} İsabetli Şut | {int(dep_sut)} Toplam Şut | {int(dep_kor)} Korner"
    }
