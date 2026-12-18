# Hydrogen Leak-Rate & Gaussian Error Propagation Analyzer
**Automatisierte Leckraten-Regressionsanalyse und Gaußsche Fehlerfortpflanzung für Wasserstoffsysteme**

---

## English Overview

### Engineering Problem & Industrial Relevance
In high-pressure hydrogen storage, piping, and refueling infrastructure, micro-leakages pose critical safety risks and direct economic losses. Relying solely on raw differential pressure readings without accounting for sensor tolerances, thermal effects, and statistical scatter leads to unreliable containment diagnostics.

This repository provides an automated Python data-processing and metrology engine designed to ingest raw pressure-decay time-series data (from NI LabVIEW / NI USB-6001 DAQ systems at 100 Hz), perform linear regression analysis, compute leak rates, and quantify total measurement uncertainty using **Gaussian Error Propagation** and **Student-t statistics**.

### Core Capabilities
* **Automated Batch Processing (`Auswertung_Leckrate.py`):** Parses 15 multi-run LabVIEW CSV datasets (3, 4, and 5 bar, $n = 5$ each), detects manual valve opening ($t_{\text{open}}$), isolates a 30 s linear pressure-decay window (3001 samples, 1 s dead time), and computes regression slopes ($\Delta p / \Delta t$).
* **Metrology & Uncertainty Engine (`Fehlerfortpflanzung.py`):** Evaluates combined standard uncertainty ($u_{\text{ges}}$) across pressure drop ($\Delta p$), test volume ($V$), and time ($\Delta t$) via partial derivative sensitivity coefficients combined with the 95 % Student-t confidence interval ($f = 4, t = 2.776$).
* **Transient & Budget Visualization (`Leckrate_Zeitverlauf.py`, `Unsicherheitsvergleich_Grafik.py`):** Computes time-resolved leak rates $Q(t)$ and plots systematic vs. statistical uncertainty budgets for sensor comparison.

### Mathematical Formulation
1. **Leak Rate ($Q_L$)** (assuming isothermal conditions):
   $$Q_L = V \cdot \frac{\Delta p}{\Delta t}$$

2. **Gaussian Error Propagation ($u_{\text{syst}}$)** for uncorrelated input uncertainties $u(x_i)$:
   $$u_{\text{syst}} = \sqrt{\left(\frac{\partial Q_L}{\partial (\Delta p)} \cdot u_{\Delta p}\right)^2 + \left(\frac{\partial Q_L}{\partial V} \cdot u_V\right)^2 + \left(\frac{\partial Q_L}{\partial (\Delta t)} \cdot u_{\Delta t}\right)^2}$$

3. **Total Measurement Uncertainty ($u_{\text{ges}}$, $P = 95\%$):**
   $$u_{\text{ges}} = \sqrt{u_{\text{syst}}^2 + CI_{95\%}^2}, \quad CI_{95\%} = \frac{t_{0.95;\,4} \cdot s}{\sqrt{n}}$$

### Key Results (Test Rig: $V_{\text{ges}} = 1.01\text{ l}$, $n = 5$, $P = 95\%$)
| Operating Pressure | Würth WSEN-PDUS (`Q ± u_ges`) | SICK PBT (`Q ± u_ges`) | Dominant Error Source (Würth) |
| :--- | :--- | :--- | :--- |
| **3 bar** | 30.35 ± 1.17 mbar·l/s (3.86 %) | 30.30 ± 3.57 mbar·l/s (11.78 %) | Statistical scatter ($CI_{95\%}$) |
| **4 bar** | 38.32 ± 1.65 mbar·l/s (4.31 %) | 38.17 ± 3.70 mbar·l/s (9.69 %) | Statistical scatter ($CI_{95\%}$) |
| **5 bar** | 46.11 ± 1.79 mbar·l/s (3.88 %) | 45.91 ± 3.80 mbar·l/s (8.28 %) | Statistical scatter ($CI_{95\%}$) |

*Linearity over operating pressure: $Q(p) = 8.37 \cdot p + 4.93\text{ mbar}\cdot\text{l/s}$ ($R^2 = 0.9997$).*  
*Sensor insight: Systematically, the differential pressure sensor (Würth) is **11.8× to 14.7× more accurate** than the gauge sensor (SICK).*

### Repository Structure
* `Auswertung_Leckrate.py` — Batch regression engine & leak-rate calculation
* `Fehlerfortpflanzung.py` — Gaussian uncertainty & Student-t analysis module
* `Leckrate_Zeitverlauf.py` — Time-resolved leak rate $Q(t)$ analysis
* `Unsicherheitsvergleich_Grafik.py` — Uncertainty budget visualization
* `README.md` — Technical documentation (EN / DE)

---

## Deutsche Projektübersicht

### Ingenieurwissenschaftliche Problemstellung
In Hochdruck-Wasserstoffspeichern, Rohrleitungssystemen und Betankungsanlagen stellen Mikroleckagen ein erhebliches Sicherheitsrisiko sowie direkte wirtschaftliche Verluste dar. Eine reine Auswertung von Differenzdruckdaten ohne Berücksichtigung von Sensortoleranzen und statistischer Regressionsstreuung führt zu unzuverlässigen Diagnosen.

Dieses Repository beinhaltet eine automatisierte Python-Auswertungs- und Messtechnik-Engine zur Verarbeitung von Druckabfall-Zeitreihen (NI LabVIEW / NI USB-6001, 100 Hz), zur Durchführung linearer Regressionsanalysen sowie zur Quantifizierung der Messunsicherheit mittels Gaußscher Fehlerfortpflanzung und Student-t-Verteilung.

### Kernfunktionen
* **Automatisierte Stapelverarbeitung (`Auswertung_Leckrate.py`):** Verarbeitet 15 Messreihen (3, 4 und 5 bar), erkennt den Ventilöffnungszeitpunkt automatisch und bestimmt die Druckabfallrate ($\Delta p / \Delta t$) mittels linearer Regression im 30-s-Fenster.
* **Messtechnik & Unsicherheitsanalyse (`Fehlerfortpflanzung.py`):** Berechnet die kombinierte Standardmessunsicherheit ($u_{\text{ges}}$) über Druckabfall, Prüfvolumen und Messdauer anhand partieller Ableitungen (Sensitivitätskoeffizienten) sowie dem 95-%-Vertrauensbereich ($f = 4, t = 2,776$).
* **Systemdiagnose & Visualisierung (`Leckrate_Zeitverlauf.py`, `Unsicherheitsvergleich_Grafik.py`):** Überführt rohe Sensordaten in belastbare Kennzahlen zur Dichtheitsbewertung und vergleicht systematische gegen statistische Unsicherheitsanteile.

---

## Tech Stack & Author
* **Languages & Libraries:** Python 3.10+, NumPy, Pandas, SciPy, Matplotlib
* **Author:** Mahmoud Alnadi — Hydrogen Technology Engineering (GJU / THWS)
