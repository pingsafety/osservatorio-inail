#!/usr/bin/env python3
"""
Pipeline automatica di aggiornamento dati da INAIL Open API REST ufficiali.
Documentazione API: https://dati.inail.it/portale/it/dataset/open-api.html

Endpoint interrogati:
  1. https://dati.inail.it/api/OpenData/DatiConCadenzaSemestraleInfortuni
  2. https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni
  3. https://dati.inail.it/api/OpenData/DatiSemestraliMalattieProfessionaliDataProt
  4. https://dati.inail.it/api/OpenData/DatiMensiliMalattieProfessionaliDataProt

Zero dipendenze esterne (solo Python standard library).
Include:
  - Rilevamento automatico di nuovi rilasci (smart-skip in ~2s se invariati)
  - Retry con backoff esponenziale + compressione gzip
  - Protezione fail-safe (non sovrascrive index.html in caso di errori API)
  - Compilazione diretta di index.html da src/dashboard_template.html
"""

import argparse
import csv
import datetime
import gzip
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATH = os.path.join(REPO_ROOT, "src", "dashboard_template.html")
OUTPUT_HTML = os.path.join(REPO_ROOT, "index.html")
META_DIR = os.path.join(REPO_ROOT, "data")
META_PATH = os.path.join(META_DIR, "metadata.json")
ARCHIVE_PATH = os.path.join(META_DIR, "archive_2014_2020.json.gz")

API_BASE = "https://dati.inail.it/api/OpenData"
EP_SEM_INF = f"{API_BASE}/DatiConCadenzaSemestraleInfortuni"
EP_MEN_INF = f"{API_BASE}/DatiConCadenzaMensileInfortuni"
EP_SEM_MP  = f"{API_BASE}/DatiSemestraliMalattieProfessionaliDataProt"
EP_MEN_MP  = f"{API_BASE}/DatiMensiliMalattieProfessionaliDataProt"

TIP_SUBSETTORE_URL = "https://dati.inail.it/opendata/downloads/datisemestralimalattieprofessionali/csv/SubSettoreCorrelatoMalattia.csv"
TIP_PROVINCIA_URL  = "https://dati.inail.it/opendata/downloads/daticoncadenzasemestraleinfortuni/csv/Provincia.csv"

HEADERS = {
    "User-Agent": "OsservatorioINAIL-OpenAPI-Sync/1.0 (+https://github.com/pingsafety/osservatorio-inail)",
    "Accept": "application/json",
    "Accept-Encoding": "gzip",
}

MONTH_NAMES_IT = [
    "", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
    "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"
]

# 20 regioni ufficiali accettate dalle Open API REST INAIL + indice interno (0..19) + slot 20 ("Altro / Estero")
# Ordine allineato al frontend dashboard: (key, label, area_idx, api_param)
REGS = [
    ("lombardia",           "Lombardia",             0, "Lombardia"),
    ("piemonte",            "Piemonte",              0, "Piemonte"),
    ("liguria",             "Liguria",               0, "Liguria"),
    ("valledaosta",         "Valle d'Aosta",         0, "ValledAosta"),
    ("emiliaromagna",       "Emilia-Romagna",        1, "Emilia_Romagna"),
    ("veneto",              "Veneto",                1, "Veneto"),
    ("trentinoaltoadige",   "Trentino-Alto Adige",   1, "Trentino_Alto_Adige"),
    ("friuliveneziagiulia", "Friuli-Venezia Giulia", 1, "Friuli_Venezia_Giulia"),
    ("toscana",             "Toscana",               2, "Toscana"),
    ("lazio",               "Lazio",                 2, "Lazio"),
    ("marche",              "Marche",                2, "Marche"),
    ("umbria",              "Umbria",                2, "Umbria"),
    ("campania",            "Campania",              3, "Campania"),
    ("puglia",              "Puglia",                3, "Puglia"),
    ("abruzzo",             "Abruzzo",               3, "Abruzzo"),
    ("calabria",            "Calabria",              3, "Calabria"),
    ("basilicata",          "Basilicata",            3, "Basilicata"),
    ("molise",              "Molise",                3, "Molise"),
    ("sicilia",             "Sicilia",               4, "Sicilia"),
    ("sardegna",            "Sardegna",              4, "Sardegna"),
    ("altro",               "Altro / Estero",        4, None),
]

API_REGS = [(i, r[3]) for i, r in enumerate(REGS) if r[3] is not None]

KEY_ATECO = [
    ("F 43", "F 43 – Lavori di costruzione specializzati (impianti, coperture)", "F"),
    ("F 41", "F 41 – Costruzione di edifici", "F"),
    ("F 42", "F 42 – Ingegneria civile", "F"),
    ("C 25", "C 25 – Fabbricazione di prodotti in metallo", "C"),
    ("C 28", "C 28 – Fabbricazione di macchinari e apparecchiature", "C"),
    ("C 10", "C 10 – Industrie alimentari", "C"),
    ("C 11", "C 11 – Industria delle bevande", "C"),
    ("C 24", "C 24 – Metallurgia", "C"),
    ("C 33", "C 33 – Riparazione, manutenzione e installazione macchine", "C"),
    ("C 22", "C 22 – Articoli in gomma e materie plastiche", "C"),
    ("C 23", "C 23 – Lavorazione minerali non metalliferi", "C"),
    ("C 20", "C 20 – Fabbricazione di prodotti chimici", "C"),
    ("C 21", "C 21 – Prodotti farmaceutici", "C"),
    ("C 19", "C 19 – Raffinazione petrolio e coke (Oil & Gas)", "C"),
    ("C 27", "C 27 – Apparecchiature elettriche", "C"),
    ("C 29", "C 29 – Fabbricazione autoveicoli", "C"),
    ("C_ALT", "C (Altri) – Altre attività manifatturiere", "C"),
    ("D 35", "D 35 – Energia elettrica, gas, vapore e aria condizionata", "D"),
    ("E 38", "E 38 – Raccolta, trattamento e smaltimento rifiuti", "E"),
    ("E 36", "E 36 – Raccolta, trattamento e fornitura acqua", "E"),
    ("E 37", "E 37 – Gestione delle reti fognarie", "E"),
    ("E 39", "E 39 – Risanamento e gestione rifiuti speciali", "E"),
    ("B", "B – Estrazione minerali, petrolio e gas naturale", "B"),
    ("H 52", "H 52 – Magazzinaggio e supporto ai trasporti", "H"),
    ("ALT_I", "Altri Gest. I – Servizi, Commercio, Sanità, Trasporti, ecc.", "ALT"),
    ("AGR", "Agricoltura – Gestione Agricoltura (A)", "A"),
    ("STATO", "Conto Stato – Gestione Per conto dello Stato (S)", "S"),
]
A_MAP = {c: i for i, (c, _, _) in enumerate(KEY_ATECO)}

GG_CODES = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "ND"]
GG_MAP = {c: i for i, c in enumerate(GG_CODES)}

MP_SECTORS = [
    ("METAL",   "Metalmeccanica & Metallurgia"),
    ("COSTR",   "Costruzioni & Installazione Impianti"),
    ("ALIM",    "Industria Alimentare"),
    ("CHIM",    "Chimica & Petrolchimica (Oil & Gas)"),
    ("ENERG",   "Energia Elettrica, Gas e Acqua"),
    ("GOMMA",   "Gomma e Materie Plastiche"),
    ("MINER",   "Minerali non Metalliferi (Vetro, Cemento) & Mineraria"),
    ("LEGNO",   "Legno, Mobili e Carta"),
    ("TESS",    "Tessile, Abbigliamento e Conciaria"),
    ("ALT_MAN", "Altre Attività Manifatturiere"),
    ("SERV",    "Trasporti, Commercio e Servizi"),
    ("AGR",     "Agricoltura, Silvicoltura e Pesca"),
    ("PA",      "Pubblica Amministrazione"),
    ("ND",      "Settore non determinato / in istruttoria"),
]
S_MAP = {c: i for i, (c, _) in enumerate(MP_SECTORS)}

MP_GROUPS = [
    ("RUMORE",   "Ipoacusia / Trauma acustico da rumore (H83.3 / Ag. Rumore)"),
    ("OREC_ALT", "Altre sordità e patologie orecchio (H60–H95)"),
    ("OSTEO",    "Sistema osteomuscolare e tessuto connettivo (M00–M99)"),
    ("NERV",     "Sistema nervoso (G00–G99)"),
    ("RESP",     "Apparato respiratorio (J00–J99)"),
    ("TUM",      "Tumori professionali (C00–D48)"),
    ("ALT",      "Altre patologie / Non determinato"),
]
NOISE_AGENTS = {"20111001", "20111002", "20111099"}


def fetch_json_retry(url, retries=4, timeout=40, allow_500=False):
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as e:
            if allow_500 and e.code in (400, 404, 500) and attempt >= 1:
                return {"Errore": f"HTTP {e.code}"}
            last_err = e
        except Exception as e:
            last_err = e
        time.sleep(0.6 * (2 ** attempt))
    raise RuntimeError(f"Failed after {retries} retries: {url} -> {last_err}")


def fetch_text(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("latin-1", errors="replace")


def clean_str(v):
    if v is None:
        return ""
    return str(v).strip()


def map_ateco(code, gest):
    if gest == "A":
        return A_MAP["AGR"]
    if gest == "S":
        return A_MAP["STATO"]
    code2 = code[:4].strip()  # Open API returns 5-digit ATECO (e.g. 'F 43210') -> normalize to 2-digit ('F 43')
    if code2 in A_MAP:
        return A_MAP[code2]
    if code2.startswith("C "):
        return A_MAP["C_ALT"]
    if code2.startswith("B "):
        return A_MAP["B"]
    return A_MAP["ALT_I"]


def map_age(eta_val):
    try:
        e = int(str(eta_val).strip())
    except Exception:
        return 3
    if e < 25: return 0
    if e < 35: return 1
    if e < 45: return 2
    if e < 55: return 3
    if e < 65: return 4
    return 5


def map_subsector(sub_code, sett_code, gest, sub_desc):
    d = sub_desc.get(sub_code, "").upper()
    if "METALMECCAN" in d or "METALLURG" in d: return S_MAP["METAL"]
    if "COSTRUZION" in d or "EDILIZ" in d: return S_MAP["COSTR"]
    if "ALIMENTAR" in d: return S_MAP["ALIM"]
    if "CHIMIC" in d or "PETROLCHIM" in d: return S_MAP["CHIM"]
    if "ELETTRICIT" in d or "GAS" in d: return S_MAP["ENERG"]
    if "GOMMA" in d or "PLASTIC" in d: return S_MAP["GOMMA"]
    if "MINERARI" in d or "MINERALI NON METALLIF" in d: return S_MAP["MINER"]
    if "LEGNO" in d or "CARTA" in d: return S_MAP["LEGNO"]
    if "TESSIL" in d or "CONCIAR" in d: return S_MAP["TESS"]
    if "ALTRE MANIFATT" in d: return S_MAP["ALT_MAN"]
    if any(k in d for k in ["TRASPORT", "COMMERC", "ALBERG", "SERVIZ", "CREDITO", "COMUNICAZ", "SANITA", "ISTRUZ", "SPETTACOL", "PULIZ"]):
        return S_MAP["SERV"]
    if any(k in d for k in ["PESCA", "ALLEVAM", "COLTIV", "ORTICOL", "FRUTTIC", "SILVIC", "AGRICOL"]):
        return S_MAP["AGR"]
    if any(k in d for k in ["MINISTER", "UNIVERSIT", "PARASTAT", "REGION", "PROVIN", "COMUNAL"]):
        return S_MAP["PA"]
    if sett_code == "1" or gest == "A": return S_MAP["AGR"]
    if sett_code == "3": return S_MAP["SERV"]
    if sett_code == "5" or gest == "S": return S_MAP["PA"]
    return S_MAP["ND"]


def map_pathology(icd_acc, icd_den, ag):
    icd = (icd_acc if (icd_acc and icd_acc != "ND") else icd_den).upper()
    if icd == "H83.3" or ag in NOISE_AGENTS or icd == "T78":
        return 0
    if icd.startswith(("H6", "H7", "H8", "H9")):
        return 1
    if icd.startswith("M"):
        return 2
    if icd.startswith("G"):
        return 3
    if icd.startswith("J"):
        return 4
    if icd.startswith(("C", "D0", "D1", "D2", "D3", "D4")):
        return 5
    return 6


def discover_releases():
    """Probe Molise to discover latest available years/months and DataRilevazione across all 4 INAIL Open APIs."""
    now_year = datetime.datetime.now(datetime.timezone.utc).year
    candidate_years = list(range(now_year - 7, now_year + 2))

    # 1. Semestrale Infortuni years & DataRilevazione
    sem_inf_years = []
    ril_sem_inf = None
    for yr in candidate_years:
        d = fetch_json_retry(f"{EP_SEM_INF}?Regione=Molise&AnnoAccadimento={yr}&MeseAccadimento=01", retries=2, allow_500=True)
        rows = d.get("DatiConCadenzaSemestraleInfortuni")
        if rows:
            sem_inf_years.append(str(yr))
            ril_sem_inf = clean_str(rows[0].get("DataRilevazione")) or ril_sem_inf

    # 2. Semestrale MP years & DataRilevazione
    sem_mp_years = []
    ril_sem_mp = None
    for yr in candidate_years:
        d = fetch_json_retry(f"{EP_SEM_MP}?Regione=Molise&AnnoProtocollo={yr}&MeseProtocollo=01", retries=2, allow_500=True)
        rows = d.get("DatiSemestraliMalattieProfessionaliDataProt")
        if rows:
            sem_mp_years.append(str(yr))
            ril_sem_mp = clean_str(rows[0].get("DataRilevazione")) or ril_sem_mp

    # 3. Mensile Infortuni latest year & max month
    men_year = None
    men_max_month = 0
    ril_men_inf = None
    for yr in [now_year, now_year - 1]:
        found = 0
        for m in range(12, 0, -1):
            d = fetch_json_retry(f"{EP_MEN_INF}?Regione=Molise&AnnoAccadimento={yr}&MeseAccadimento={m:02d}", retries=2, allow_500=True)
            rows = d.get("DatiConCadenzaMensileInfortuni")
            if rows:
                found = m
                ril_men_inf = clean_str(rows[0].get("DataRilevazione"))
                break
        if found > 0:
            men_year = yr
            men_max_month = found
            break

    # 4. Mensile MP DataRilevazione for same latest month
    ril_men_mp = None
    if men_year and men_max_month:
        d = fetch_json_retry(f"{EP_MEN_MP}?Regione=Molise&AnnoProtocollo={men_year}&MeseProtocollo={men_max_month:02d}", retries=2, allow_500=True)
        rows = d.get("DatiMensiliMalattieProfessionaliDataProt")
        if rows:
            ril_men_mp = clean_str(rows[0].get("DataRilevazione"))

    # Align on the 5 most recent consolidated years common to Infortuni & MP
    common_years = sorted(set(sem_inf_years) & set(sem_mp_years))[-5:]
    if len(common_years) < 3:
        raise RuntimeError(f"Too few common consolidated years discovered: inf={sem_inf_years}, mp={sem_mp_years}")

    return {
        "consolidated_years": common_years,
        "ril_sem_inf": ril_sem_inf,
        "ril_sem_mp": ril_sem_mp,
        "men_year": men_year,
        "men_prev_year": men_year - 1 if men_year else None,
        "men_max_month": men_max_month,
        "ril_men_inf": ril_men_inf,
        "ril_men_mp": ril_men_mp,
    }


def load_subsector_table():
    txt = fetch_text(TIP_SUBSETTORE_URL)
    sub_desc = {}
    for r in csv.DictReader(io.StringIO(txt), delimiter=";"):
        sub_desc[r["SubSettoreCorrelatoMalattia"].strip()] = r["DescrSubSettoreCorrelato"].strip()
    return sub_desc


def pull_semestrale_infortuni(years, workers=12):
    """Fetch all 20 regions x 5 years x 12 months from DatiConCadenzaSemestraleInfortuni REST API."""
    y_map = {y: i for i, y in enumerate(years)}
    tasks = [(r_idx, reg_param, yr, m) for r_idx, reg_param in API_REGS for yr in years for m in range(1, 13)]
    print(f"[1/4] Fetching Semestrale Infortuni: {len(tasks)} API calls ({years[0]}-{years[-1]})...")

    def worker(task):
        r_idx, reg_param, yr, m = task
        url = f"{EP_SEM_INF}?Regione={reg_param}&AnnoAccadimento={yr}&MeseAccadimento={m:02d}"
        data = fetch_json_retry(url, retries=3, allow_500=True)
        rows = data.get("DatiConCadenzaSemestraleInfortuni") or []
        local_cube = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
        local_gg = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
        y = y_map[yr]
        for rec in rows:
            gest = clean_str(rec.get("Gestione"))
            a = map_ateco(clean_str(rec.get("SettoreAttivitaEconomica")), gest)
            mod = clean_str(rec.get("ModalitaAccadimento"))
            mez = clean_str(rec.get("ConSenzaMezzoTrasporto"))
            m_idx = 0 if (mod == "N" and mez == "N") else (1 if mod == "N" else 2)
            e = map_age(rec.get("Eta"))
            nasc = clean_str(rec.get("LuogoNascita"))
            n = 1 if (nasc not in ("ITAL", "", "ND")) else 0

            acc = 1 if clean_str(rec.get("DefinizioneAmministrativa")) == "P" else 0
            ma = 1 if clean_str(rec.get("DefinizioneAmministrativaEsitoMortale")) == "P" else 0
            ind = clean_str(rec.get("Indennizzo"))
            perm = 1 if ind in ("CA", "RD") else 0
            rd = 1 if ind == "RD" else 0
            try:
                gg = int(rec.get("GiorniIndennizzati") or 0)
                if gg < 0: gg = 0
            except Exception:
                gg = 0
            ggc = 1 if gg > 0 else 0

            v = local_cube[(y, r_idx, a, m_idx, e, n)]
            v[0] += 1; v[1] += acc; v[2] += ma; v[3] += perm; v[4] += rd; v[5] += gg; v[6] += ggc

            if gest == "I":
                ggi = GG_MAP.get(clean_str(rec.get("GrandeGruppoTariffario")), 10)
                vg = local_gg[(y, ggi, m_idx, n)]
                vg[0] += 1; vg[1] += acc; vg[2] += ma; vg[3] += perm; vg[4] += rd; vg[5] += gg; vg[6] += ggc
        return len(rows), local_cube, local_gg

    cube = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
    gg_cube = defaultdict(lambda: [0, 0, 0, 0, 0, 0, 0])
    total_records = 0
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            cnt, lc, lg = fut.result()
            total_records += cnt
            for k, v in lc.items():
                dst = cube[k]
                for idx in range(7): dst[idx] += v[idx]
            for k, v in lg.items():
                dst = gg_cube[k]
                for idx in range(7): dst[idx] += v[idx]
            done += 1
            if done % 200 == 0 or done == len(tasks):
                print(f"      Semestrale Infortuni progress: {done}/{len(tasks)} ({total_records:,} records)")
    return total_records, cube, gg_cube


def pull_semestrale_mp(years, sub_desc, workers=12):
    """Fetch all 20 regions x 5 years x 12 months from DatiSemestraliMalattieProfessionaliDataProt REST API."""
    y_map = {y: i for i, y in enumerate(years)}
    tasks = [(r_idx, reg_param, yr, m) for r_idx, reg_param in API_REGS for yr in years for m in range(1, 13)]
    print(f"[2/4] Fetching Semestrale Malattie Professionali: {len(tasks)} API calls ({years[0]}-{years[-1]})...")

    def worker(task):
        r_idx, reg_param, yr, m = task
        url = f"{EP_SEM_MP}?Regione={reg_param}&AnnoProtocollo={yr}&MeseProtocollo={m:02d}"
        data = fetch_json_retry(url, retries=3, allow_500=True)
        rows = data.get("DatiSemestraliMalattieProfessionaliDataProt") or []
        local_cube = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
        y = y_map[yr]
        for rec in rows:
            s = map_subsector(
                clean_str(rec.get("SubSettoreCorrelatoMalattia")),
                clean_str(rec.get("SettoreCorrelatoMalattia")),
                clean_str(rec.get("Gestione")),
                sub_desc,
            )
            icda = clean_str(rec.get("ICD10accertato"))
            icdd = clean_str(rec.get("ICD10denunciato"))
            ag = clean_str(rec.get("AgenteCausaleAccertato") or rec.get("AgenteCausale"))
            p = map_pathology(icda, icdd, ag)
            nasc = clean_str(rec.get("LuogoNascita"))
            n = 1 if (nasc not in ("ITAL", "", "ND")) else 0
            g = 0 if clean_str(rec.get("Genere")) == "M" else 1

            acc = 1 if clean_str(rec.get("DefinizioneAmministrativaCaso")) == "P" else 0
            ind = clean_str(rec.get("Indennizzo"))
            ca = 1 if ind == "CA" else 0
            rd = 1 if ind == "RD" else 0
            try:
                gr = int(rec.get("GradoMenomazioneCaso") or 0)
                if gr < 0: gr = 0
            except Exception:
                gr = 0
            grc = 1 if gr > 0 else 0

            v = local_cube[(y, r_idx, s, p, n, g)]
            v[0] += 1; v[1] += acc; v[2] += ca; v[3] += rd; v[4] += gr; v[5] += grc
        return len(rows), local_cube

    cube = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    total_records = 0
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            cnt, lc = fut.result()
            total_records += cnt
            for k, v in lc.items():
                dst = cube[k]
                for idx in range(6): dst[idx] += v[idx]
            done += 1
            if done % 200 == 0 or done == len(tasks):
                print(f"      Semestrale MP progress: {done}/{len(tasks)} ({total_records:,} records)")
    return total_records, cube


def pull_mensile_pulse_infortuni(curr_year, prev_year, max_month, workers=12):
    """Compute YoY monthly pulse directly from DatiConCadenzaMensileInfortuni Open API."""
    tasks = [
        (yr, reg_param, m)
        for yr in (prev_year, curr_year)
        for _, reg_param in API_REGS
        for m in range(1, max_month + 1)
    ]
    print(f"[3/4] Fetching Mensile Infortuni Pulse ({prev_year} vs {curr_year}, M01-M{max_month:02d}): {len(tasks)} API calls...")

    keys_spec = [
        ("tot",          "Totale Denunce Italia",                       "vol"),
        ("gestI_wp",     "Gest. I – In luogo di lavoro (senza mezzo)",  "vol"),
        ("ind_wp",       "Tariffaria Industria – Senza mezzo",          "vol"),
        ("sec_C",        "Manifatturiero (C) – Occasione lavoro",       "sec"),
        ("sec_F",        "Costruzioni (F) – Occasione lavoro",          "sec"),
        ("gg3_ind",      "GG 3 Costruzioni e impianti (Industria)",     "sec"),
        ("sec_C25",      "C 25 Prodotti in metallo",                    "sec"),
        ("sec_E",        "Acqua, Fognature, Rifiuti (E)",               "sec"),
        ("sec_C20",      "C 20 Chimica",                                "sec"),
        ("sec_C19",      "C 19 Raffinazione petrolio",                  "sec"),
        ("est_wp",       "Lavoratori nati all'estero – Senza mezzo",    "dem"),
        ("mor_tot",      "Mortali Totali Italia",                       "mor"),
        ("mor_wp",       "Mortali In luogo di lavoro (senza mezzo)",    "mor"),
        ("mor_ind_wp",   "Mortali Tariffaria Industria (senza mezzo)",  "mor"),
        ("mor_gg3_ind",  "Mortali GG 3 Costruzioni/Impianti (Ind.)",    "mor"),
        ("mor_est_wp",   "Mortali Nati all'estero (senza mezzo)",       "mor"),
    ]

    def worker(task):
        yr, reg_param, m = task
        url = f"{EP_MEN_INF}?Regione={reg_param}&AnnoAccadimento={yr}&MeseAccadimento={m:02d}"
        data = fetch_json_retry(url, retries=3, allow_500=True)
        rows = data.get("DatiConCadenzaMensileInfortuni") or []
        c = defaultdict(int)
        for rec in rows:
            gest = clean_str(rec.get("Gestione"))
            gtar = clean_str(rec.get("GestioneTariffaria"))
            gg   = clean_str(rec.get("GrandeGruppoTariffario"))
            mod  = clean_str(rec.get("ModalitaAccadimento"))
            mez  = clean_str(rec.get("ConSenzaMezzoTrasporto"))
            ateco = clean_str(rec.get("SettoreAttivitaEconomica"))
            nasc = clean_str(rec.get("LuogoNascita"))
            morte = clean_str(rec.get("DataMorte")) != ""
            is_occ = (mod == "N")
            is_wp  = (mod == "N" and mez == "N")
            is_est = (nasc not in ("ITAL", "", "ND"))

            c["tot"] += 1
            if gest == "I" and is_wp: c["gestI_wp"] += 1
            if gest == "I" and gtar == "1" and is_wp: c["ind_wp"] += 1
            if gest == "I" and is_occ:
                ateco2 = ateco[:4].strip()
                if ateco2.startswith("C "): c["sec_C"] += 1
                elif ateco2.startswith("F "): c["sec_F"] += 1
                elif ateco2.startswith("E "): c["sec_E"] += 1
                if ateco2 == "C 25": c["sec_C25"] += 1
                elif ateco2 == "C 20": c["sec_C20"] += 1
                elif ateco2 == "C 19": c["sec_C19"] += 1
                if gtar == "1" and gg == "3": c["gg3_ind"] += 1
            if is_wp and is_est: c["est_wp"] += 1
            if morte:
                c["mor_tot"] += 1
                if is_wp: c["mor_wp"] += 1
                if gest == "I" and gtar == "1" and is_wp: c["mor_ind_wp"] += 1
                if gest == "I" and gtar == "1" and gg == "3" and is_occ: c["mor_gg3_ind"] += 1
                if is_wp and is_est: c["mor_est_wp"] += 1
        return yr, c

    agg = {prev_year: defaultdict(int), curr_year: defaultdict(int)}
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            yr, c = fut.result()
            for k, v in c.items():
                agg[yr][k] += v
            done += 1
            if done % 100 == 0 or done == len(tasks):
                print(f"      Mensile Infortuni progress: {done}/{len(tasks)}")

    items = []
    for k, label, cat in keys_spec:
        if agg[prev_year][k] > 0 or agg[curr_year][k] > 0:
            items.append({
                "label": label,
                "y2025": agg[prev_year][k],
                "y2026": agg[curr_year][k],
                "cat": cat,
            })
    return items


def pull_mensile_pulse_mp(curr_year, prev_year, max_month, workers=12):
    """Compute YoY monthly MP pulse directly from DatiMensiliMalattieProfessionaliDataProt Open API."""
    tasks = [
        (yr, reg_param, m)
        for yr in (prev_year, curr_year)
        for _, reg_param in API_REGS
        for m in range(1, max_month + 1)
    ]
    print(f"[4/4] Fetching Mensile Malattie Professionali Pulse ({prev_year} vs {curr_year}, M01-M{max_month:02d}): {len(tasks)} API calls...")

    keys_spec = [
        ("tot",   "Totale Malattie Professionali Italia",                 "tot"),
        ("gestI", "Gestione Industria e Servizi",                         "tot"),
        ("ear",   "Malattie dell'orecchio (H60–H95 · Rumore/Ipoacusia)",  "ear"),
        ("osteo", "Sistema osteomuscolare (M00–M99)",                     "oth"),
        ("nerv",  "Sistema nervoso (G00–G99)",                            "oth"),
        ("resp",  "Apparato respiratorio (J00–J99)",                      "oth"),
        ("tum",   "Tumori professionali (C00–D48)",                       "oth"),
        ("est",   "Lavoratori nati all'estero (tutte le MP)",             "dem"),
    ]

    def worker(task):
        yr, reg_param, m = task
        url = f"{EP_MEN_MP}?Regione={reg_param}&AnnoProtocollo={yr}&MeseProtocollo={m:02d}"
        data = fetch_json_retry(url, retries=3, allow_500=True)
        rows = data.get("DatiMensiliMalattieProfessionaliDataProt") or []
        c = defaultdict(int)
        for rec in rows:
            gest = clean_str(rec.get("Gestione"))
            icd  = clean_str(rec.get("ICD10denunciato")).upper()
            nasc = clean_str(rec.get("LuogoNascita"))
            c["tot"] += 1
            if gest == "I": c["gestI"] += 1
            if icd.startswith(("H6", "H7", "H8", "H9")): c["ear"] += 1
            elif icd.startswith("M"): c["osteo"] += 1
            elif icd.startswith("G"): c["nerv"] += 1
            elif icd.startswith("J"): c["resp"] += 1
            elif icd.startswith(("C", "D0", "D1", "D2", "D3", "D4")): c["tum"] += 1
            if nasc not in ("ITAL", "", "ND"): c["est"] += 1
        return yr, c

    agg = {prev_year: defaultdict(int), curr_year: defaultdict(int)}
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            yr, c = fut.result()
            for k, v in c.items():
                agg[yr][k] += v
            done += 1
            if done % 100 == 0 or done == len(tasks):
                print(f"      Mensile MP progress: {done}/{len(tasks)}")

    items = []
    for k, label, cat in keys_spec:
        if agg[prev_year][k] > 0 or agg[curr_year][k] > 0:
            items.append({
                "label": label,
                "y2025": agg[prev_year][k],
                "y2026": agg[curr_year][k],
                "cat": cat,
            })
    return items


def main():
    parser = argparse.ArgumentParser(description="Aggiorna Osservatorio INAIL tramite INAIL Open API REST.")
    parser.add_argument("--force", action="store_true", help="Forza la rigenerazione anche se DataRilevazione non è cambiata.")
    parser.add_argument("--workers", type=int, default=12, help="Numero massimo di thread paralleli (default: 12).")
    args = parser.parse_args()

    t0 = time.time()
    print("=== INAIL Open API Sync: verifica rilasci correnti ===")
    rel = discover_releases()
    print("Rilasci rilevati:", json.dumps(rel, ensure_ascii=False))

    # Smart-skip check against data/metadata.json
    if not args.force and os.path.exists(META_PATH):
        prev_meta = json.load(open(META_PATH, encoding="utf-8"))
        same = (
            prev_meta.get("ril_sem_inf") == rel["ril_sem_inf"]
            and prev_meta.get("ril_sem_mp") == rel["ril_sem_mp"]
            and prev_meta.get("ril_men_inf") == rel["ril_men_inf"]
            and prev_meta.get("ril_men_mp") == rel["ril_men_mp"]
            and prev_meta.get("consolidated_years") == rel["consolidated_years"]
        )
        if same:
            print("Nessun nuovo rilascio INAIL rispetto a data/metadata.json. Uscita senza modifiche.")
            return 0

    sub_desc = load_subsector_table()
    years = rel["consolidated_years"]

    tot_inf, inf_cube, gg_cube = pull_semestrale_infortuni(years, workers=args.workers)
    tot_mp, mp_cube = pull_semestrale_mp(years, sub_desc, workers=args.workers)
    pulse_inf_items = pull_mensile_pulse_infortuni(rel["men_year"], rel["men_prev_year"], rel["men_max_month"], workers=args.workers)
    pulse_mp_items  = pull_mensile_pulse_mp(rel["men_year"], rel["men_prev_year"], rel["men_max_month"], workers=args.workers)

    # Fail-safe sanity check before writing anything
    if tot_inf < 1_000_000 or tot_mp < 100_000:
        raise RuntimeError(f"Sanity check failed (tot_inf={tot_inf}, tot_mp={tot_mp}). Aborting without overwriting index.html.")

    sync_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    m_name = MONTH_NAMES_IT[rel["men_max_month"]]
    pulse_period = f"Gennaio–{m_name} {rel['men_year']} vs Gennaio–{m_name} {rel['men_prev_year']}"

    # Merge historical consolidated archive (2014-2020) with live Open API years (2021-2025+)
    all_years = list(years)
    hist_inf_total = 0
    hist_mp_total = 0
    archive_data = None
    if os.path.exists(ARCHIVE_PATH):
        with gzip.open(ARCHIVE_PATH, "rt", encoding="utf-8") as af:
            archive_data = json.load(af)
        hist_years = [y for y in archive_data["meta"]["years"] if y not in years]
        all_years = sorted(hist_years + years)
        print(f"Merging historical archive years {hist_years} with live Open API years {years} -> full span {all_years[0]}-{all_years[-1]}")

    all_y_map = {y: i for i, y in enumerate(all_years)}
    api_y_to_all = {i: all_y_map[y] for i, y in enumerate(years)}

    # Pack Infortuni cube (historical + live API)
    packed_inf = []
    gg_rows = []
    if archive_data:
        for hy in sorted(archive_data["inf_by_year"].keys()):
            if hy in years:
                continue  # Live API takes precedence for overlapping years
            yi = all_y_map[hy]
            stride_inf = 21 * 27 * 3 * 6 * 2
            for row in archive_data["inf_by_year"][hy]:
                packed_inf.append([yi * stride_inf + row[0]] + row[1:])
                hist_inf_total += row[1]
            for row in archive_data["gg_by_year"].get(hy, []):
                gg_rows.append([yi] + row)

    for (y, r, a, m, e, n), v in inf_cube.items():
        yi = api_y_to_all[y]
        k = ((((yi * 21 + r) * 27 + a) * 3 + m) * 6 + e) * 2 + n
        packed_inf.append([k] + v)
    for (y, ggi, m, n), v in gg_cube.items():
        gg_rows.append([api_y_to_all[y], ggi, m, n] + v)

    tot_inf_full = tot_inf + hist_inf_total

    raw_data = {
        "meta": {
            "rilevazione": rel["ril_sem_inf"],
            "periodo": f"{all_years[0]}-{all_years[-1]}",
            "record_totali": tot_inf_full,
            "ultimo_sync": sync_utc,
            "fonte_url": "https://dati.inail.it/portale/it/dataset/open-api.html",
        },
        "years": all_years,
        "ateco": [{"code": c, "label": l, "div": d} for c, l, d in KEY_ATECO],
        "regs": [{"key": k, "label": l, "area": a} for k, l, a, _ in REGS],
        "areas": ["Nord-Ovest", "Nord-Est", "Centro", "Sud", "Isole e Altro"],
        "mods": ["In luogo di lavoro (senza mezzo)", "In occasione di lavoro (con mezzo)", "In itinere"],
        "ages": ["<25", "25–34", "35–44", "45–54", "55–64", "65+"],
        "nats": ["Nati in Italia", "Nati all'estero"],
        "gg_labels": [
            "1 - Lav. agricole e alimenti",
            "2 - Chimica, plastica, carta",
            "3 - Costruzioni e impianti",
            "4 - Energia e comunicazioni",
            "5 - Legno e affini",
            "6 - Metalli e macchinari",
            "7 - Mineraria, rocce e vetro",
            "8 - Tessile, cuoi e confezioni",
            "9 - Trasporti e magazzini",
            "0 - Attività varie",
            "X - Non determinato",
        ],
        "cube": packed_inf,
        "gg": gg_rows,
        "pulse2026": {
            "rilevazione": rel["ril_men_inf"],
            "periodo": pulse_period,
            "items": pulse_inf_items,
        },
    }

    # Pack MP cube (historical + live API)
    packed_mp = []
    if archive_data:
        stride_mp = 21 * 14 * 7 * 2 * 2
        for hy in sorted(archive_data["mp_by_year"].keys()):
            if hy in years:
                continue
            yi = all_y_map[hy]
            for row in archive_data["mp_by_year"][hy]:
                packed_mp.append([yi * stride_mp + row[0]] + row[1:])
                hist_mp_total += row[1]
    for (y, r, s, p, n, g), v in mp_cube.items():
        yi = api_y_to_all[y]
        k = ((((yi * 21 + r) * 14 + s) * 7 + p) * 2 + n) * 2 + g
        packed_mp.append([k] + v)
    tot_mp_full = tot_mp + hist_mp_total

    mp_data = {
        "meta": {
            "rilevazione": rel["ril_sem_mp"],
            "periodo": f"{all_years[0]}-{all_years[-1]}",
            "record_totali": tot_mp_full,
            "ultimo_sync": sync_utc,
            "fonte_url": "https://dati.inail.it/portale/it/dataset/open-api.html",
        },
        "sectors": [{"code": c, "label": l} for c, l in MP_SECTORS],
        "groups": [{"code": c, "label": l} for c, l in MP_GROUPS],
        "cube": packed_mp,
        "pulse2026": {
            "rilevazione": rel["ril_men_mp"] or rel["ril_men_inf"],
            "periodo": pulse_period,
            "items": pulse_mp_items,
        },
    }

    # Write external flat-array data bundle (iOS Safari / WebKit safe: zero giant inline JS AST!)
    inf_flat = []
    for row in packed_inf:
        inf_flat.extend(row)
    gg_flat = []
    for row in gg_rows:
        gg_flat.extend(row)
    mp_flat = []
    for row in packed_mp:
        mp_flat.extend(row)

    raw_data_out = dict(raw_data)
    del raw_data_out["cube"]
    del raw_data_out["gg"]
    raw_data_out["cube_flat"] = inf_flat
    raw_data_out["gg_flat"] = gg_flat

    mp_data_out = dict(mp_data)
    del mp_data_out["cube"]
    mp_data_out["cube_flat"] = mp_flat

    ver_tag = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M")
    os.makedirs(META_DIR, exist_ok=True)
    bundle_path = os.path.join(META_DIR, "inail_data.json")
    bundle = {"version": sync_utc, "raw": raw_data_out, "mp": mp_data_out}
    with open(bundle_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, separators=(",", ":"), ensure_ascii=False)

    # Compile lightweight index.html from template with cache-busting data version
    tpl = open(TEMPLATE_PATH, encoding="utf-8").read()
    final_html = tpl.replace("__DATA_VERSION__", ver_tag)
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(final_html)

    meta_out = {
        **rel,
        "all_years": all_years,
        "tot_infortuni": tot_inf_full,
        "tot_infortuni_api_5y": tot_inf,
        "tot_malattie_professionali": tot_mp_full,
        "tot_mp_api_5y": tot_mp,
        "infortuni_cube_cells": len(packed_inf),
        "mp_cube_cells": len(packed_mp),
        "pulse_period": pulse_period,
        "ultimo_sync_utc": sync_utc,
        "open_api_docs": "https://dati.inail.it/portale/it/dataset/open-api.html",
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta_out, f, indent=2, ensure_ascii=False)

    elapsed = time.time() - t0
    print(f"\n=== SYNC COMPLETATO in {elapsed:.1f}s ===")
    print(f"  index.html: {os.path.getsize(OUTPUT_HTML)/1024:.1f} KB")
    print(f"  Infortuni {all_years[0]}-{all_years[-1]} (Archivio 2014-2020 + API ril. {rel['ril_sem_inf']}): {tot_inf_full:,} record ({len(packed_inf):,} celle)")
    print(f"  Malattie Prof. {all_years[0]}-{all_years[-1]} (Archivio 2014-2020 + API ril. {rel['ril_sem_mp']}): {tot_mp_full:,} record ({len(packed_mp):,} celle)")
    print(f"  Polso mensile ({pulse_period}, ril. {rel['ril_men_inf']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
