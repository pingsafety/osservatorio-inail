# Osservatorio Open Data INAIL · Messa in Sicurezza dei Luoghi di Lavoro

[![Open Data INAIL](https://img.shields.io/badge/Dati-Open%20Data%20INAIL%20(IODL%20v2.0)-002D5C?style=flat-square)](https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/infortuni-sul-lavoro.html?page=1)
[![Microdati Infortuni](https://img.shields.io/badge/Infortuni%202020--2024-3.024.370%20record-0B5ED7?style=flat-square)](#fonti-ufficiali-e-metodologia)
[![Malattie Professionali](https://img.shields.io/badge/Malattie%20Prof.%202020--2024-321.703%20record-D97706?style=flat-square)](#5-malattie-professionali--tema-10-rumore-e-ipoacusia)
[![Aggiornamento 2026](https://img.shields.io/badge/Polso%20Congiunturale-Ott.%202026-DC2626?style=flat-square)](#evidenze-principali)
[![Zero Backend](https://img.shields.io/badge/Architettura-HTML%20Standalone%20%2F%20GitHub%20Pages-059669?style=flat-square)](#utilizzo-e-pubblicazione)
[![Licenza AGPLv3](https://img.shields.io/badge/Licenza%20Codice-GNU%20AGPLv3-blue?style=flat-square)](LICENSE)
[![Live Demo](https://img.shields.io/badge/GitHub%20Pages-osservatorio--inail-002D5C?style=flat-square&logo=github)](https://pingsafety.github.io/osservatorio-inail/)

Dashboard interattiva **100% standalone (zero backend)** per l'esplorazione statistica, l'analisi di tendenze e la ricerca di correlazioni sugli **Open Data storici INAIL** (*Infortuni sul lavoro* e *Malattie Professionali*), progettata a supporto dei progetti di ingegneria della sicurezza nei luoghi di lavoro (**D.Lgs. 81/2008**, **D.L. 159/2025**, **Regolamento Macchine UE 2023/1230** e norme tecniche **UNI-EN / ISO**).

> [!IMPORTANT]
> **Avviso di indipendenza:** Questa dashboard è un'elaborazione **indipendente** realizzata da un **Consulente di Sicurezza Industriale** a partire dagli Open Data pubblici rilasciati da INAIL (licenza IODL v2.0). **Non è prodotta né affiliata con INAIL**: il logo INAIL nell'intestazione è utilizzato esclusivamente per citare e collegare direttamente la fonte ufficiale [Open Data Storici INAIL – Infortuni sul lavoro](https://dati.inail.it/portale/it/gli-open-data-inail/dati-storici/infortuni-sul-lavoro.html?page=1).

---

## Anteprima della Dashboard

### 1. Panoramica, KPI Dinamici & Tendenze (Regressione Lineare OLS)
Vista d'insieme con **7 filtri in cross-filtering istantaneo**, 8 preset tematici rapidi, 6 KPI dinamici (inclusa *Durata Media Assenza* in evidenza), banner di *Insight automatici*, serie storica 2020–2024 con **retta di tendenza OLS** ed evoluzione dei tassi strutturali (*Quota Estero %* e *Menomazione Permanente %*).

![Panoramica e Tendenze INAIL](docs/screenshots/01_panoramica_tendenze.png)

### 2. Correlazioni Inter-Settoriali & Heatmap Pearson *r* (5×5)
Scatter/Bubble Plot interattivo tra comparti ATECO 2-digit con scelta libera degli assi X/Y, calcolo live del **coefficiente di correlazione di Pearson (*r*)**, varianza spiegata (**R²**), pendenza della retta OLS, quadrante outlier ad alto rischio e **Matrice Heatmap 5×5 cliccabile**.

![Correlazioni Statistiche e Heatmap Pearson](docs/screenshots/02_correlazioni_statistiche.png)

### 3. Matrice 13 Temi di Messa in Sicurezza & Grandi Gruppi Tariffari
Correlazione dinamica tra i **13 ambiti tecnici di adeguamento industriale** (fuori sagoma, etichettatura CLP-GHS, scale a pioli >5 m, piani antiscivolo R13, coperture/fotovoltaico, parapetti, dispersione termica, LOTO, cartellonistica ISO 7010, rumore, fuoriuscite fluidi/ATEX, sversamenti Seveso III, reti fognarie) e i microdati INAIL filtrati, con filtro rapido 1-click su ciascun tema.

![Matrice 13 Ambiti Tecnici di Messa in Sicurezza](docs/screenshots/03_matrice_13_ambiti_sicurezza.png)

### 4. Malattie Professionali · Focus Tema 10 (Rumore & Ipoacusia ICD-10 `H83.3`)
Scheda dedicata ai **321.703 microdati INAIL Malattie Professionali** (2020–2024) + polso congiunturale ottobre 2026, con isolamento dell'**ipoacusia / trauma acustico da rumore (`H83.3` / Agente Causale Rumore)**, confronto tra i 7 gruppi ICD-10, ripartizione per settore produttivo e regione, ed esportazione CSV dedicata.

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
| **Periodo (Anno)** | Multi-selezione `2020–2024` + scorciatoia `Solo 2023–24` | Separazione effetti pandemici 2020–2022 dalla baseline strutturale 2023–2024 |
| **Codici ATECO** | Multi-select ricercabile su 27 comparti + macro-sezioni | Drill-down su singoli codici 2-digit (`F 41–43`, `C 10–33`, `D 35`, `E 36–39`, `B`, `H 52`) |
| **Fascia d'età** | `<25`, `25–34`, `35–44`, `45–54`, `55–64`, `65+` + `Solo Over 45` | Evidenzia il moltiplicatore di gravità e durata assenza legato all'invecchiamento |
| **Tipologia · Modalità** | `Luogo di lavoro (no mezzo)`, `Con mezzo`, `In itinere` | Esclude gli incidenti stradali per isolare i rischi di stabilimento/impianto |
| **Tipologia · Esito** | `Accertati`, `Denunce`, `Permanenti`, `Rendite ≥16%`, `Mortali`, `Giornate` | Cambio istantaneo della metrica su tutti i grafici e classifiche |
| **Nazionalità** | `Tutti`, `Nati in Italia`, `Nati all'estero` | Supporto diretto al **Tema 9 (Cartellonistica UNI EN ISO 7010)** e **Tema 2 (CLP-GHS)** |
| **Territorio** | `Tutta Italia`, 5 macro-aree o singola Regione (20 regioni) | Analisi locale per priorità operative e territoriali |
| **Deep-link & Export** | URL hash (`#overview`, `#correlations`, `#themes`, `#pulse`, `#mp`) + **Esporta CSV** | Condivisione diretta per singola scheda ed esportazione Excel-ready (UTF-8 BOM, separatore `;`) |
| **Form Osservazioni** | Modulo integrato in calce alla dashboard (`#osservazioni`) | Invio diretto a `ping.safety.eng@gmail.com` (via FormSubmit su GitHub Pages + fallback automatico `mailto:` in locale) con allegato opzionale dei filtri e KPI attivi |

---

## Utilizzo e Pubblicazione

La dashboard è interamente autocontenuta in **`index.html`** (~1,5 MB) grazie a due cubi OLAP bit-packed incorporati lato client (46.756 celle esatte per gli infortuni + 11.229 celle per le malattie professionali — tempi di ricalcolo < 5 ms su browser moderni):

1. **Uso locale immediato:** scarica il repository e apri `index.html` con un doppio click in Chrome, Edge, Firefox o Safari (nessun server o dipendenza Python/Node richiesta).
2. **Pubblicazione su GitHub Pages:** attiva **Settings → Pages → Deploy from a branch (`main` / `/root`)** per ottenere una versione web live e condivisibile.

### Struttura del Repository

```text
.
├── index.html                           # Dashboard interattiva standalone (entry point GitHub Pages)
├── dashboard_inail_sicurezza.html       # Redirect leggero verso index.html (retrocompatibilità)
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
