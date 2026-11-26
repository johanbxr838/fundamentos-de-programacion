import random

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard de Estudiantes", layout="wide", initial_sidebar_state="collapsed")

RUTA = r"database/Estudiantes_Matriculados_en_Programas_Académicos_-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"

COL = "PROGRAMA CONSECUTIVO"          # columna principal
EXCLUIR = ("MUNICIPIO", "SEMESTRE")   # categorías eliminadas
MAX_CAT = 50
TOP = 15

# Paleta
AMARILLO, NARANJA, AZUL, NAVY = "#FFC85C", "#FF653F", "#3730AA", "#16115E"
PALETA = [NARANJA, AZUL, AMARILLO, NAVY]

# Fondos pastel
FONDO = "#F5F3FF"       # lavanda pastel (página)
FONDO_LATERAL = "#FFF1D6"  # amarillo pastel (barra lateral)

# ───────────────────────── Estilos (CSS) ─────────────────────────
st.markdown(
    f"""
    <style>
    /* Fondo claro en toda la página */
    .stApp {{ background: {FONDO}; }}
    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stSidebar"] {{ background: {FONDO_LATERAL}; }}

    /* Textos en azul oscuro para que se lean sobre fondo claro */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"],
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h2 {{ color: {NAVY}; }}

    .banner {{
        background: linear-gradient(120deg, {NAVY} 0%, {AZUL} 100%);
        padding: 28px 34px; border-radius: 14px; margin-bottom: 18px;
        border-bottom: 5px solid {AMARILLO};
    }}
    .banner h1 {{ color: #fff !important; margin: 0; font-size: 2rem; }}
    .banner p {{ color: {AMARILLO} !important; margin: 4px 0 0; font-size: 1rem; }}
    [data-testid="stMetric"] {{
        background: #fff; border-left: 6px solid {NARANJA}; border-radius: 10px;
        padding: 14px 20px; box-shadow: 0 2px 10px rgba(22,17,94,.12);
    }}
    [data-testid="stMetric"] * {{ color: {NAVY} !important; }}
    button[data-baseweb="tab"] {{ color: {NAVY}; }}
    button[data-baseweb="tab"][aria-selected="true"] {{ color: {NARANJA}; font-weight: 700; }}
    div[data-baseweb="tab-highlight"] {{ background-color: {NARANJA}; }}
    .nota {{
        background: #fff; border-left: 5px solid {AMARILLO}; border-radius: 8px;
        padding: 12px 18px; color: {NAVY}; box-shadow: 0 2px 8px rgba(22,17,94,.10);
    }}
    .rank {{ margin-bottom: 14px; color: {NAVY}; }}
    .rank .fila {{ display: flex; justify-content: space-between; font-size: .9rem; font-weight: 600; }}
    .rank .pista {{ background: #E3DFF7; border-radius: 8px; height: 12px; margin-top: 4px; }}
    .rank .barra {{ height: 12px; border-radius: 8px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

df = pd.read_csv(RUTA)
df = df.rename(columns=lambda c: str(c).strip())


# ───────────────────────── Utilidades con pandas ─────────────────────────
def texto(s):
    return s.astype("string").str.strip().fillna("(Sin valor)")


def ordenar(valores):
    s = pd.Series(list(valores), dtype="string")
    n = pd.to_numeric(s.str.extract(r"(\d+)")[0], errors="coerce")
    orden = pd.DataFrame({"n": n, "t": s.str.lower()}).sort_values(["n", "t"], na_position="last")
    return s.loc[orden.index].tolist()


def es_rango(s):
    if pd.api.types.is_datetime64_any_dtype(s):
        return True
    return pd.api.types.is_numeric_dtype(s) and not pd.api.types.is_bool_dtype(s) and s.nunique() > MAX_CAT


@st.cache_data(show_spinner="Preparando datos…")
def preparar(d):
    utiles = [
        c for c in d.columns
        if d[c].nunique(dropna=False) > 1 and not any(x in c.upper() for x in EXCLUIR)
    ]
    rangos = [c for c in utiles if c != COL and es_rango(d[c])]
    cats = [COL] + [c for c in utiles if c != COL and c not in rangos and d[c].nunique() <= MAX_CAT]
    T = d[cats].apply(texto)
    idx = pd.Series("", index=d.index, dtype="string")
    for c in d.columns:
        idx = idx + " " + d[c].astype("string").fillna("")
    return cats, rangos, T, idx.str.lower()


@st.cache_data
def a_csv(d):
    return d.to_csv(index=False).encode("utf-8-sig")


def reiniciar():
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]


# ───────────────────────── Componentes visuales ─────────────────────────
def grafico_barras(vc):
    """Barras horizontales nativas: la mayor en naranja y el resto en azul."""
    d = vc.head(TOP).rename_axis("Categoría").reset_index(name="Estudiantes")
    d["Mayor"] = d["Estudiantes"].where(d.index == 0, 0)
    d["Resto"] = d["Estudiantes"].where(d.index != 0, 0)
    st.bar_chart(
        d, x="Categoría", y=["Mayor", "Resto"],
        color=[NARANJA, AZUL], horizontal=True, sort=False,
        height=max(220, 34 * len(d)), x_label="", y_label="Estudiantes",
    )


def ranking(vc):
    """Top 4 con barras de progreso (HTML) usando la paleta."""
    total = vc.sum()
    html = "<div class='rank'>"
    for i, (nombre, n) in enumerate(vc.head(4).items()):
        pct = n / total
        html += (
            f"<div class='fila'><span>{nombre}</span><span>{n:,} · {pct:.1%}</span></div>"
            f"<div class='pista'><div class='barra' style='width:{pct * 100:.1f}%;background:{PALETA[i]}'></div></div>"
            f"<div style='height:12px'></div>"
        )
    return html + "</div>"


INTROS = [
    "La categoría {c} ayuda a entender cómo se distribuye la matrícula.",
    "Con {c} puedes identificar rápidamente dónde se concentra la población estudiantil.",
    "{c} es una variable clave para analizar el perfil de los estudiantes matriculados.",
    "Este análisis de {c} muestra el peso de cada grupo dentro de la institución.",
    "Observar {c} permite detectar patrones y diferencias entre grupos de estudiantes.",
]


def descripcion(c, vc):
    intro = random.choice(INTROS).format(c=c.title())
    return f"{intro} Predomina <b>{vc.index[0]}</b> con {vc.iloc[0]:,} registros ({vc.iloc[0] / vc.sum():.1%})."


# ───────────────────────── Filtros entrelazados (barra lateral oculta) ─────────────────────────
cats, rangos, T, indice = preparar(df)
activos = []

with st.sidebar:
    st.header("Filtros")
    st.button("🔄 Reiniciar filtros", on_click=reiniciar, width="stretch")

    q = st.text_input("🔎 Buscar en todo el DataFrame", key="f_busqueda").strip().lower()
    base = indice.str.contains(q, regex=False) if q else pd.Series(True, index=df.index)
    if q:
        activos.append(f"Búsqueda: “{q}”")

    if rangos:
        with st.expander("📏 Rangos de números y fechas"):
            for c in rangos:
                s, key = df[c], f"f_{c}"
                if s.dropna().empty or s.min() == s.max():
                    continue
                if pd.api.types.is_datetime64_any_dtype(s):
                    lo, hi = s.min().date(), s.max().date()
                    r = st.date_input(c, (lo, hi), min_value=lo, max_value=hi, key=key)
                    if len(r) == 2 and tuple(r) != (lo, hi):
                        base &= (s >= pd.Timestamp(r[0])) & (s < pd.Timestamp(r[1]) + pd.Timedelta(days=1))
                        activos.append(f"{c}: {r[0]} → {r[1]}")
                else:
                    tipo = int if pd.api.types.is_integer_dtype(s) else float
                    lo, hi = tipo(s.min()), tipo(s.max())
                    r = st.slider(c, lo, hi, (lo, hi), key=key)
                    if r != (lo, hi):
                        base &= s.between(*r)
                        activos.append(f"{c}: {r[0]:,} – {r[1]:,}")

    def sin(c):
        """Máscara con todos los filtros activos excepto el de la columna c."""
        m = base.copy()
        for k in cats:
            if k != c and (sel := st.session_state.get(f"f_{k}")):
                m &= T[k].isin(sel)
        return m

    # Quita selecciones que dejaron de ser válidas
    if any(st.session_state.get(f"f_{c}") for c in cats):
        for _ in range(len(cats) + 1):
            cambio = False
            for c in cats:
                validos = set(T.loc[sin(c), c].unique())
                actual = st.session_state.get(f"f_{c}", [])
                ok = [v for v in actual if v in validos]
                if ok != actual:
                    st.session_state[f"f_{c}"] = ok
                    cambio = True
            if not cambio:
                break

    for c in cats:
        cnt = T.loc[sin(c), c].value_counts()
        st.multiselect(
            c.title(),
            options=ordenar(cnt.index),
            format_func=lambda x, cnt=cnt: f"{x}  ({cnt[x]:,})",
            placeholder="Todos (sin filtrar)",
            key=f"f_{c}",
        )
        if sel := st.session_state.get(f"f_{c}"):
            activos.append(f"{c}: {', '.join(sel)}")

mascara = sin(None)
df_f = df[mascara]

# ───────────────────────── Dashboard ─────────────────────────
st.markdown(
    """
    <div class="banner">
        <h1>Dashboard de Estudiantes Matriculados</h1>
        <p>Institución Universitaria Colegio Mayor de Antioquia</p>
    </div>
    """,
    unsafe_allow_html=True,
)

m1, m2, m3 = st.columns(3)
m1.metric("Estudiantes (filas)", f"{len(df_f):,}", f"de {len(df):,}", delta_color="off")
m2.metric("% del total", f"{len(df_f) / max(len(df), 1):.1%}")
m3.metric("Programas distintos", f"{T.loc[mascara, COL].nunique():,}")

st.caption("**Filtros activos:** " + "  ·  ".join(activos) if activos else "Sin filtros activos.")

if df_f.empty:
    st.warning("Ninguna fila coincide con los filtros.")
    st.stop()

# Una pestaña por categoría
for tab, c in zip(st.tabs([c.title() for c in cats]), cats):
    with tab:
        vc = T.loc[mascara, c].value_counts()
        st.markdown(f"#### Distribución por {c.title()} · {len(vc)} valores")
        izq, der = st.columns([2, 1])
        with izq:
            grafico_barras(vc)
            if len(vc) > TOP:
                st.caption(f"Se muestran los {TOP} más frecuentes.")
        with der:
            st.markdown("**Top 4**")
            st.markdown(ranking(vc), unsafe_allow_html=True)
        st.markdown(f'<div class="nota">{descripcion(c, vc)}</div>', unsafe_allow_html=True)

# Única tabla, oculta
with st.expander("📋 Ver tabla de datos", expanded=False):
    st.dataframe(df_f, width="stretch", hide_index=True)
    st.download_button("⬇️ Descargar CSV", a_csv(df_f), "datos_filtrados.csv", "text/csv")