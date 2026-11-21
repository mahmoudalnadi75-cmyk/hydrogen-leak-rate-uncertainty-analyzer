import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Arbeitsverzeichnis automatisch auf den Ordner des Skripts setzen
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Formatierung für wissenschaftliche Grafiken (ohne Rot-Töne gemäß Vorgabe)
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#333333'
plt.rcParams['axes.linewidth'] = 0.8

# 1. Ausgewählte 15 Messdateien (je 5 Versuche pro Druckstufe)
files_5bar = [
    "Messung_20261111_114849_JOR.csv",
    "Messung_20261111_122203_JOR.csv",
    "Messung_20261111_123439_JOR.csv",
    "Messung_20261111_124924_JOR.csv",
    "Messung_20261111_125951_JOR.csv"
]

files_4bar = [
    "Messung_20261118_104018_JOR.csv",
    "Messung_20261118_105741_JOR.csv",
    "Messung_20261111_120902_JOR.csv",
    "Messung_20261111_131043_JOR.csv",
    "Messung_20261111_132005_JOR.csv"
]

files_3bar = [
    "Messung_20261118_111641_JOR.csv",
    "Messung_20261118_112357_JOR.csv",
    "Messung_20261118_113031_JOR.csv",
    "Messung_20261111_133823_JOR.csv",
    "Messung_20261111_134339_JOR.csv"
]

all_selected = [(5, f) for f in files_5bar] + [(4, f) for f in files_4bar] + [(3, f) for f in files_3bar]
V_ges = 1.01  # Gesamtvolumen des Prüfkreises in Litern (1,00 l Behälter + 0,01 l Verrohrung)

def load_labview_csv(filepath):
    """Liest LabVIEW-CSV-Dateien unabhängig von Kodierung und Trennzeichen."""
    for enc in ['utf-8', 'latin1', 'cp1252']:
        try:
            df = pd.read_csv(filepath, skiprows=[1], sep=None, engine='python', encoding=enc)
            df.columns = [c.strip() for c in df.columns]
            for col in df.columns:
                df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', '.'), errors='coerce')
            return df.dropna().reset_index(drop=True)
        except Exception:
            continue
    raise ValueError(f"Datei konnte nicht gelesen werden: {filepath}")

results = []

# 2. Auswertung aller 15 Dateien mittels linearer Regression
for p_nom, fname in all_selected:
    if not os.path.exists(fname):
        print(f"WARNUNG: Datei nicht gefunden -> {fname}")
        continue

    df = load_labview_csv(fname)

    # Zeitpunkt der Ventilöffnung detektieren (Abweichung von Kanal 2 > 0,02 bar)
    k2_0 = df['Kanal 2'].iloc[0]
    t_open = df[np.abs(df['Kanal 2'] - k2_0) > 0.02]['Zeit'].iloc[0]

    # Lineares Auswertefenster: 30 Sekunden ab (t_open + 1 s) zur Vermeidung von Setzverhalten
    win = df[(df['Zeit'] >= t_open + 1.0) & (df['Zeit'] <= t_open + 31.0)]
    t_arr = win['Zeit'].values
    dp_wuerth = win['Kanal 2'].values
    p_sick = win['Kanal 1'].values

    # Lineare Regression (Steigung dp/dt in bar/s)
    slope_w, _ = np.polyfit(t_arr, dp_wuerth, 1)
    slope_s, _ = np.polyfit(t_arr, p_sick, 1)

    # Leckrate Q in mbar*l/s berechnen
    Q_wuerth = abs(slope_w) * 1000.0 * V_ges
    Q_sick = abs(slope_s) * 1000.0 * V_ges
    p_start_win = win['Kanal 1'].iloc[0]

    results.append({
        'P_nom [bar]': p_nom,
        'Datei': fname,
        'P_start [bar]': round(p_start_win, 3),
        'dp/dt_Wuerth [mbar/s]': round(abs(slope_w) * 1000, 3),
        'Q_Wuerth [mbar*l/s]': round(Q_wuerth, 2),
        'dp/dt_SICK [mbar/s]': round(abs(slope_s) * 1000, 3),
        'Q_SICK [mbar*l/s]': round(Q_sick, 2)
    })

if len(results) == 0:
    print("FEHLER: Keine CSV-Dateien im Ordner gefunden. Bitte Skript in denselben Ordner wie die CSV-Dateien legen!")
    exit()

res_df = pd.DataFrame(results)
print("\n=== 1. EINZELERGEBNISSE ALLER MESSUNGEN ===")
print(res_df.to_string(index=False))

# Statistische Zusammenfassung (Mittelwert und Standardabweichung)
summary = res_df.groupby('P_nom [bar]').agg(
    n=('Datei', 'count'),
    P_mean=('P_start [bar]', 'mean'),
    Q_Wuerth_mean=('Q_Wuerth [mbar*l/s]', 'mean'),
    Q_Wuerth_std=('Q_Wuerth [mbar*l/s]', 'std'),
    Q_SICK_mean=('Q_SICK [mbar*l/s]', 'mean'),
    Q_SICK_std=('Q_SICK [mbar*l/s]', 'std')
).round(3)

print("\n=== 2. STATISTISCHE ZUSAMMENFASSUNG (MITTELWERT & STANDARDABWEICHUNG) ===")
print(summary.to_string())

# Ergebnisse als Excel/CSV-Tabelle speichern
res_df.to_csv("Ergebnisse_Einzelmessungen.csv", index=False, sep=';')

# ---------------------------------------------------------
# 3. Grafik 1: Zeitlicher Verlauf & Lineare Regression (5 bar Beispiel)
# ---------------------------------------------------------
ex_file = "Messung_20261111_122203_JOR.csv"
if os.path.exists(ex_file):
    df_ex = load_labview_csv(ex_file)
    k2_0_ex = df_ex['Kanal 2'].iloc[0]
    t_open_ex = df_ex[np.abs(df_ex['Kanal 2'] - k2_0_ex) > 0.02]['Zeit'].iloc[0]
    win_ex = df_ex[(df_ex['Zeit'] >= t_open_ex + 1.0) & (df_ex['Zeit'] <= t_open_ex + 31.0)]
    m, b = np.polyfit(win_ex['Zeit'], win_ex['Kanal 2'], 1)

    fig, ax = plt.subplots(figsize=(9, 5), dpi=300)
    ax.plot(df_ex['Zeit'], df_ex['Kanal 2'], color='#1f77b4', linewidth=1.8,
            label='Differenzdruck $\\Delta p$ (Würth WSEN-PDUS)')
    ax.axvspan(t_open_ex + 1.0, t_open_ex + 31.0, color='#2ca02c', alpha=0.15,
               label='Auswertefenster (30 s linearer Bereich)')
    t_fit = np.linspace(t_open_ex + 1.0, t_open_ex + 31.0, 100)
    ax.plot(t_fit, m * t_fit + b, color='#004c6d', linestyle='--', linewidth=2.2,
            label=f'Lineare Regression ($dp/dt = {m*1000:.2f}$ mbar/s)')

    ax.set_title('Zeitlicher Verlauf des Differenzdrucks und lineare Regression (5 bar Beispiel)', fontsize=11, fontweight='bold')
    ax.set_xlabel('Zeit $t$ [s]', fontsize=10)
    ax.set_ylabel('Differenzdruck $\\Delta p$ [bar]', fontsize=10)
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.legend(loc='lower right', frameon=True, fontsize=9)
    plt.tight_layout()
    plt.savefig('Grafik1_Differenzdruck_Regression.png', dpi=300)
    plt.close()

# ---------------------------------------------------------
# 4. Grafik 2: Leckrate Q in Abhängigkeit vom Arbeitsdruck p
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5), dpi=300)
p_vals = summary['P_mean'].values
q_w = summary['Q_Wuerth_mean'].values
std_w = summary['Q_Wuerth_std'].values
q_s = summary['Q_SICK_mean'].values
std_s = summary['Q_SICK_std'].values

ax.errorbar(p_vals - 0.02, q_w, yerr=std_w, fmt='o-', color='#005b96', ecolor='#005b96',
            elinewidth=1.5, capsize=5, linewidth=2, markersize=7,
            label='Differenzdrucksensor (Würth, Kanal 2)')
ax.errorbar(p_vals + 0.02, q_s, yerr=std_s, fmt='s--', color='#2e8b57', ecolor='#2e8b57',
            elinewidth=1.5, capsize=5, linewidth=2, markersize=6,
            label='Relativdrucksensor (SICK, Kanal 1)')

m_q, b_q = np.polyfit(p_vals, q_w, 1)
p_line = np.linspace(2.8, 5.2, 100)
ax.plot(p_line, m_q * p_line + b_q, color='#7f8c8d', linestyle=':', linewidth=1.5,
        label=f'Linearer Trend (Würth): $Q(p) = {m_q:.2f}\\cdot p + {b_q:.2f}$')

ax.set_title('Leckrate $Q$ in Abhängigkeit vom Arbeitsdruck $p$ (Mittelwerte $n=5$)', fontsize=11, fontweight='bold')
ax.set_xlabel('Mittlerer Arbeitsdruck $p$ [bar]', fontsize=10)
ax.set_ylabel('Leckrate $Q$ [mbar·l/s]', fontsize=10)
ax.set_xlim(2.7, 5.3)
ax.set_ylim(25, 52)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(loc='upper left', frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig('Grafik2_Leckrate_Arbeitsdruck.png', dpi=300)
plt.close()

# ---------------------------------------------------------
# 5. Grafik 3: Langzeitmessung (300 s) für die kritische Stellungnahme
# ---------------------------------------------------------
long_file = "Messung_20261111_113452_JOR.csv"
if os.path.exists(long_file):
    df_300 = load_labview_csv(long_file)
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=300)
    ax.plot(df_300['Zeit'], df_300['Kanal 1'], color='#005b96', linewidth=1.8,
            label='Tankdruck Kreis 2 (SICK, Kanal 1)')
    ax.plot(df_300['Zeit'], df_300['Kanal 2'], color='#d95f02', linewidth=1.8, linestyle='--',
            label='Differenzdruck $\\Delta p$ (Würth, Kanal 2)')
    ax.axvline(228.5, color='#555555', linestyle=':', linewidth=1.5,
               label='Nahezu vollständige Entleerung ($t \\approx 228{,}5$ s)')

    ax.set_title('Langzeitmessung (300 s bei 5 bar): Exponentieller Druckabfall und Sättigung', fontsize=11, fontweight='bold')
    ax.set_xlabel('Zeit $t$ [s]', fontsize=10)
    ax.set_ylabel('Druck [bar]', fontsize=10)
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.legend(loc='center right', frameon=True, fontsize=9)
    plt.tight_layout()
    plt.savefig('Grafik3_Langzeitmessung_300s.png', dpi=300)
    plt.close()

print("\nERFOLG: Alle Tabellen und Grafiken (Grafik1, Grafik2, Grafik3) wurden erfolgreich gespeichert!")