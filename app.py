import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Globale Temperaturanomalie", layout="wide")

st.title("🌍 Globale Temperaturanomalie Analyse")
st.markdown("""
Diese App visualisiert die globalen Temperaturanomalien basierend auf den Daten von **Berkeley Earth** (Land & Ozean).
Verwende den Slider in der Seitenleiste, um die Fenstergröße des gleitenden Durchschnitts anzupassen.
""")

# Daten laden mit Caching, damit die App schnell läuft
@st.cache_data
def load_data():
    url = "https://storage.googleapis.com/berkeley-earth-temperature/Global/Land_and_Ocean_complete.txt"
    df = pd.read_csv(url, comment='%', sep=r'\s+', header=None)
    df_cleaned = df.iloc[:, [0, 1, 2]].copy()
    df_cleaned.columns = ['Jahr', 'Monat', 'Temperaturanomalie']
    # Den Durchschnitt pro Jahr berechnen
    yearly_anomaly = df_cleaned.groupby('Jahr')['Temperaturanomalie'].mean().reset_index()
    return yearly_anomaly

try:
    with st.spinner("Daten werden geladen..."):
        yearly_anomaly = load_data()
    st.success("Daten erfolgreich geladen!")
except Exception as e:
    st.error(f"Fehler beim Laden der Daten: {e}")
    st.stop()

# Seitenleiste für Interaktionen
st.sidebar.header("⚙️ Einstellungen")
fenster_groesse = st.sidebar.slider(
    "Fenster für gleitenden Durchschnitt (Jahre)",
    min_value=1,
    max_value=30,
    value=5,
    step=1
)

# Daten berechnen
plot_df = yearly_anomaly.copy()
plot_df['Gleitender_Schnitt'] = plot_df['Temperaturanomalie'].rolling(window=fenster_groesse, min_periods=1).mean()

# Matplotlib Plot erstellen
fig, ax = plt.subplots(figsize=(12, 6))

# Null-Grad-Referenzlinie hinzufügen
ax.axhline(0, color='gray', linestyle='--', linewidth=1.5, alpha=0.8, label='0 °C Referenzlinie')

# Jährliche Anomalie plotten
sns.lineplot(data=plot_df, x='Jahr', y='Temperaturanomalie', color='red', alpha=0.3, label='Jährliche Anomalie', ax=ax)

# Gleitenden Durchschnitt plotten
sns.lineplot(data=plot_df, x='Jahr', y='Gleitender_Schnitt', color='blue', linewidth=2.5,
             label=f'{fenster_groesse}-Jahres-Schnitt (gleitend)', ax=ax)

# Layout anpassen
ax.set_title(f'Globale Temperaturanomalie mit {fenster_groesse}-Jahres-Mittelwert', fontsize=14, fontweight='bold')
ax.set_xlabel('Jahr', fontsize=12)
ax.set_ylabel('Temperaturanomalie (°C)', fontsize=12)
ax.grid(True, linestyle='--', alpha=0.5)
ax.legend(fontsize=10)
plt.tight_layout()

# In Streamlit anzeigen
st.pyplot(fig)

# Optionale Daten-Tabelle unter dem Diagramm
if st.checkbox("Rohdaten anzeigen"):
    st.subheader("Jährliche Werte & gleitender Durchschnitt")
    st.dataframe(plot_df.style.format({"Temperaturanomalie": "{:.3f}°C", "Gleitender_Schnitt": "{:.3f}°C"}))
