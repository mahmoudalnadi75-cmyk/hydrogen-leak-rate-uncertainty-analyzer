import os
import numpy as np
import pandas as pd

# Arbeitsverzeichnis auf den Ordner des Skripts setzen
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Einzelergebnisse aus dem vorherigen Auswerteskript laden
if not os.path.exists("Ergebnisse_Einzelmessungen.csv"):
    print("FEHLER: Bitte zuerst Auswertung_Leckrate.py ausführen, damit Ergebnisse_Einzelmessungen.csv existiert!")
    exit()

df = pd.read_csv("Ergebnisse_Einzelmessungen.csv", sep=';')

# 1. System- und Sensorparameter aus den Datenblättern
V_ges = 1.01          # Gesamtvolumen [l]
u_V = 0.005           # Geschätzte Unsicherheit des Verrohrungsvolumens [l]
dt = 30.0             # Auswertezeitfenster [s]
u_dt = 30.0 * 100e-6  # Zeitunsicherheit NI USB-6001 (100 ppm) [s]

# Druckunsicherheiten (kombiniert aus Sensor + NI USB-6001 DAQ)
# Würth WSEN-PDUS (1 bar FSS, +-0.25% FSS = 2.5 mbar) + DAQ (0.6 mbar)
u_dp_wuerth = np.sqrt(2.5**2 + 0.6**2)   # ~ 2.57 mbar
# SICK PBT (10 bar FS, +-1.0% FS = 100 mbar) + DAQ (6.0 mbar)
u_dp_sick = np.sqrt(100.0**2 + 6.0**2)   # ~ 100.18 mbar

# Student-t-Faktor für n = 5 (f = 4 Freiheitsgrade, 95% Konfidenzniveau)
t_student = 2.776

# 2. Gaußsche Fehlerfortpflanzung für jede Druckstufe berechnen
summary_rows = []

for p_nom, group in df.groupby('P_nom [bar]'):
    n = len(group)
    
    # Mittelwerte und Standardabweichungen der Leckrate
    Q_w_mean = group['Q_Wuerth [mbar*l/s]'].mean()
    Q_w_std = group['Q_Wuerth [mbar*l/s]'].std(ddof=1)
    dp_w_mean = group['dp/dt_Wuerth [mbar/s]'].mean() * dt  # mittlerer Druckabfall in 30 s [mbar]
    
    Q_s_mean = group['Q_SICK [mbar*l/s]'].mean()
    Q_s_std = group['Q_SICK [mbar*l/s]'].std(ddof=1)
    dp_s_mean = group['dp/dt_SICK [mbar/s]'].mean() * dt
    
    # Systematische Messunsicherheit u_Q nach Gauß (Würth)
    term_dp_w = (V_ges / dt * u_dp_wuerth)**2
    term_V_w  = (dp_w_mean / dt * u_V)**2
    term_dt_w = (-dp_w_mean * V_ges / (dt**2) * u_dt)**2
    u_Q_wuerth = np.sqrt(term_dp_w + term_V_w + term_dt_w)
    
    # Systematische Messunsicherheit u_Q nach Gauß (SICK)
    term_dp_s = (V_ges / dt * u_dp_sick)**2
    term_V_s  = (dp_s_mean / dt * u_V)**2
    term_dt_s = (-dp_s_mean * V_ges / (dt**2) * u_dt)**2
    u_Q_sick = np.sqrt(term_dp_s + term_V_s + term_dt_s)
    
    # Statistischer Vertrauensbereich (95% Konfidenzintervall)
    ci_wuerth = t_student * Q_w_std / np.sqrt(n)
    ci_sick = t_student * Q_s_std / np.sqrt(n)
    
    # Gesamte kombinierte Unsicherheit (Systematisch + Statistisch)
    u_ges_wuerth = np.sqrt(u_Q_wuerth**2 + ci_wuerth**2)
    u_ges_sick = np.sqrt(u_Q_sick**2 + ci_sick**2)
    
    summary_rows.append({
        'P_nom [bar]': p_nom,
        'Q_Wuerth [mbar*l/s]': round(Q_w_mean, 2),
        'u_syst_Wuerth': round(u_Q_wuerth, 2),
        'CI_95%_Wuerth': round(ci_wuerth, 2),
        'u_ges_Wuerth': round(u_ges_wuerth, 2),
        'Q_SICK [mbar*l/s]': round(Q_s_mean, 2),
        'u_syst_SICK': round(u_Q_sick, 2),
        'CI_95%_SICK': round(ci_sick, 2),
        'u_ges_SICK': round(u_ges_sick, 2)
    })

err_df = pd.DataFrame(summary_rows)
print("\n=== FEHLERFORTPFLANZUNG & VERTRAUENSBEREICHE (95% KONFIDENZ) ===")
print(err_df.to_string(index=False))

# Kleinste theoretisch bestimmbare Leckrate (Auflösung 1 mbar über 180 s)
Q_min = (1.0 * V_ges) / 180.0
print(f"\nKleinste theoretisch bestimmbare Leckrate Q_min (bei 1 mbar / 180 s): {Q_min:.4f} mbar*l/s")

err_df.to_csv("Ergebnisse_Fehlerfortpflanzung.csv", index=False, sep=';')
print("\nERFOLG: Datei 'Ergebnisse_Fehlerfortpflanzung.csv' wurde gespeichert!")