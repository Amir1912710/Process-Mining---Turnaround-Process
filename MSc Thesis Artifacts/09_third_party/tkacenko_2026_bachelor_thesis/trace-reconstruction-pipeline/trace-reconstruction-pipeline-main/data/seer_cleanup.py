import pandas as pd


def split_events_to_lifecycle(file_path, output_path, is_csv=False):
    print("Lese Daten ein...")
    if is_csv:
        df = pd.read_csv(file_path, sep=';')
    else:
        df = pd.read_excel(file_path)

    # 1. Datum explizit im Format Tag.Monat.Jahr Stunde:Minute:Sekunde einlesen
    df['timestamp'] = pd.to_datetime(df['timestamp'], format='%d.%m.%Y %H:%M:%S')

    # 2. START-Events vorbereiten (Duration bleibt unangetastet)
    df_start = df.copy()
    df_start['event_name'] = df_start['event_name'].astype(str) + '_START'

    # 3. END-Events vorbereiten
    df_end = df.copy()
    df_end['event_name'] = df_end['event_name'].astype(str) + '_END'

    # End-Timestamp berechnen (Fehlerhafte Duration-Werte werden als 0 gewertet)
    duration_numeric = pd.to_numeric(df_end['Duration'], errors='coerce').fillna(0)
    df_end['timestamp'] = df_end['timestamp'] + pd.to_timedelta(duration_numeric, unit='m')

    # 4. Zusammenführen
    print("Führe START- und END-Events zusammen...")
    df_final = pd.concat([df_start, df_end], ignore_index=True)

    # 5. Rein chronologisch sortieren (verhindert das 1, 10, 11 Problem)
    print("Sortiere Event Log rein chronologisch...")
    df_final = df_final.sort_values(by=['timestamp']).reset_index(drop=True)

    # 6. Daten speichern
    print(f"Speichere transformierte Daten unter: {output_path}")
    if output_path.endswith('.csv'):
        # Für CSV wieder exakt in das ursprüngliche Text-Format umwandeln
        df_final['timestamp'] = df_final['timestamp'].dt.strftime('%d.%m.%Y %H:%M:%S')
        df_final.to_csv(output_path, index=False, sep=';')
    else:
        # Für Excel als echtes Datum speichern und das Anzeigeformat erzwingen
        with pd.ExcelWriter(output_path, engine='openpyxl', datetime_format='DD.MM.YYYY HH:MM:SS') as writer:
            df_final.to_excel(writer, index=False)

    print("Fertig!")


# --- Ausführung ---
INPUT_FILE = 'data/seer_val_clean.xlsx'
OUTPUT_FILE = 'data/seer_clean_new.xlsx'

split_events_to_lifecycle(INPUT_FILE, OUTPUT_FILE, is_csv=False)