# Hydrogen Leak-Rate & Gaussian Error Propagation Analyzer
### Automatisierte Leckraten-Regressionsanalyse und Gaußsche Fehlerfortpflanzung für Hochdruck-Wasserstoffsysteme

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)
![Domain](https://img.shields.io/badge/Domain-Hydrogen%20Metrology%20%26%20Safety-00a86b?style=flat-square)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange?style=flat-square)

---

## English Overview

### Engineering Problem & Industrial Relevance
In high-pressure hydrogen storage, piping, and refueling infrastructure, micro-leakages pose critical safety risks and direct economic losses. Relying solely on raw differential pressure readings without accounting for sensor tolerances, thermal drift, and regression variance leads to unreliable containment diagnostics.

This repository provides an automated Python data-processing and metrology engine designed to ingest raw pressure-decay time-series data (e.g., from **NI LabVIEW** DAQ systems), perform linear regression analysis, compute leak rates, and quantify total measurement uncertainty using **Gaussian Error Propagation**.

### Core Capabilities
* **Automated Batch Processing (`Auswertung_Leckrate.py`):** Parses multi-run time-series CSV datasets across varying operating pressures, isolates steady-state pressure-decay regimes, and computes linear regression slopes ($\frac{\Delta p}{\Delta t}$) with coefficient of determination ($R^2$) validation.
* **Metrology & Uncertainty Engine (`Fehlerfortpflanzung.py`):** Evaluates combined standard uncertainty ($u_c$) across dependent physical variables (differential pressure, system volume, gas temperature, and time) via partial derivative sensitivity coefficients.
* **Industrial Diagnostics:** Translates raw sensor fluctuations into actionable containment integrity metrics and automated visualization outputs.

### Mathematical Formulation

1. **Leak Rate ($Q_L$):**
   $$Q_L = V \cdot \frac{\Delta p}{\Delta t}$$

2. **Gaussian Error Propagation ($u_c(y)$):**
   For a target function $y = f(x_1, x_2, \dots, x_n)$ with uncorrelated input uncertainties $u(x_i)$:
   $$u_c(y) = \sqrt{\sum_{i=1}^{n} \left( \frac{\partial f}{\partial x_i} \cdot u(x_i) \right)^2}$$

### Repository Structure
* `Auswertung_Leckrate.py` — Batch regression engine & leak-rate calculation
* `Fehlerfortpflanzung.py` — Gaussian uncertainty & sensitivity analysis module
* `README.md` — Technical documentation (EN / DE)

---

## Deutsche Projektübersicht

### Ingenieurwissenschaftliche Problemstellung
In Hochdruck-Wasserstoffspeichern, Rohrleitungssystemen und Betankungsanlagen stellen Mikroleckagen ein erhebliches Sicherheitsrisiko sowie direkte wirtschaftliche Verluste dar. Eine reine Auswertung von Differenzdruckdaten ohne Berücksichtigung von Sensortoleranzen und statistischer Regressionsstreuung führt zu unzuverlässigen Diagnosen.

Dieses Repository beinhaltet eine automatisierte Python-Auswertungs- und Messtechnik-Engine zur Verarbeitung von Druckabfall-Zeitreihen (z. B. aus **NI LabVIEW**-Messdatenerfassungssystemen), zur Durchführung linearer Regressionsanalysen sowie zur Quantifizierung der Messunsicherheit mittels **Gaußscher Fehlerfortpflanzung**.

### Kernfunktionen
* **Automatisierte Stapelverarbeitung (`Auswertung_Leckrate.py`):** Verarbeitet Messreihen über verschiedene Betriebsdrücke hinweg, bestimmt die Druckabfallrate ($\frac{\Delta p}{\Delta t}$) mittels linearer Regression und validiert die Güte der Anpassung ($R^2$).
* **Messtechnik & Unsicherheitsanalyse (`Fehlerfortpflanzung.py`):** Berechnet die kombinierte Standardmessunsicherheit ($u_c$) über alle relevanten Prozessgrößen (Differenzdruck, Prüfvolumen, Gastemperatur und Messdauer) anhand partieller Ableitungen (Sensitivitätskoeffizienten).
* **Systemdiagnose:** Überführt rohe Sensordaten in belastbare Kennzahlen zur Dichtheitsbewertung (Dichtheitsprüfung).

---

## Tech Stack & Author
* **Languages & Libraries:** Python 3.10+, `NumPy`, `Pandas`, `SciPy`, `Matplotlib`
* **Author:** Mahmoud Alnadi — Hydrogen Technology Engineering (GJU / THWS)
