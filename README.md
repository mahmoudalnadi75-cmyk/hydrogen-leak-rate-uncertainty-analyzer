# Hydrogen Leak-Rate & Gaussian Error Propagation Analyzer
**Automatisierte Leckraten-Regressionsanalyse und Gaußsche Fehlerfortpflanzung für Wasserstoffsysteme**

---

## English Overview

### Engineering Problem & Industrial Relevance
In high-pressure hydrogen storage, piping, and refueling infrastructure, micro-leakages pose critical safety risks and direct economic losses. Relying solely on raw differential pressure readings without accounting for sensor tolerances, thermal effects, and statistical scatter leads to unreliable containment diagnostics.

This repository provides an automated Python data-processing and metrology engine designed to ingest raw pressure-decay time-series data (NI LabVIEW / NI USB-6001 DAQ at 100 Hz), perform linear regression analysis, compute leak rates, and quantify total measurement uncertainty using **Gaussian Error Propagation** and **Student-t statistics**.

### Core Capabilities
* **Automated Batch Processing (`Auswertung_Leckrate.py`):** Parses 15 multi-run LabVIEW CSV datasets across 3, 4, and 5 bar ($n = 5$ each), automatically detects manual valve opening ($t_{\text{open}}$), isolates a 30 s linear pressure-decay window (3001 samples after a 1 s dead time), and computes regression slopes ($\Delta p / \Delta t$).
* **Metrology & Uncertainty Engine (`Fehlerfortpflanzung.py`):** Evaluates the combined measurement uncertainty ($u_{\text{ges}}$) across pressure drop ($\Delta p$), test volume ($V_{\text{ges}}$), and time ($\Delta t$) via partial derivative sensitivity coefficients combined with the 95 % Student-t confidence interval ($f = 4$, $t = 2.776$).
* **Sensor Comparison & Visualization:** Benchmarks a gauge pressure sensor (**SICK PBT**, 0–10 bar) against a differential pressure sensor (**Würth WSEN-PDUS**, ±100 kPa) and visualizes regression fits, transient leak rates $Q(t)$, and systematic vs. statistical uncertainty budgets.

### Mathematical Formulation

**1. Leak Rate ($Q_L$)** *(assuming isothermal conditions)*:

$$
Q_L = V_{\text{ges}} \cdot \frac{\Delta p}{\Delta t}
$$

**2. Systematic Uncertainty via Gaussian Error Propagation ($u_{\text{syst}}$)** *(uncorrelated inputs)*:

$$
u_{\text{syst}} = \sqrt{\left(\frac{\partial Q_L}{\partial (\Delta p)} \cdot u_{\Delta p}\right)^2 + \left(\frac{\partial Q_L}{\partial V_{\text{ges}}} \cdot u_V\right)^2 + \left(\frac{\partial Q_L}{\partial (\Delta t)} \cdot u_{\Delta t}\right)^2}
$$

**3. Total Measurement Uncertainty ($u_{\text{ges}}$, P = 95 %)**:

$$
u_{\text{ges}} = \sqrt{u_{\text{syst}}^2 + CI_{95\%}^2}, \quad CI_{95\%} = \frac{t_{0.95;\,4} \cdot s}{\sqrt{n}}
$$

### Key Results (Test Rig: V_ges = 1.01 l, n = 5, P = 95 %)

| Operating Pressure | Würth WSEN-PDUS (Q ± u_ges) | SICK PBT (Q ± u_ges) | Dominant Error Source (Würth) |
| :--- | :--- | :--- | :--- |
| **3 bar** | 30.35 ± 1.17 mbar·l/s (3.86 %) | 30.30 ± 3.57 mbar·l/s (11.78 %) | Statistical scatter (CI 95 %) |
| **4 bar** | 38.32 ± 1.65 mbar·l/s (4.31 %) | 38.17 ± 3.70 mbar·l/s (9.69 %) | Statistical scatter (CI 95 %) |
| **5 bar** | 46.11 ± 1.79 mbar·l/s (3.88 %) | 45.91 ± 3.80 mbar·l/s (8.28 %) | Statistical scatter (CI 95 %) |

* **Linearity over operating pressure:** `Q(p) = 8.37 · p + 4.93 mbar·l/s` (`R² = 0.9997`), confirming choked orifice flow.
* **Sensor comparison:** Mean leak rates agree within `< 0.42 %`, while the differential sensor (Würth) is systematically **11.8× to 14.7× more accurate** than the gauge sensor (SICK).
* **Baseline integrity:** A 300 s pressure-hold test confirmed inherent rig leakage of `< 0.01 %` relative to the test orifice.

### Visualizations

**Uncertainty Budget Comparison (Systematic vs. Statistical)**
![Uncertainty Budget Comparison](Grafik4_Unsicherheitsvergleich.png)

**Differential Pressure Decay & 30 s Linear Regression Window (5 bar)**
![Differential Pressure Decay and Linear Regression](Grafik1_Differenzdruck_Regression.png)

**Mean Leak Rate vs. Operating Pressure (Würth vs. SICK)**
![Leak Rate vs Operating Pressure](Grafik2_Leckrate_Arbeitsdruck.png)

**Time-Resolved Instantaneous Leak Rate Q(t)**
![Time-Resolved Leak Rate](Grafik3_Leckrate_Zeitverlauf.png)

### Repository Structure
* `Auswertung_Leckrate.py` — Automated valve-opening detection, batch linear regression & leak-rate calculation
* `Fehlerfortpflanzung.py` — Gaussian error propagation & Student-t uncertainty budget module
* `Grafik1_Differenzdruck_Regression.png` — Differential pressure curve and linear fit (5 bar example)
* `Grafik2_Leckrate_Arbeitsdruck.png` — Leak rate vs. operating pressure comparison
* `Grafik3_Leckrate_Zeitverlauf.png` — Transient leak-rate profile $Q(t)$ across pressure levels
* `Grafik4_Unsicherheitsvergleich.png` — Systematic vs. statistical uncertainty budget comparison
* `README.md` — Technical documentation (EN / DE)

---

## Deutsche Projektübersicht

### Ingenieurwissenschaftliche Problemstellung
In Hochdruck-Wasserstoffspeichern, Rohrleitungssystemen und Betankungsanlagen stellen Mikroleckagen ein erhebliches Sicherheitsrisiko sowie direkte wirtschaftliche Verluste dar. Eine reine Auswertung von Differenzdruckdaten ohne Berücksichtigung von Sensortoleranzen und statistischer Regressionsstreuung führt zu unzuverlässigen Diagnosen.

Dieses Repository beinhaltet eine automatisierte Python-Auswertungs- und Messtechnik-Engine zur Verarbeitung von Druckabfall-Zeitreihen (NI LabVIEW / NI USB-6001, 100 Hz), zur Durchführung linearer Regressionsanalysen sowie zur Quantifizierung der Messunsicherheit mittels Gaußscher Fehlerfortpflanzung und Student-t-Verteilung.

### Kernfunktionen
* **Automatisierte Stapelverarbeitung (`Auswertung_Leckrate.py`):** Verarbeitet 15 Messreihen (3, 4 und 5 bar), erkennt den Ventilöffnungszeitpunkt automatisch und bestimmt die Druckabfallrate ($\Delta p / \Delta t$) mittels linearer Regression im 30-s-Auswertefenster (3001 Messpunkte, 1 s Totzeit).
* **Messtechnik & Unsicherheitsanalyse (`Fehlerfortpflanzung.py`):** Berechnet die kombinierte Gesamtunsicherheit ($u_{\text{ges}}$) über Druckabfall, Prüfvolumen und Messdauer anhand partieller Ableitungen sowie des 95-%-Vertrauensbereichs ($f = 4$, $t = 2{,}776$).
* **Bewertung für Wasserstoffsysteme:** Zeigt die messtechnische Überlegenheit des Differenzdrucksensors (Würth WSEN-PDUS) gegenüber dem Relativdrucksensor (SICK PBT) und ordnet das Luft-Druckabfallverfahren als wirtschaftliche Grobleck-Vorprüfung vor der Feinlecksuche (Formiergas / Helium-Massenspektrometrie) ein.

---

## Tech Stack & Author
* **Languages & Libraries:** Python 3.10+, NumPy, Pandas, SciPy, Matplotlib
* **Author:** Mahmoud Alnadi — Hydrogen Technology Engineering (GJU / THWS)
