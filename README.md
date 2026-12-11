# Osservatorio Open Data INAIL · Messa in Sicurezza dei Luoghi di Lavoro

[![Open API INAIL](https://img.shields.io/badge/Aggiornamento-INAIL%20Open%20API%20%2B%20GitHub%20Actions-002D5C?style=flat-square&logo=githubactions)](https://dati.inail.it/portale/it/dataset/open-api.html)
[![Microdati Infortuni](https://img.shields.io/badge/Infortuni%202014--2025-7.502.042%20record-0B5ED7?style=flat-square)](#fonti-ufficiali-normativa-e-metodologia)
[![Malattie Professionali](https://img.shields.io/badge/Malattie%20Prof.%202014--2025-775.152%20record-D97706?style=flat-square)](#4-malattie-professionali--focus-tema-10-rumore--ipoacusia-icd-10-h833)
[![Aggiornamento 2026](https://img.shields.io/badge/Rilevazione-Sem.%2030%2F04%2F2026%20%7C%20Mens.%2031%2F10%2F2026-DC2626?style=flat-square)](#aggiornamento-automatico-tramite-inail-open-api)
[![Zero Backend](https://img.shields.io/badge/Architettura-HTML%20Standalone%20%2F%20GitHub%20Pages-059669?style=flat-square)](#utilizzo-e-pubblicazione)
[![Licenza AGPLv3](https://img.shields.io/badge/Licenza%20Codice-GNU%20AGPLv3-blue?style=flat-square)](LICENSE)
[![Live Demo](https://img.shields.io/badge/GitHub%20Pages-osservatorio--inail-002D5C?style=flat-square&logo=github)](https://pingsafety.github.io/osservatorio-inail/)

Dashboard interattiva **100% standalone (zero backend)** per l'esplorazione statistica, l'analisi di tendenze e la ricerca di correlazioni sugli **Open Data storici INAIL** (*Infortuni sul lavoro* e *Malattie Professionali*), progettata a supporto dei progetti di ingegneria della sicurezza nei luoghi di lavoro (**D.Lgs. 81/2008**, **D.L. 159/2025**, **Regolamento Macchine UE 2023/1230** e norme tecniche **UNI-EN / ISO**).

> [!IMPORTANT]
> **Avviso di indipendenza:** Questa dashboard è un'elaborazione **indipendente** realizzata da un **Consulente di Sicurezza Industriale** a partire dagli Open Data pubblici rilasciati da INAIL (licenza IODL v2.0). **Non è prodotta né affiliata con INAIL**: il logo INAIL nell'intestazione è utilizzato esclusivamente per citare e collegare direttamente la fonte ufficiale [Open Data Storici INAIL – Infortuni sul lavoro](https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/infortuni-sul-lavoro.html?page=1).

---

## Anteprima della Dashboard

### 1. Panoramica, KPI Dinamici & Tendenze (Regressione Lineare OLS)
Vista d'insieme con **7 filtri in cross-filtering istantaneo**, 8 preset tematici rapidi, 6 KPI dinamici (inclusa *Durata Media Assenza* in evidenza), banner di *Insight automatici*, serie storica **2014–2025** con **retta di tendenza OLS**, confronto Top 12 ATECO con legenda cromatica esplicita ed evoluzione dei tassi strutturali (*Quota Estero %* e *Menomazione Permanente %*).

![Panoramica e Tendenze INAIL](docs/screenshots/01_panoramica_tendenze.png)

### 2. Correlazioni Inter-Settoriali & Heatmap Pearson *r* (5×5)
Scatter/Bubble Plot interattivo tra comparti ATECO 2-digit con scelta libera degli assi X/Y, calcolo live del **coefficiente di correlazione di Pearson (*r*)**, varianza spiegata (**R²**), pendenza della retta OLS, quadrante outlier ad alto rischio e **Matrice Heatmap 5×5 cliccabile**.

![Correlazioni Statistiche e Heatmap Pearson](docs/screenshots/02_correlazioni_statistiche.png)

### 3. Matrice 13 Temi di Messa in Sicurezza & Grandi Gruppi Tariffari
Correlazione dinamica tra i **13 ambiti tecnici di adeguamento industriale** (fuori sagoma, etichettatura CLP-GHS, scale a pioli >5 m, piani antiscivolo R13, coperture/fotovoltaico, parapetti, dispersione termica, LOTO, cartellonistica ISO 7010, rumore, fuoriuscite fluidi/ATEX, sversamenti Seveso III, reti fognarie) e i microdati INAIL filtrati, con filtro rapido 1-click su ciascun tema.

![Matrice 13 Ambiti Tecnici di Messa in Sicurezza](docs/screenshots/03_matrice_13_ambiti_sicurezza.png)

### 4. Malattie Professionali · Focus Tema 10 (Rumore & Ipoacusia ICD-10 `H83.3`)
Scheda dedicata ai **775.152 microdati INAIL Malattie Professionali (2014–2025)** + polso congiunturale ottobre 2026, con isolamento dell'**ipoacusia / trauma acustico da rumore (`H83.3` / Agente Causale Rumore)**, confronto tra i 7 gruppi ICD-10, ripartizione per settore produttivo e regione, ed esportazione CSV dedicata.

![Malattie Professionali e Ipoacusia da Rumore](docs/screenshots/04_malattie_professionali_rumore.png)

---

## Evidenze Principali (Dati Reali INAIL)

### Infortuni in Ambiente di Lavoro (2020–2024 consolidato, ril. 31/10/2025)
Nel perimetro **Industria Core (ATECO `B–F`)**, Gestione *Industria e Servizi*, eventi **in occasione di lavoro senza mezzo di trasporto** (strettamente interni a stabilimenti, impianti e cantieri):

| Indicatore | Valore (2020–2024) | Peso / Confronto |
| :--- | :---: | :--- |
| **Infortuni accertati positivi** | **484.711** | 35,7% del totale Gestione I (su 599.810 denunce) |
| **Esiti mortali accertati** | **964** | **53,0%** di tutti i morti in luogo di lavoro Gest. I (letalità **1,99‰**, 1,5× la media) |
| **Menomazioni permanenti (CA+RD)** | **47.559** | **49,8%** del totale Gest. I (di cui **11.185 rendite gravi ≥16%**) |
| **Durata media assenza** | **38,3 giorni** | **18,20 milioni** di giornate di inabilità totale perse |
| **Lavoratori nati all'estero** | **25,1%** | In crescita costante ogni anno: dal **22,0% (2020)** al **27,6% (2024)** *(picchi fino al 39,4% in `F 41`)* |
| **Vulnerabilità Over 45** | **50,6% infortuni** | Concentrano il **74,0% degli esiti mortali** e il **68,9% delle permanenti** (rischio permanenza **4,7×** tra 55–64 anni e <25) |
| **Manutenzione macchine (`C 33` – LOTO)** | **14.669 acc. / 39 morti** | Letalità **2,66‰** (oltre **2,3×** la media manifatturiera dell'1,15‰), permanenza **10,6%** |
| **Polso Congiunturale Ott. 2026** | **Gen–Ott 2026 vs 2025** | Mortali in luogo di lavoro senza mezzo **+8,2%**; Tariffaria Industria **+10,8%**; mortali esteri **+25,8%** |

### Malattie Professionali · Tema 10 Rumore & Ipoacusia (2020–2024 + Ott. 2026)
- **Ipoacusia / Trauma acustico da rumore (`H83.3` / Agente Rumore):** **19.265 denunce** (in crescita del **+71,5%** dal 2020 al 2024: da 2.815 a 4.829), **9.681 casi riconosciuti positivi (50,3%)**, **6.880 indennizzi permanenti (71,1% dei casi riconosciuti)** di cui **2.613 rendite dirette ≥16%**.
- **Settori più colpiti (casi riconosciuti):** **Costruzioni & Impianti (4.018)** e **Metalmeccanica & Metallurgia (2.385)** concentrano insieme il **66,1%** dei casi nazionali.
- **Polso Ott. 2026:** Malattie professionali totali **+15,8%** (81.494 → 94.394); **Malattie dell'orecchio `H60–H95` +9,1%** (4.351 → 4.746, 3° gruppo patologico in Italia).

---

## Filtri e Funzionalità Interattive

| Dimensione | Controllo nella Dashboard | Valore Analitico |
| :--- | :--- | :--- |
| **Preset per ambito** | 8 pulsanti 1-click pre-mappati sui 13 ambiti tecnici | Isolamento immediato per rischio (*Cadute*, *LOTO*, *Processo/Chimico*, *Antiscivolo R13*, *ISO 7010*, *Reti Fognarie*) |
| **Periodo (Anno)** | Multi-selezione **12 anni (`2014–2025`)** + scorciatoie `Ultimi 5 anni`, `2014–19` (pre-COVID), `Tutti` | Confronto di lungo periodo pre/post-pandemia e trend decennale |
| **Codici ATECO** | Multi-select ricercabile su 27 comparti + macro-sezioni | Drill-down su singoli codici 2-digit (`F 41–43`, `C 10–33`, `D 35`, `E 36–39`, `B`, `H 52`) |
| **Fascia d'età** | `<25`, `25–34`, `35–44`, `45–54`, `55–64`, `65+` + `Solo Over 45` | Evidenzia il moltiplicatore di gravità e durata assenza legato all'invecchiamento |
| **Tipologia · Modalità** | `Luogo di lavoro (no mezzo)`, `Con mezzo`, `In itinere` | Esclude gli incidenti stradali per isolare i rischi di stabilimento/impianto |
| **Tipologia · Esito** | `Accertati`, `Denunce`, `Permanenti`, `Rendite ≥16%`, `Mortali`, `Giornate` | Cambio istantaneo della metrica su tutti i grafici e classifiche |
| **Nazionalità** | `Tutti`, `Nati in Italia`, `Nati all'estero` | Supporto diretto al **Tema 9 (Cartellonistica UNI EN ISO 7010)** e **Tema 2 (CLP-GHS)** |
| **Territorio** | `Tutta Italia`, 5 macro-aree o singola Regione (20 regioni) | Analisi locale per priorità operative e territoriali |
| **Deep-link & Export** | URL hash (`#overview`, `#correlations`, `#themes`, `#pulse`, `#mp`) + **Esporta CSV** | Condivisione diretta per singola scheda ed esportazione Excel-ready (UTF-8 BOM, separatore `;`) |
| **Accessibilità & UI/UX** | Design system **UI/UX Pro Max** & **WCAG 2.2 AA** | Iconografia SVG vettoriale, tipografia `Plus Jakarta Sans` + `Inter` + `tabular-nums`, navigazione tastiera (`skip-link`, tablist ARIA, `focus-visible`), `prefers-reduced-motion`, validazione inline del form e touch target ≥ 44px su mobile / iOS |
| **Form Osservazioni** | Modulo integrato in calce alla dashboard (`#osservazioni`) | Invio diretto a `ping.safety.eng@gmail.com` (via FormSubmit su GitHub Pages + fallback automatico `mailto:` in locale) con allegato opzionale dei filtri e KPI attivi |

---

## Aggiornamento Automatico tramite INAIL Open API

La piattaforma si mantiene **costantemente aggiornata in automatico** grazie a un'architettura ibrida alimentata dalle [**INAIL Open API REST ufficiali**](https://dati.inail.it/portale/it/dataset/open-api.html) e orchestrata da **GitHub Actions** ([`.github/workflows/update-inail-data.yml`](.github/workflows/update-inail-data.yml)):

1. **Serie storica consolidata 2014–2020 (`data/archive_2014_2020.json.gz`):** archivio immutabile compresso (~588 KB) estratto dai rilasci storici consolidati INAIL (`2019/02`, `2021/02`, `2025/02`), contenente **4.449.496** infortuni e **400.106** malattie professionali.
2. **Finestra consolidata più recente (`2021–2025`, ril. `30/04/2026`) + Polso Mensile (`Gen–Ott 2026`, ril. `31/10/2026`):** estratti e aggiornati automaticamente da [`scripts/update_inail_data.py`](scripts/update_inail_data.py) interrogando i 4 endpoint REST ufficiali:
   - `https://dati.inail.it/api/OpenData/DatiConCadenzaSemestraleInfortuni`
   - `https://dati.inail.it/api/OpenData/DatiConCadenzaMensileInfortuni`
   - `https://dati.inail.it/api/OpenData/DatiSemestraliMalattieProfessionaliDataProt`
   - `https://dati.inail.it/api/OpenData/DatiMensiliMalattieProfessionaliDataProt`
3. **Schedulazione automatica:** il workflow GitHub Actions viene eseguito il **2 e il 16 di ogni mese** (oltre al trigger manuale `workflow_dispatch`), esegue uno *smart-check* in ~2 secondi sulle `DataRilevazione` correnti e, quando INAIL pubblica nuovi dati, rigenera `index.html` da [`src/dashboard_template.html`](src/dashboard_template.html), valida la sintassi JS e fa commit + re-deploy automatico su GitHub Pages.

## Utilizzo e Pubblicazione

La dashboard utilizza un'architettura leggera ottimizzata anche per **iOS Safari / mobile** (zero backend): **`index.html`** (~156 KB) carica in modo asincrono il bundle dati compatto **`data/inail_data.json`** con due cubi OLAP in array piatti numerici (**111.650 celle** esatte per i **7.502.042 infortuni 2014–2025** + **27.785 celle** per le **775.152 malattie professionali 2014–2025** — tempi di ricalcolo < 8 ms su browser desktop e mobile):

1. **Uso live su GitHub Pages:** visita direttamente [pingsafety.github.io/osservatorio-inail](https://pingsafety.github.io/osservatorio-inail/) (desktop e mobile).
2. **Uso locale:** esegui un server HTTP locale nella cartella del repository (es. `python -m http.server 8000`) e apri `http://localhost:8000/`.
3. **Pubblicazione su GitHub Pages:** attiva **Settings → Pages → Deploy from a branch (`main` / `/root`)** per ottenere una versione web live e auto-aggiornante.

### Struttura del Repository

```text
.
├── index.html                           # Dashboard interattiva leggera ~156 KB (UI/UX Pro Max · WCAG 2.2)
├── dashboard_inail_sicurezza.html       # Redirect leggero verso index.html (retrocompatibilità)
├── src/
│   └── dashboard_template.html          # Template sorgente dinamico HTML/CSS/JS
├── scripts/
│   └── update_inail_data.py             # Pipeline zero-dipendenze INAIL Open API + merge storico 2014-2020
├── data/
│   ├── inail_data.json                  # Bundle dati OLAP flat-array caricato via fetch() (iOS-safe)
│   ├── archive_2014_2020.json.gz        # Archivio storico consolidato 2014-2020 (compresso)
│   └── metadata.json                    # Tracciamento date di rilevazione e statistiche ultimo sync
├── .github/workflows/
│   └── update-inail-data.yml            # Workflow GitHub Actions (cron bimensile + trigger manuale)
├── README.md                            # Documentazione, evidenze, riferimenti e screenshot
├── LICENSE                              # Licenza codice (GNU AGPLv3) + attribuzione dati (IODL v2.0)
└── docs/
    └── screenshots/
        ├── 01_panoramica_tendenze.png
        ├── 02_correlazioni_statistiche.png
        ├── 03_matrice_13_ambiti_sicurezza.png
        └── 04_malattie_professionali_rumore.png
```

---

## Fonti Ufficiali, Normativa e Metodologia

### Fonti Dati INAIL
- **Open Data Storici – Infortuni sul lavoro (Semestrale 2025/02, rilevazione 31/10/2025, 21 archivi regionali, 3.024.370 record):** [dati.inail.it – Dati Storici Infortuni](https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/infortuni-sul-lavoro.html?page=1)
- **Open Data Storici – Malattie Professionali (Semestrale 2025/02, rilevazione 31/10/2025, Italia data protocollo, 321.703 record):** [dati.inail.it – Dati Storici Malattie Professionali](https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/malattie-professionali.html?page=1)
- **Tabelle Nazionali con Cadenza Mensile (rilevazione 31/10/2026):** [Tabelle Infortuni](https://dati.inail.it/portale/it/tabelle/tabelle-infortuni-sul-lavoro-con-cadenza-mensile.html) · [Tabelle Malattie Professionali](https://dati.inail.it/portale/it/tabelle/tabelle-malattie-professionali-con-cadenza-mensile.html)
- **Tabelle di Decodifica Ufficiali (ATECO 2007, Grandi Gruppi Tariffari, ICD-10, Agente Causale, Province):** [Dataset INAIL](https://dati.inail.it/portale/it/dataset/infortuni-sul-lavoro.html)

### Principali Riferimenti Normativi Coperti
- **D.Lgs. 9 aprile 2008, n. 81** (Testo Unico sulla Salute e Sicurezza sul Lavoro — artt. 63, 111–115, Titolo VIII Capo II Rumore, Titolo IX Agenti Chimici, All. IV, XXV, XXVI, L ATEX)
- **D.L. 159/2025** (nuovo art. 113 D.Lgs. 81/08 sulle scale verticali permanenti > 5 m / > 75°, adeguamento entro il 01/02/2026)
- **Regolamento (UE) 2023/1230** (Nuovo Regolamento Macchine — piena applicabilità dal 20/01/2027) e **UNI EN ISO 14118:2018** (LOTO / isolamento energie)
- **UNI EN ISO 14122 (parti 3 e 4)**, **UNI EN 795:2012**, **UNI 11560**, **DIN 51130 (R13)** (accessi in quota, parapetti, linee vita e superfici antisdrucciolo)
- **UNI EN ISO 7010** & **Regolamento CLP (CE 1272/2008)** / **UNI 5634** (segnaletica universale e identificazione tubazioni/sostanze)
- **UNI EN 458** & **EN 352** (selezione, impiego e *fit testing* degli otoprotettori)
- **Direttiva Seveso III (D.Lgs. 105/2015)**, **REACH (CE 1907/2006)** e **D.Lgs. 152/2006** (contenimento sversamenti e tutela ambientale)

### Nota Metodologica e Licenze
- Il tracciato Open Data pubblico degli Infortuni INAIL non espone le variabili dinamiche ESAW (*Deviazione*, *Agente materiale*, *Natura/Sede della lesione*); l'analisi correla quindi i rischi industriali attraverso settore ATECO 2-digit, Grande Gruppo Tariffario, modalità (senza mezzo di trasporto), gravità (morte, menomazione permanente, giornate di assenza) e demografia (età, paese di nascita, territorio).
- I dati INAIL sono rilasciati sotto licenza [**Italian Open Data License v2.0 (IODL v2.0)**](https://www.dati.gov.it/content/italian-open-data-license-v20). Il codice della dashboard è rilasciato sotto licenza **GNU Affero General Public License v3.0 (AGPLv3)** (vedi [LICENSE](LICENSE)).
- Per osservazioni, segnalazioni tecniche o richieste di analisi dedicata è possibile utilizzare il modulo integrato in calce alla dashboard oppure scrivere a `ping.safety.eng@gmail.com`.
