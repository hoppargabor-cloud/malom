
import streamlit as st
import sqlite3
import pandas as pd
import os
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Tápiógyörgye Király Malom Master PRO",
    page_icon="🌾",
    layout="wide"
)

DATA_DIR = "data"
LABOR_SEED_CSV = os.path.join(DATA_DIR, "labor_mentes.csv")
KESZLET_SEED_CSV = os.path.join(DATA_DIR, "keszlet_mentes.csv")
BESZ_SEED_CSV = os.path.join(DATA_DIR, "beszallitas_mentes.csv")

# Nyomtatáskor a bizonylat vagy a címke tiszta nyomtatása
st.html("""
<style>
@media print {
    [data-testid="stSidebar"], header, footer, .stButton, .stSelectbox, .stDateInput, .stNumberInput, .stTextInput, .stExpander {
        display: none !important;
    }
    body.print-cimke-mode .bizonyitvany-blokk {
        display: none !important;
    }
    body.print-biz-mode .cimke-blokk {
        display: none !important;
    }
    .bizonyitvany-blokk, .cimke-blokk {
        border: 2px solid #000000 !important;
        background-color: #ffffff !important;
        color: #000000 !important;
        page-break-inside: avoid;
    }
}
</style>
""")

TERMEKEK_LISTA = [
    "Bff-55 Rétesliszt",
    "BL-80 Kenyérliszt",
    "Graham liszt",
    "Asztali dara",
    "Teljes kiőrlésű tönköly",
    "Salvatore reale",
    "BL65 süteményliszt",
    "KRBL100",
    "KRBL220",
    "Manitoba pizzaliszt",
    "Integrale teljeskiőrlésű liszt"
]

SUTOIPARI_ERTEKCSOPORTOK = [
    "A1",
    "A2",
    "B1",
    "B2",
    "C1",
    "C2",
    "Prémium / Kiváló"
]


def ertekeld_minoseget(nedv, siker, feherje, zeleny, w_ertek):
    """Szakmai laborminősítés összegző."""
    megjegyzesek = []
    hibak = 0

    if nedv > 15.0:
        hibak += 1
        megjegyzesek.append("Magas nedvesség (>15,0%)")
    if siker > 0 and siker < 26.0:
        hibak += 1
        megjegyzesek.append("Alacsony sikér (<26,0%)")
    if feherje > 0 and feherje < 10.5:
        hibak += 1
        megjegyzesek.append("Alacsonyabb fehérje (<10,5%)")
    if zeleny > 0 and zeleny < 25.0:
        hibak += 1
        megjegyzesek.append("Alacsonyabb Zeleny index")
    if w_ertek > 0 and w_ertek < 160.0:
        hibak += 1
        megjegyzesek.append("Alacsonyabb W érték")

    if hibak == 0:
        return "MEGFELELŐ / PRÉMIUM", "Minden vizsgált paraméter a kívánatos tartományban van."
    elif hibak == 1:
        return "FELTÉTELES / ELTÉRÉSSEL", "; ".join(megjegyzesek)
    else:
        return "NEM MEGFELELŐ", "; ".join(megjegyzesek)


def megjelenit_minosegi_bizonyitvany(
    cim,
    termek,
    minta,
    lot,
    vizsgalat_datum,
    minoseget_megorzi,
    nedv,
    siker,
    feherje,
    zeleny,
    w_ertek,
    minosites,
    indoklas,
    sutoipari="",
    feltoltott_logo=None,
    key_prefix="biz"
):
    """Mindig látható, logós és nyomtatható Minőségi Bizonyítvány."""
    st.markdown("### 📄 Minőségi Bizonyítvány")

    with st.container(border=True):
        st.html('<div class="bizonyitvany-blokk"></div>')
        if feltoltott_logo is not None:
            _, logo_col, _ = st.columns([2, 1, 2])
            with logo_col:
                st.image(feltoltott_logo, width=130)
        elif os.path.exists("logo.png"):
            _, logo_col, _ = st.columns([2, 1, 2])
            with logo_col:
                st.image("logo.png", width=130)

        st.markdown(
            f"<h3 style='text-align:center; margin-bottom:2px;'>TÁPIÓGYÖRGYE KIRÁLY MALOM</h3>"
            f"<p style='text-align:center; font-weight:600; margin-top:0;'>{cim}</p>",
            unsafe_allow_html=True
        )
        st.divider()

        a1, a2, a3 = st.columns(3)
        a1.write(f"**Termék / Gabona:** {termek}")
        a2.write(f"**Minta / Partner:** {minta}")
        a3.write(f"**Tétel / LOT:** {lot}")

        d1, d2, d3, d4 = st.columns(4)
        d1.write(f"**Vizsgálat dátuma:** {vizsgalat_datum}")
        d2.write(f"**Minőségét megőrzi:** {minoseget_megorzi}")
        d3.write(f"**Kiállítva:** {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        if sutoipari:
            d4.write(f"**Sütőipari értékcsoport:** {sutoipari}")

        biz_df = pd.DataFrame([
            {"Vizsgált paraméter": "Nedvesség", "Mért érték": f"{nedv:.2f} %", "Elvárás": "max. 15,0 %"},
            {"Vizsgált paraméter": "Sikér", "Mért érték": f"{siker:.1f} %", "Elvárás": "min. 26,0–27,0 %"},
            {"Vizsgált paraméter": "Fehérje", "Mért érték": f"{feherje:.2f} %", "Elvárás": "min. 10,5–12,0 %"},
            {"Vizsgált paraméter": "Zeleny index", "Mért érték": f"{zeleny:.1f} ml", "Elvárás": "min. 25,0–30,0 ml"},
            {"Vizsgált paraméter": "W érték", "Mért érték": f"{w_ertek:.0f}", "Elvárás": "min. 160–220"},
        ])
        st.table(biz_df)

        st.markdown(f"**Minősítés:** **{minosites}** — {indoklas}")
        st.markdown(f"**Minőségét megőrzi:** **{minoseget_megorzi}** | **Magyar Szabvány szerint vizsgálva!**")
        st.markdown(
            "<p style='text-align:right; margin-top:24px;'>"
            "_____________________________<br>Laboratórium / Minőségellenőr"
            "</p>",
            unsafe_allow_html=True
        )

        if st.button("🖨️ Bizonyítvány nyomtatása", key=f"print_biz_{key_prefix}"):
            st.html("<script>window.print();</script>")

    st.caption("Nyomtatáshoz vagy PDF mentéshez kattints a fenti gombra vagy nyomd meg a **Ctrl + P** billentyűkombinációt.")


def df_to_tabla(conn, df_in, tabla_nev):
    if df_in is None or df_in.empty:
        return 0
    df_up = df_in.copy()
    if "id" in df_up.columns:
        df_up = df_up.drop(columns=["id"])
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({tabla_nev})")
    ervenyes_oszlopok = [row[1] for row in cursor.fetchall() if row[1] != "id"]
    megmarado_oszlopok = [c for c in df_up.columns if c in ervenyes_oszlopok]
    if not megmarado_oszlopok:
        return 0
    df_clean = df_up[megmarado_oszlopok]
    df_clean.to_sql(tabla_nev, conn, if_exists="append", index=False)
    conn.commit()
    return len(df_clean)


def szinkronizal_program_adatokat(conn):
    """Betölti a programba épített CSV adatokat, ha az adott tábla üres."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for tabla_nev, csv_path in [
        ("labor", LABOR_SEED_CSV),
        ("keszlet", KESZLET_SEED_CSV),
        ("beszallitas", BESZ_SEED_CSV),
    ]:
        db_count = conn.execute(f"SELECT COUNT(*) FROM {tabla_nev}").fetchone()[0]
        if db_count == 0 and os.path.exists(csv_path):
            try:
                df_seed = pd.read_csv(csv_path)
                df_to_tabla(conn, df_seed, tabla_nev)
            except Exception:
                pass


def ment_program_csv(conn, tabla_nev, csv_path):
    """Elmenti a tábla aktuális tartalmát a program data/ mappájába."""
    os.makedirs(DATA_DIR, exist_ok=True)
    df = pd.read_sql(f"SELECT * FROM {tabla_nev}", conn)
    if "id" in df.columns:
        df = df.drop(columns=["id"])
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")


def init_db():
    conn = sqlite3.connect('malom_data.db', check_same_thread=False)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS labor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mintakod TEXT,
            datum TEXT,
            minoseget_megorzi TEXT,
            termek TEXT,
            lot TEXT,
            kiszereles TEXT,
            nedvesseg REAL,
            siker REAL,
            sikerterules REAL,
            hamu REAL,
            feherje REAL,
            esesszam REAL,
            zeleny REAL,
            w_ertek REAL,
            sutoipari TEXT
        )
    ''')

    cursor.execute("PRAGMA table_info(labor)")
    labor_oszlopok = [row[1] for row in cursor.fetchall()]

    hianyzo_labor_oszlopok = {
        "mintakod": "TEXT",
        "minoseget_megorzi": "TEXT",
        "lot": "TEXT",
        "kiszereles": "TEXT",
        "siker": "REAL",
        "sikerterules": "REAL",
        "esesszam": "REAL",
        "zeleny": "REAL",
        "w_ertek": "REAL",
        "sutoipari": "TEXT"
    }
    for oszlop, tipus in hianyzo_labor_oszlopok.items():
        if oszlop not in labor_oszlopok:
            cursor.execute(f"ALTER TABLE labor ADD COLUMN {oszlop} {tipus}")

    cursor.execute("PRAGMA table_info(labor)")
    labor_oszlopok = [row[1] for row in cursor.fetchall()]
    if "gluten" in labor_oszlopok and "siker" in labor_oszlopok:
        cursor.execute("UPDATE labor SET siker = gluten WHERE siker IS NULL AND gluten IS NOT NULL")
    if "terules" in labor_oszlopok and "sikerterules" in labor_oszlopok:
        cursor.execute("UPDATE labor SET sikerterules = terules WHERE sikerterules IS NULL AND terules IS NOT NULL")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS keszlet (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            termek TEXT,
            mennyiseg_kg REAL,
            minoseg TEXT,
            modositas_datum TEXT
        )
    ''')
    cursor.execute("PRAGMA table_info(keszlet)")
    keszlet_oszlopok = [row[1] for row in cursor.fetchall()]
    if "modositas_datum" not in keszlet_oszlopok:
        cursor.execute("ALTER TABLE keszlet ADD COLUMN modositas_datum TEXT")
        most = datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor.execute("UPDATE keszlet SET modositas_datum = ? WHERE modositas_datum IS NULL", (most,))

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS beszallitas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            datum TEXT,
            partner TEXT,
            termek TEXT,
            mennyiseg_t REAL,
            nedvesseg REAL
        )
    ''')
    conn.commit()
    szinkronizal_program_adatokat(conn)
    return conn


def tabla_csv_bytes(conn, tabla_nev):
    df = pd.read_sql(f"SELECT * FROM {tabla_nev}", conn)
    return df.to_csv(index=False).encode("utf-8-sig")


def csv_visszatoltese(conn, uploaded_file, tabla_nev, feluliras=False, seed_path=None):
    df_up = pd.read_csv(uploaded_file)
    if feluliras:
        conn.execute(f"DELETE FROM {tabla_nev}")
    db_sor = df_to_tabla(conn, df_up, tabla_nev)
    if seed_path:
        ment_program_csv(conn, tabla_nev, seed_path)
    return db_sor


conn = init_db()

st.sidebar.title("🌾 Tápiógyörgye Király Malom")
feltoltott_logo = st.sidebar.file_uploader(
    "Cég logó (ha nincs logo.png a repóban)",
    type=["png", "jpg", "jpeg"]
)
st.sidebar.markdown("### Modul kiválasztása")
modul = st.sidebar.selectbox(
    "Válassz modult:",
    [
        "Folyamatábra (SCADA)",
        "Készletkezelés & Silók",
        "Labor & Minőségi Bizonyítvány",
        "Beszállítási Napló",
        "HACCP & Munkamenet"
    ]
)

# --- BIZTONSÁGI MENTÉS & VISSZAÁLLÍTÁS AZ OLDALSÁVBAN ---
st.sidebar.markdown("---")
with st.sidebar.expander("💾 Adatmentés / Visszaállítás (CSV)"):
    st.caption("Mentsd le a gépedre az adatokat, vagy töltsd vissza a mentett CSV-t.")
    mai_datum_str = datetime.now().strftime("%Y-%m-%d")

    st.download_button(
        "⬇️ Labor adatok mentése (.csv)",
        data=tabla_csv_bytes(conn, "labor"),
        file_name=f"malom_labor_{mai_datum_str}.csv",
        mime="text/csv",
        key="dl_labor_sb"
    )
    st.download_button(
        "⬇️ Készlet adatok mentése (.csv)",
        data=tabla_csv_bytes(conn, "keszlet"),
        file_name=f"malom_keszlet_{mai_datum_str}.csv",
        mime="text/csv",
        key="dl_keszlet_sb"
    )
    st.download_button(
        "⬇️ Beszállítások mentése (.csv)",
        data=tabla_csv_bytes(conn, "beszallitas"),
        file_name=f"malom_beszallitas_{mai_datum_str}.csv",
        mime="text/csv",
        key="dl_besz_sb"
    )

    st.markdown("---")
    vissza_tabla = st.selectbox(
        "Visszatöltés célja:",
        ["labor", "keszlet", "beszallitas"],
        format_func=lambda x: {"labor": "Labor adatok", "keszlet": "Készlet adatok", "beszallitas": "Beszállítások"}[x],
        key="restore_target_sb"
    )
    vissza_mod = st.checkbox("Meglévő sorok cseréje (különben hozzáfűzi)", value=False, key="restore_overwrite_sb")
    vissza_fajl = st.file_uploader("Mentett CSV kiválasztása", type=["csv"], key="restore_file_sb")
    seed_map = {"labor": LABOR_SEED_CSV, "keszlet": KESZLET_SEED_CSV, "beszallitas": BESZ_SEED_CSV}
    if vissza_fajl is not None:
        if st.button("📥 CSV visszatöltése", key="restore_btn_sb"):
            db_sorok = csv_visszatoltese(
                conn,
                vissza_fajl,
                vissza_tabla,
                feluliras=vissza_mod,
                seed_path=seed_map[vissza_tabla]
            )
            st.success(f"{db_sorok} sor sikeresen visszatöltve és elmentve a program mappájába!")
            st.rerun()

if modul == "Folyamatábra (SCADA)":
    st.title("🖥️ Malmi Folyamatábra & Üzemi Vezérlés")

    if 'koptatas_aktiv' not in st.session_state: st.session_state.koptatas_aktiv = True
    if 'orlo_aktiv' not in st.session_state: st.session_state.orlo_aktiv = True
    if 'szita_aktiv' not in st.session_state: st.session_state.szita_aktiv = True
    if 'pneumatika_aktiv' not in st.session_state: st.session_state.pneumatika_aktiv = True

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button("🔄 Koptatás: " + ("ÜZEMBEN" if st.session_state.koptatas_aktiv else "LEÁLLÍTVA")):
            st.session_state.koptatas_aktiv = not st.session_state.koptatas_aktiv
    with col2:
        if st.button("⚙️ Őrlő Részleg: " + ("AKTÍV" if st.session_state.orlo_aktiv else "INAKTÍV")):
            st.session_state.orlo_aktiv = not st.session_state.orlo_aktiv
    with col3:
        if st.button("🛜 Szita Rendszer: " + ("FUT" if st.session_state.szita_aktiv else "LEÁLLÍTVA")):
            st.session_state.szita_aktiv = not st.session_state.szita_aktiv
    with col4:
        if st.button("💨 Pneumatika: " + ("NYOMÁSON" if st.session_state.pneumatika_aktiv else "KIKAPCSOLVA")):
            st.session_state.pneumatika_aktiv = not st.session_state.pneumatika_aktiv

    st.markdown("---")
    st.subheader("💧 Vízszámítás & Kondicionálás")

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        alap_nedv = st.number_input("Alap nedvességtartalom (%)", value=13.5, step=0.1)
        cel_nedv = st.number_input("Cél nedvességtartalom (%)", value=15.0, step=0.1)
    with col_v2:
        teljesitmeny = st.number_input("Koptató teljesítmény (t/h)", value=2.5, step=0.1)
        if cel_nedv > alap_nedv:
            viz_igeny = (teljesitmeny * 1000 * (cel_nedv - alap_nedv)) / (100 - cel_nedv)
            st.success(f"Szükséges vízpermet: **{viz_igeny:.2f} liter/óra**.")
        else:
            st.warning("A cél nedvességnek magasabbnak kell lennie az alapnedvességnél.")

elif modul == "Készletkezelés & Silók":
    st.title("📦 Készletkezelés és Silóállapotok")

    df_keszlet = pd.read_sql("SELECT * FROM keszlet", conn)
    most_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    if df_keszlet.empty:
        alap_termekek = [
            ("Graham liszt", 1250.0, "Prémium", most_str),
            ("Asztali dara", 840.0, "Standard", most_str),
            ("Rétesliszt (Bff55)", 3100.0, "I. Osztály", most_str),
            ("Étkezési korpa", 950.0, "Takarmány/Élelmi", most_str),
            ("BL-80 kenyérliszt", 5400.0, "I. Osztály", most_str),
            ("Salvatore reale", 0.0, "Különleges", most_str),
            ("BL65 süteményliszt", 0.0, "Sütemény", most_str),
            ("KRBL100", 0.0, "Különleges", most_str),
            ("KRBL220", 0.0, "Különleges", most_str),
            ("Manitoba pizzaliszt", 0.0, "Pizza/Erős", most_str),
            ("Integrale teljeskiőrlésű liszt", 0.0, "Teljes kiőrlésű", most_str),
        ]
        conn.executemany(
            "INSERT INTO keszlet (termek, mennyiseg_kg, minoseg, modositas_datum) VALUES (?, ?, ?, ?)",
            alap_termekek
        )
        conn.commit()
        ment_program_csv(conn, "keszlet", KESZLET_SEED_CSV)
        df_keszlet = pd.read_sql("SELECT * FROM keszlet", conn)

    st.dataframe(df_keszlet, use_container_width=True)

    if not df_keszlet.empty:
        with st.expander("🗑️ Készlet tétel törlése"):
            k_torol_opciok = [f"#{r['id']} | {r['termek']} ({r['mennyiseg_kg']} kg)" for _, r in df_keszlet.iterrows()]
            k_torol_val = st.selectbox("Törlendő készlet sor:", k_torol_opciok, key="k_torol_sel")
            k_torol_id = int(k_torol_val.split("|")[0].replace("#", "").strip())
            if st.button("Kiválasztott készlet sor törlése", key="k_torol_btn"):
                conn.execute("DELETE FROM keszlet WHERE id = ?", (k_torol_id,))
                conn.commit()
                ment_program_csv(conn, "keszlet", KESZLET_SEED_CSV)
                st.success("Készlet tétel törölve!")
                st.rerun()

    st.subheader("Új készlet tétel rögzítése / módosítása")
    with st.form("keszlet_form"):
        valaszthato_nevek = sorted(list(set(
            TERMEKEK_LISTA + [
                "Graham liszt",
                "Asztali dara",
                "Rétesliszt (Bff55)",
                "Étkezési korpa",
                "BL-80 kenyérliszt",
                "Egyedi..."
            ]
        )))
        k_valasztott = st.selectbox("Termék kiválasztása", valaszthato_nevek)
        k_egyedi = st.text_input("Egyedi termék neve (ha 'Egyedi...' van kiválasztva)")
        k_termek = k_egyedi.strip() if k_valasztott == "Egyedi..." else k_valasztott
        k_mennyiseg = st.number_input("Mennyiség (kg)", min_value=0.0, step=50.0)
        k_minoseg = st.text_input("Minőségi osztály / Megjegyzés")
        k_mod_datum = st.text_input("Módosítás dátuma", value=datetime.now().strftime("%Y-%m-%d %H:%M"))
        submitted = st.form_submit_button("Mentés a készletbe")
        if submitted and k_termek:
            meglevo = conn.execute("SELECT id FROM keszlet WHERE termek = ?", (k_termek,)).fetchone()
            if meglevo:
                conn.execute(
                    "UPDATE keszlet SET mennyiseg_kg = ?, minoseg = ?, modositas_datum = ? WHERE id = ?",
                    (k_mennyiseg, k_minoseg, k_mod_datum, meglevo[0])
                )
            else:
                conn.execute(
                    "INSERT INTO keszlet (termek, mennyiseg_kg, minoseg, modositas_datum) VALUES (?, ?, ?, ?)",
                    (k_termek, k_mennyiseg, k_minoseg, k_mod_datum)
                )
            conn.commit()
            ment_program_csv(conn, "keszlet", KESZLET_SEED_CSV)
            st.success("Sikeresen rögzítve / frissítve és elmentve a programba!")
            st.rerun()

elif modul == "Labor & Minőségi Bizonyítvány":
    st.title("🧪 Laboratóriumi Eredmények & Minőségi Bizonyítvány")

    st.subheader("🔍 Laboreredmények visszakeresése dátum szerint")
    d_tol, d_ig, d_minta_szuro = st.columns([1, 1, 1.5])
    with d_tol:
        datum_tol = st.date_input("Kezdő dátum", value=datetime.today().replace(day=1), key="l_datum_tol")
    with d_ig:
        datum_ig = st.date_input("Záró dátum", value=datetime.today(), key="l_datum_ig")
    with d_minta_szuro:
        kereso_szoveg = st.text_input("Keresés termékre, mintakódra vagy tételre (opcionális)", value="", key="l_kereso_szoveg")

    df_labor_szurt = pd.read_sql(
        "SELECT * FROM labor WHERE datum BETWEEN ? AND ? ORDER BY datum DESC, id DESC",
        conn,
        params=(str(datum_tol), str(datum_ig))
    )

    if kereso_szoveg.strip() and not df_labor_szurt.empty:
        k_low = kereso_szoveg.strip().lower()
        maszk = (
            df_labor_szurt["termek"].fillna("").str.lower().str.contains(k_low)
            | df_labor_szurt["mintakod"].fillna("").str.lower().str.contains(k_low)
            | df_labor_szurt["lot"].fillna("").str.lower().str.contains(k_low)
        )
        df_labor_szurt = df_labor_szurt[maszk]

    if not df_labor_szurt.empty:
        st.success(f"Találatok a megadott dátumtartományban ({datum_tol} – {datum_ig}): **{len(df_labor_szurt)} db**")
        st.dataframe(df_labor_szurt, use_container_width=True)
    else:
        st.warning(f"Nincs találat {datum_tol} és {datum_ig} között. Alább látható az összes rögzített tétel:")
        df_labor_all = pd.read_sql("SELECT * FROM labor ORDER BY datum DESC, id DESC", conn)
        if not df_labor_all.empty:
            st.dataframe(df_labor_all, use_container_width=True)
        else:
            st.info("Még nincsenek rögzített laboreredmények.")

    # Közvetlen CSV letöltés / visszatöltés / programba mentés a Labor oldalon
    b_col1, b_col2, b_col3 = st.columns(3)
    with b_col1:
        st.download_button(
            "💾 Laboradatok letöltése CSV-be",
            data=tabla_csv_bytes(conn, "labor"),
            file_name=f"malom_labor_{datetime.now().strftime('%Y-%m-%d')}.csv",
            mime="text/csv",
            key="dl_labor_main"
        )
    with b_col2:
        if st.button("📌 Mentés a programba (data/labor_mentes.csv)", key="save_seed_labor_btn"):
            ment_program_csv(conn, "labor", LABOR_SEED_CSV)
            st.success("Elmentve a program `data/labor_mentes.csv` fájljába! (Töltsd fel GitHubra, ha új telepítésnél is ott legyen.)")
    with b_col3:
        with st.expander("📤 Korábban mentett labor CSV visszatöltése"):
            up_labor = st.file_uploader("Válassz labor CSV fájlt", type=["csv"], key="up_labor_main")
            felulir_labor = st.checkbox("Meglévő tábla felülírása", value=False, key="ov_labor_main")
            if up_labor is not None and st.button("Visszatöltés indítása", key="btn_up_labor_main"):
                db_l = csv_visszatoltese(conn, up_labor, "labor", feluliras=felulir_labor, seed_path=LABOR_SEED_CSV)
                st.success(f"{db_l} laborvizsgálat sikeresen visszatöltve és elmentve a programba!")
                st.rerun()

    df_osszes_labor_torleshez = pd.read_sql("SELECT * FROM labor ORDER BY datum DESC, id DESC", conn)
    if not df_osszes_labor_torleshez.empty:
        with st.expander("🗑️ Laboreredmény törlése"):
            l_torol_opciok = [
                f"#{r['id']} | {r['datum']} | {r['termek']} | Minta: {r.get('mintakod') or '-'}"
                for _, r in df_osszes_labor_torleshez.iterrows()
            ]
            l_torol_val = st.selectbox("Törlendő laborvizsgálat:", l_torol_opciok, key="l_torol_sel")
            l_torol_id = int(l_torol_val.split("|")[0].replace("#", "").strip())
            if st.button("Kiválasztott laborvizsgálat törlése", key="l_torol_btn"):
                conn.execute("DELETE FROM labor WHERE id = ?", (l_torol_id,))
                conn.commit()
                ment_program_csv(conn, "labor", LABOR_SEED_CSV)
                st.success("Laborvizsgálat törölve!")
                st.rerun()

    st.markdown("---")
    st.subheader("Új / Visszamenőleges laborvizsgálat rögzítése és Tanúsítvány kiállítása")

    with st.form("labor_form"):
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            l_datum = st.date_input("Vizsgálat dátuma", value=datetime.today())
            l_mintakod = st.text_input("Mintakód", value=f"M-{datetime.now().strftime('%Y%m%d-%H%M')}")
        with f_col2:
            l_minoseget_megorzi = st.date_input(
                "Minőségét megőrzi",
                value=(datetime.today() + timedelta(days=180)).date()
            )
            l_termek = st.selectbox("Termék", TERMEKEK_LISTA)
        with f_col3:
            l_lot = st.text_input("Tétel / LOT", value="")
            l_kiszereles = st.text_input("Kiszerelés", value="25 kg")
        with f_col4:
            l_sutoipari = st.selectbox("Sütőipari értékcsoport", SUTOIPARI_ERTEKCSOPORTOK, index=0)

        st.markdown("**Laborminősítés paraméterei (Nedvesség, Sikér, Fehérje, Zeleny index, W érték):**")
        c1, c2, c3 = st.columns(3)
        with c1:
            l_nedv = st.number_input("Nedvesség (%)", value=14.0, step=0.1)
            l_siker = st.number_input("Sikér (%)", value=28.5, step=0.1)
        with c2:
            l_feherje = st.number_input("Fehérje (%)", value=12.2, step=0.1)
            l_hamu = st.number_input("Hamutartalom (%)", value=0.65, step=0.01)
        with c3:
            l_zeleny = st.number_input("Zeleny index (ml)", value=45.0, step=1.0)
            l_w = st.number_input("W érték", value=220.0, step=5.0)
            l_sikerterules = st.number_input("Sikérterülés (mm)", value=4.0, step=0.5)
            l_esesszam = st.number_input("Esésszám (s)", value=320.0, step=5.0)

        l_submit = st.form_submit_button("Laboreredmény és minősítés mentése")
        if l_submit:
            conn.execute('''
                INSERT INTO labor (
                    mintakod, datum, minoseget_megorzi, termek, lot, kiszereles,
                    nedvesseg, siker, sikerterules, hamu, feherje,
                    esesszam, zeleny, w_ertek, sutoipari
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                l_mintakod, str(l_datum), str(l_minoseget_megorzi), l_termek, l_lot, l_kiszereles,
                l_nedv, l_siker, l_sikerterules, l_hamu, l_feherje,
                l_esesszam, l_zeleny, l_w, l_sutoipari
            ))
            conn.commit()
            ment_program_csv(conn, "labor", LABOR_SEED_CSV)
            st.success("Laboreredmény sikeresen elmentve az adatbázisba és a programba!")
            st.rerun()

    st.markdown("---")
    st.subheader("🏅 Laborminősítés & Nyomtatható Nyomtatási Kép")

    valaszto_forras = df_labor_szurt if not df_labor_szurt.empty else pd.read_sql("SELECT * FROM labor ORDER BY datum DESC, id DESC", conn)

    if not valaszto_forras.empty:
        valaszthato_sorok = [
            f"#{row['id']} | {row['datum']} | {row['termek']} | Minta: {row.get('mintakod') or '-'}"
            for _, row in valaszto_forras.iterrows()
        ]
        kivalasztott_cimke = st.selectbox("Válassz laborvizsgálatot (a dátumszűrő alapján):", valaszthato_sorok)
        kivalasztott_index = valaszthato_sorok.index(kivalasztott_cimke)
        sor = valaszto_forras.iloc[kivalasztott_index]

        m_nedv = float(sor["nedvesseg"]) if pd.notna(sor.get("nedvesseg")) else 0.0
        m_siker = float(sor["siker"]) if pd.notna(sor.get("siker")) else 0.0
        m_feherje = float(sor["feherje"]) if pd.notna(sor.get("feherje")) else 0.0
        m_zeleny = float(sor["zeleny"]) if pd.notna(sor.get("zeleny")) else 0.0
        m_w = float(sor["w_ertek"]) if pd.notna(sor.get("w_ertek")) else 0.0
        m_termek = sor.get("termek") or "-"
        m_datum = sor.get("datum") or "-"
        alapertelmezett_megorzi = (
            sor.get("minoseget_megorzi")
            if pd.notna(sor.get("minoseget_megorzi")) and sor.get("minoseget_megorzi")
            else str((datetime.today() + timedelta(days=180)).date())
        )
        m_minoseget_megorzi = st.text_input(
            "Minőségét megőrzi (a kiválasztott tételhez módosítható):",
            value=str(alapertelmezett_megorzi),
            key="m_megorzi_input"
        )
        m_minta = sor.get("mintakod") or "-"
        m_lot = sor.get("lot") or "-"
        m_sutoipari = sor.get("sutoipari") or "A1"
    else:
        m_termek = st.selectbox("Termék:", TERMEKEK_LISTA, key="minosites_ures_termek")
        m_datum = str(st.date_input("Vizsgálat dátuma:", value=datetime.today(), key="minosites_ures_datum"))
        m_minoseget_megorzi = str(
            st.date_input(
                "Minőségét megőrzi:",
                value=(datetime.today() + timedelta(days=180)).date(),
                key="minosites_ures_megorzi"
            )
        )
        m_sutoipari = st.selectbox("Sütőipari értékcsoport:", SUTOIPARI_ERTEKCSOPORTOK, key="minosites_ures_sutoipari")
        m_nedv, m_siker, m_feherje, m_zeleny, m_w = 14.0, 28.5, 12.2, 45.0, 220.0
        m_minta = "MINTA-01"
        m_lot = "-"

    minosites_eredmeny, minosites_indoklas = ertekeld_minoseget(m_nedv, m_siker, m_feherje, m_zeleny, m_w)

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Nedvesség", f"{m_nedv:.1f} %")
    k2.metric("Sikér", f"{m_siker:.1f} %")
    k3.metric("Fehérje", f"{m_feherje:.1f} %")
    k4.metric("Zeleny index", f"{m_zeleny:.1f} ml")
    k5.metric("W érték", f"{m_w:.0f}")

    st.info(
        f"**Minősítés:** {minosites_eredmeny} — {minosites_indoklas} "
        f"| **Minőségét megőrzi:** {m_minoseget_megorzi} "
        f"| **Magyar Szabvány szerint vizsgálva!**"
    )

    megjelenit_minosegi_bizonyitvany(
        "MINŐSÉGI BIZONYÍTVÁNY",
        m_termek,
        m_minta,
        m_lot,
        m_datum,
        m_minoseget_megorzi,
        m_nedv,
        m_siker,
        m_feherje,
        m_zeleny,
        m_w,
        minosites_eredmeny,
        minosites_indoklas,
        sutoipari=m_sutoipari,
        feltoltott_logo=feltoltott_logo,
        key_prefix="labor_main"
    )

    st.markdown("---")
    st.subheader("🏷️ Nyomtatható Címke a Laborzacskókra")
    c_col1, c_col2, c_col3 = st.columns(3)
    with c_col1:
        cimke_termek = st.selectbox("Zacskó terméke:", TERMEKEK_LISTA, key="cimke_termek_sel")
        cimke_minta = st.text_input("Minta / Sarzs / Siló azonosító", value=str(m_minta))
    with c_col2:
        cimke_datum = st.text_input("Dátum", value=str(m_datum))
        cimke_megorzi = st.text_input("Minőségét megőrzi", value=str(m_minoseget_megorzi), key="cimke_megorzi_sel")
    with c_col3:
        cimke_megj = st.text_input("Megjegyzés", value=f"{minosites_eredmeny} | Magyar Szabvány szerint vizsgálva!")

    with st.container(border=True):
        st.html('<div class="cimke-blokk"></div>')
        st.markdown("**TÁPIÓGYÖRGYE KIRÁLY MALOM - LABOR**")
        st.write(f"Minta: **{cimke_minta}** | Dátum: **{cimke_datum}** | **Minőségét megőrzi:** **{cimke_megorzi}**")
        st.write(f"Termék: **{cimke_termek}** | Értékcsoport: **{m_sutoipari}**")
        st.write(f"Nedv: {m_nedv:.1f}% | Sikér: {m_siker:.1f}% | Feh: {m_feherje:.1f}% | Zeleny: {m_zeleny:.0f} ml | W: {m_w:.0f}")
        st.caption(cimke_megj)

        if st.button("🖨️ Címke nyomtatása", key="print_cimke_btn"):
            st.html("<script>window.print();</script>")

elif modul == "Beszállítási Napló":
    st.title("🚛 Beszállítási Napló & Nyersanyagkövetés")

    st.subheader("Beszállítások szűrése dátum szerint")
    b_tol, b_ig = st.columns(2)
    with b_tol:
        b_datum_tol = st.date_input("Beszállítás tól", value=datetime.today().replace(day=1), key="b_t")
    with b_ig:
        b_datum_ig = st.date_input("Beszállítás ig", value=datetime.today(), key="b_i")

    df_besz = pd.read_sql(
        "SELECT * FROM beszallitas WHERE datum BETWEEN ? AND ? ORDER BY datum DESC, id DESC",
        conn,
        params=(str(b_datum_tol), str(b_datum_ig))
    )

    st.markdown("### 🌾 Búza összegzés")
    df_buza_all = pd.read_sql(
        "SELECT * FROM beszallitas WHERE lower(termek) LIKE '%búza%' OR lower(termek) LIKE '%buza%'",
        conn
    )
    if not df_buza_all.empty:
        ossz_buza_t = df_buza_all["mennyiseg_t"].sum()
        tetelek_szama = len(df_buza_all)
        if ossz_buza_t > 0:
            atlag_nedv = (df_buza_all["mennyiseg_t"] * df_buza_all["nedvesseg"]).sum() / ossz_buza_t
        else:
            atlag_nedv = 0.0

        m1, m2, m3 = st.columns(3)
        m1.metric("Összes beszállított búza", f"{ossz_buza_t:.2f} t")
        m2.metric("Búza tételek száma", f"{tetelek_szama} db")
        m3.metric("Súlyozott átlag nedvesség", f"{atlag_nedv:.2f} %")

        buza_bontas = df_buza_all.groupby("termek", as_index=False).agg(
            tetelek=("id", "count"),
            osszes_t=("mennyiseg_t", "sum"),
            atlag_nedvesseg=("nedvesseg", "mean")
        )
        st.dataframe(buza_bontas, use_container_width=True)
    else:
        st.info("Még nincs rögzített búza beszállítás az összegzéshez.")

    st.markdown("---")
    if not df_besz.empty:
        st.dataframe(df_besz, use_container_width=True)
    else:
        df_besz_all = pd.read_sql("SELECT * FROM beszallitas ORDER BY datum DESC, id DESC", conn)
        if not df_besz_all.empty:
            st.dataframe(df_besz_all, use_container_width=True)
        else:
            st.info("Nincsenek rögzített beszállítások ebben az időszakban.")

    df_osszes_besz_torleshez = pd.read_sql("SELECT * FROM beszallitas ORDER BY datum DESC, id DESC", conn)
    if not df_osszes_besz_torleshez.empty:
        with st.expander("🗑️ Beszállítás tétel törlése"):
            b_torol_opciok = [
                f"#{r['id']} | {r['datum']} | {r['termek']} | {r['mennyiseg_t']} t ({r.get('partner') or '-'})"
                for _, r in df_osszes_besz_torleshez.iterrows()
            ]
            b_torol_val = st.selectbox("Törlendő beszállítás:", b_torol_opciok, key="b_torol_sel")
            b_torol_id = int(b_torol_val.split("|")[0].replace("#", "").strip())
            if st.button("Kiválasztott beszállítás törlése", key="b_torol_btn"):
                conn.execute("DELETE FROM beszallitas WHERE id = ?", (b_torol_id,))
                conn.commit()
                ment_program_csv(conn, "beszallitas", BESZ_SEED_CSV)
                st.success("Beszállítás törölve!")
                st.rerun()

    st.subheader("Új gabona beszállítás rögzítése")
    with st.form("besz_form"):
        b_datum = st.date_input("Brakoló / Érkezési dátum")
        b_partner = st.text_input("Termelő / Beszállító neve")
        b_termek = st.selectbox("Gabona fajtája", ["Búza (Étkezési)", "Takarmánybúza", "Tönkölybúza", "Rozs"])
        b_mennyiseg = st.number_input("Mennyiség (tonna)", value=24.0)
        b_nedv = st.number_input("Átlagos nedvesség (%)", value=13.2)

        b_submit = st.form_submit_button("Beszállítás rögzítése")
        if b_submit:
            conn.execute(
                "INSERT INTO beszallitas (datum, partner, termek, mennyiseg_t, nedvesseg) VALUES (?, ?, ?, ?, ?)",
                (str(b_datum), b_partner, b_termek, b_mennyiseg, b_nedv)
            )
            conn.commit()
            ment_program_csv(conn, "beszallitas", BESZ_SEED_CSV)
            st.success("Beszállítás sikeresen rögzítve az adatbázisba és a programba!")
            st.rerun()

    st.markdown("---")
    st.subheader("🏅 Laboratóriumi Minősítés & Nyomtatható Bizonyítvány")

    bn_d1, bn_d2, bn_d3, bn_d4, bn_d5 = st.columns(5)
    with bn_d1:
        bn_vizsgalat_datum = st.date_input("Vizsgálat dátuma", value=datetime.today(), key="bn_vizsg_datum")
    with bn_d2:
        bn_megorzi = st.date_input(
            "Minőségét megőrzi",
            value=(datetime.today() + timedelta(days=180)).date(),
            key="bn_megorzi"
        )
    with bn_d3:
        bn_gabona = st.selectbox(
            "Gabona / Termék",
            ["Búza (Étkezési)", "Takarmánybúza", "Tönkölybúza", "Rozs"] + TERMEKEK_LISTA,
            key="bn_gabona"
        )
    with bn_d4:
        bn_minta = st.text_input("Minta / Partner azonosító", value="BESZÁLLÍTÁS-MINTA", key="bn_minta")
    with bn_d5:
        bn_sutoipari = st.selectbox("Sütőipari értékcsoport", SUTOIPARI_ERTEKCSOPORTOK, key="bn_sutoipari")

    bn_c1, bn_c2, bn_c3, bn_c4, bn_c5 = st.columns(5)
    with bn_c1:
        bn_nedv = st.number_input("Nedvesség (%)", value=13.2, step=0.1, key="bn_nedv")
    with bn_c2:
        bn_siker = st.number_input("Sikér (%)", value=28.5, step=0.1, key="bn_siker")
    with bn_c3:
        bn_feherje = st.number_input("Fehérje (%)", value=12.2, step=0.1, key="bn_feherje")
    with bn_c4:
        bn_zeleny = st.number_input("Zeleny index (ml)", value=45.0, step=1.0, key="bn_zeleny")
    with bn_c5:
        bn_w = st.number_input("W érték", value=220.0, step=5.0, key="bn_w")

    bn_minosites, bn_indoklas = ertekeld_minoseget(bn_nedv, bn_siker, bn_feherje, bn_zeleny, bn_w)
    st.info(
        f"**Minősítés:** {bn_minosites} — {bn_indoklas} "
        f"| **Minőségét megőrzi:** {bn_megorzi} "
        f"| **Magyar Szabvány szerint vizsgálva!**"
    )

    megjelenit_minosegi_bizonyitvany(
        "BESZÁLLÍTÁSI MINŐSÉGI BIZONYÍTVÁNY",
        bn_gabona,
        bn_minta,
        "-",
        str(bn_vizsgalat_datum),
        str(bn_megorzi),
        bn_nedv,
        bn_siker,
        bn_feherje,
        bn_zeleny,
        bn_w,
        bn_minosites,
        bn_indoklas,
        sutoipari=bn_sutoipari,
        feltoltott_logo=feltoltott_logo,
        key_prefix="beszallitas_main"
    )

elif modul == "HACCP & Munkamenet":
    st.title("📋 HACCP Ellenőrző Lista & Műszaki Napló")
    st.write("Napi higiéniai, kártevőirtási és fémdetektor ellenőrzési jegyzőkönyv.")

    with st.form("haccp_form"):
        st.checkbox("Fémdetektor működésének ellenőrzése (3 próbatesttel)")
        st.checkbox("Mágneses vasfogók tisztítása és ellenőrzése")
        st.checkbox("Napi takarítási rend betartása a csomagolóban")
        st.checkbox("Kártevőirtó csapdák ellenőrzése és integritása")
        megj = st.text_area("Műszaki / HACCP megjegyzés, rendkívüli esemény:")

        h_submit = st.form_submit_button("Napi HACCP napló rögzítése")
        if h_submit:
            st.success("A napi HACCP ellenőrzés sikeresen rögzítve!")
