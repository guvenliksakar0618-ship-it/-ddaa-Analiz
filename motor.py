import requests
import numpy as np
from scipy.stats import poisson
from datetime import datetime, timedelta

ESPN_ANA = "https://" + "site.api." + "espn.com"
ESPN_BASE = ESPN_ANA + "/apis/site/v2/sports/soccer/"

LIGLER = {
    "🇹🇷 Türkiye Süper Lig": ("tur.1", ["super lig", "turkish"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Premier Lig": ("eng.1", ["english premier league"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Championship": ("eng.2", ["english league championship", "championship"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere 1. Lig (League One)": ("eng.3", ["league one"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere 2. Lig (League Two)": ("eng.4", ["league two"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Ulusal Lig": ("eng.5", ["national league"]),
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 İngiltere Ulusal Lig Kuzey": ("all", ["national league north"]),
    "🇵🇹 Portekiz Premier Lig": ("por.1", ["primeira liga", "portuguese"]),
    "🇵🇹 Portekiz 2. Lig": ("por.2", ["liga portugal 2", "segunda liga"]),
    "🇪🇸 İspanya La Liga": ("esp.1", ["laliga", "spanish"]),
    "🇪🇸 İspanya 3. Federasyon": ("all", ["tercera"]),
    "🇮🇹 İtalya Serie A": ("ita.1", ["serie a"]),
    "🇩🇪 Almanya Bundesliga": ("ger.1", ["bundesliga"]),
    "🇫🇷 Fransa Ligue 1": ("fra.1", ["ligue 1"]),
    "🇳🇱 Hollanda Eredivisie": ("ned.1", ["eredivisie"]),
    "🇧🇪 Belçika Pro League": ("bel.1", ["belgian"]),
    "🏴󠁧󠁢󠁳󠁣󠁴󠁿 İskoçya Premiership": ("sco.1", ["scottish premiership"]),
    "🇬🇧 Kuzey İrlanda Premiership": ("nir.1", ["northern ireland", "premiership"]),
    "🇬🇧 Kuzey İrlanda Championship": ("all", ["northern ireland championship"]),
    "🏴󠁧󠁢󠁷󠁬󠁳󠁿 Galler Premier Lig": ("wal.1", ["welsh", "cymru"]),
    "🇮🇷 İran Pro Ligi": ("all", ["iran"]),
    "🇸🇦 Suudi Arabistan Pro Lig": ("ksa.1", ["saudi pro", "saudi arabia"]),
    "🇸🇦 Suudi Arabistan 1. & 2. Lig": ("all", ["saudi"]),
    "🇪🇬 Mısır Premier Lig": ("egy.1", ["egyptian premier"]),
    "🇪🇬 Mısır 2. Lig": ("all", ["egypt"]),
    "🇦🇪 BAE - Arap Körfez Ligi": ("uae.1", ["uae", "arabian gulf"]),
    "🇯🇴 Ürdün Pro Ligi": ("all", ["jordan"]),
    "🇺🇬 Uganda Premier Ligi": ("all", ["uganda"]),
    "🇩🇿 Cezayir 1. Lig": ("alg.1", ["algerian ligue 1"]),
    "🇩🇿 Cezayir 2. Lig": ("all", ["algeria"]),
    "🇴🇲 Umman Ligi": ("all", ["oman"]),
    "🇮🇶 Irak Ligi": ("all", ["iraq"]),
    "🇲🇦 Fas Premier Ligi": ("mar.1", ["botola", "morocco"]),
    "🇦🇺 Avustralya A-Ligi": ("aus.1", ["a-league men", "australian a-league"]),
    "🇦🇺 Avustralya A-Ligi Kadınlar": ("aus.w.1", ["a-league women"]),
    "🇦🇺 Tazmanya Premier Lig": ("all", ["tasmania"]),
    "🇹🇭 Tayland 1. Lig": ("tha.1", ["thai league"]),
    "🇯🇲 Jamaika Premier Lig": ("jam.1", ["jamaica"]),
    "🇧🇷 Brezilya Serie A": ("bra.1", ["brasileiro"]),
    "🇦🇷 Arjantin Liga Profesional": ("arg.1", ["liga profesional"]),
    "🇺🇸 ABD MLS": ("usa.1", ["mls"]),
    "🌐 U20 Hazırlık Maçları": ("fifa.friendly.u20", ["u20"]),
    "🏆 UEFA Şampiyonlar Ligi": ("uefa.champions", ["champions league"]),
    "🏆 UEFA Avrupa Ligi": ("uefa.europa", ["europa league"]),
    "🏆 UEFA Konferans Ligi": ("uefa.europa.conf", ["conference league"])
}

def maclari_cek(lig_bilgi, tarih_str):
    lig_kodu, anahtar_kelimeler = lig_bilgi if isinstance(lig_bilgi, tuple) else (lig_bilgi, [])
    
    # Saat farkı kaymasını önlemek için seçilen gün ve ertesi günü birlikte sorgula
    secilen_dt = datetime.strptime(tarih_str, "%Y%m%d")
    ertesi_str = (secilen_dt + timedelta(days=1)).strftime("%Y%m%d")
    tarih_araligi = f"{tarih_str}-{ertesi_str}"

    bulunan_maclar = []
    eklenen_idler = set()

    # 1. Doğrudan lig kodu varsa oradan çek
    if lig_kodu and lig_kodu != "all":
        url = f"{ESPN_BASE}{lig_kodu}/scoreboard?dates={tarih_araligi}"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            for m in res.json().get("events", []):
                # Türkiye saatine (UTC+3) göre tarihi kontrol et
                mac_utc = datetime.strptime(m["date"][:16], "%Y-%m-%dT%H:%M")
                mac_tr = mac_utc + timedelta(hours=3)
                if mac_tr.strftime("%Y%m%d") == tarih_str and m["id"] not in eklenen_idler:
                    bulunan_maclar.append(m)
                    eklenen_idler.add(m["id"])

    # 2. Eğer lig kodu boş döndüyse veya 'all' ise genel bültenden akıllı ara
    if not bulunan_maclar:
        url_all = f"{ESPN_BASE}all/scoreboard?dates={tarih_araligi}"
        res_all = requests.get(url_all, timeout=12)
        if res_all.status_code == 200:
            for m in res_all.json().get("events", []):
                mac_utc = datetime.strptime(m["date"][:16], "%Y-%m-%dT%H:%M")
                mac_tr = mac_utc + timedelta(hours=3)
                if mac_tr.strftime("%Y%m%d") == tarih_str and m["id"] not in eklenen_idler:
                    metin = (m.get("league", {}).get("name", "") + " " + m.get("league", {}).get("slug", "") + " " + m.get("name", "")).lower()
                    if any(k in metin for k in anahtar_kelimeler):
                        bulunan_maclar.append(m)
                        eklenen_idler.add(m["id"])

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

def gercek_veri_ve_analiz(mac, secilen_lig_bilgi):
    comp = mac["competitions"][0]
    ev_t = comp["competitors"][0] if comp["competitors"][0]["homeAway"] == "home" else comp["competitors"][1]
    dep_t = comp["competitors"][1] if comp["competitors"][1]["homeAway"] == "away" else comp["competitors"][0]

    varsayilan_kod = secilen_lig_bilgi[0] if isinstance(secilen_lig_bilgi, tuple) else secilen_lig_bilgi
    gercek_lig = mac.get("league", {}).get("slug") or varsayilan_kod
    ev_id, dep_id = ev_t["team"]["id"], dep_t["team"]["id"]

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
            ev_form = f"Sıra: {et['sira']}. ({et['puan']} P) | Son 5: {ev_son['form']}"
            dep_form = f"Sıra: {dt['sira']}. ({dt['puan']} P) | Son 5: {dep_son['form']}"
            kaynak = f"✅ ESPN 2026-2027 Puan Tablosu + Son 6 Maç ({gercek_lig.upper()})"
        else:
            ev_xg = max(0.3, t_ev * 1.08)
            dep_xg = max(0.3, t_dep * 0.95)
            ev_form = f"Sıra: {et['sira']}. ({et['puan']} P) | Gol Ort: {et['at_ort']:.2f}"
            dep_form = f"Sıra: {dt['sira']}. ({dt['puan']} P) | Gol Ort: {dt['at_ort']:.2f}"
            kaynak = f"✅ ESPN 2026-2027 Gerçek Puan Tablosu ({gercek_lig.upper()})"
    elif ev_son and dep_son:
        ev_xg = max(0.3, ((ev_son["at_ort"] + dep_son["ye_ort"]) / 2) * 1.08)
        dep_xg = max(0.3, ((dep_son["at_ort"] + ev_son["ye_ort"]) / 2) * 0.95)
        ev_form = f"Son 5 Maç: {ev_son['form']} | Ort: {ev_son['at_ort']:.2f}"
        dep_form = f"Son 5 Maç: {dep_son['form']} | Ort: {dep_son['at_ort']:.2f}"
        kaynak = f"✅ ESPN Son 6 Maç Gerçek Skor Geçmişi ({gercek_lig.upper()})"
    else:
        ev_xg, dep_xg = 1.45, 1.15
        ev_form, dep_form = "Bölgesel / Alt Lig", "Bölgesel / Alt Lig"
        kaynak = f"ℹ️ Bölgesel lig baz istatistiği ({gercek_lig.upper()})"

    ev_g = [poisson.pmf(i, ev_xg) for i in range(6)]
    dep_g = [poisson.pmf(i, dep_xg) for i in range(6)]
    mat = np.outer(ev_g, dep_g)

    ms1 = np.sum(np.tril(mat, -1)) * 100
    ms0 = np.sum(np.diag(mat)) * 100
    ms2 = np.sum(np.triu(mat, 1)) * 100
    alt25 = sum(mat[e][d] for e in range(6) for d in range(6) if e + d <= 2) * 100
    ust25 = 100 - alt25
    kg = sum(mat[e][d] for e in range(1, 6) for d in range(1, 6)) * 100

    iy_m = np.outer([poisson.pmf(i, ev_xg * 0.45) for i in range(5)], [poisson.pmf(i, dep_xg * 0.45) for i in range(5)])
    y2_m = np.outer([poisson.pmf(i, ev_xg * 0.55) for i in range(5)], [poisson.pmf(i, dep_xg * 0.55) for i in range(5)])

    iy_05_ust = 100 - (iy_m[0][0] * 100)
    iy_15_alt = sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d <= 1) * 100
    iy_15_ust = 100 - iy_15_alt
    iy_25_ust = sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d >= 3) * 100
    iy_kg_var = sum(iy_m[e][d] for e in range(1, 5) for d in range(1, 5)) * 100
    iy_diger = sum(iy_m[e][d] for e in range(5) for d in range(5) if e + d >= 4) * 100

    iht_1_2 = (np.sum(np.tril(iy_m, -1)) * np.sum(np.triu(y2_m, 2))) * 100
    iht_2_1 = (np.sum(np.triu(iy_m, 1)) * np.sum(np.tril(y2_m, -2))) * 100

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
        "ev_form": ev_form, "dep_form": dep_form,
        "ms1": ms1, "ms0": ms0, "ms2": ms2,
        "alt25": alt25, "ust25": ust25, "kg": kg,
        "iy_05_ust": iy_05_ust, "iy_15_ust": iy_15_ust, "iy_15_alt": iy_15_alt,
        "iy_25_ust": iy_25_ust, "iy_kg_var": iy_kg_var, "iy_diger": iy_diger,
        "iht_1_2": iht_1_2, "iht_2_1": iht_2_1,
        "ev_baski": ev_baski, "dep_baski": dep_baski, "ev_hak": ev_hak,
        "canli_ozet_ev": f"{int(ev_isb)} İsabetli Şut | {int(ev_sut)} Toplam Şut | {int(ev_kor)} Korner",
        "canli_ozet_dep": f"{int(dep_isb)} İsabetli Şut | {int(dep_sut)} Toplam Şut | {int(dep_kor)} Korner"
    }
