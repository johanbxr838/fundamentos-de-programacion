import re
import unicodedata
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------
# 1. CONFIGURACIÓN
# -----------------------------------------

st.set_page_config(
    page_title="Salud Mental en Adolescentes",
    page_icon="📊",
    layout="wide"
)

ROJO = "#E00000"
AZUL = "#2391FF"
MORADO = "#6C63FF"
FONDO = "#F4F7FB"

st.markdown(
    """
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #172033;
        margin-bottom: 0;
    }

    .subtitle {
        color: #718096;
        font-size: 15px;
        margin-bottom: 20px;
    }

    .metric-card {
        background: white;
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #E5EAF2;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    }

    .metric-label {
        color: #718096;
        font-size: 14px;
        font-weight: 600;
    }

    .metric-value {
        color: #172033;
        font-size: 29px;
        font-weight: 800;
        margin-top: 7px;
    }

    /* Teoría principal integrada por subtema */
    .theory-card {
        background: white;
        border-left: 6px solid #6C63FF;
        border-radius: 14px;
        padding: 20px 24px;
        border-top: 1px solid #E5EAF2;
        border-right: 1px solid #E5EAF2;
        border-bottom: 1px solid #E5EAF2;
        box-shadow: 0 4px 14px rgba(23, 32, 51, 0.05);
        margin: 12px 0 22px 0;
    }

    .theory-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 10px;
    }

    .theory-tag {
        background: #EEF0FF;
        color: #4A3AFF;
        font-weight: 700;
        font-size: 12px;
        padding: 4px 12px;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }

    .theory-stat {
        background: #F4F7FB;
        color: #172033;
        font-weight: 700;
        font-size: 12.5px;
        padding: 4px 12px;
        border-radius: 999px;
        border: 1px solid #DCE3EE;
    }

    .theory-body {
        color: #344054;
        font-size: 14.5px;
        line-height: 1.65;
        margin: 0;
    }

    /* Tarjetas resumen superiores */
    .tarjetas {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 20px;
        margin: 20px 0 25px 0;
    }
    .tarjeta {
        border-radius: 18px;
        padding: 22px 16px;
        text-align: center;
        color: white;
        box-shadow: 0 6px 16px rgba(0,0,0,0.18);
        transition: transform 0.2s ease;
    }
    .tarjeta:hover { transform: translateY(-5px); }
    .tarjeta .icono { font-size: 36px; margin-bottom: 6px; }
    .tarjeta h3 { color: white !important; font-size: 17px; margin: 0 0 8px 0; }
    .tarjeta p  { font-size: 13.5px; line-height: 1.45; margin: 0; color: white !important; }

    .c1 { background: linear-gradient(135deg, #6C63FF, #4A3AFF); }
    .c2 { background: linear-gradient(135deg, #FF6B6B, #E63946); }
    .c3 { background: linear-gradient(135deg, #F7971E, #FFB347); }
    .c4 { background: linear-gradient(135deg, #11998E, #38EF7D); }

    @media (max-width: 1000px) {
        .tarjetas { grid-template-columns: repeat(2, 1fr); }
    }

    /* Barra superior de pestañas tipo selector bajo demanda */
    div[data-testid="stRadio"] > div[role="radiogroup"] {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }

    div[data-testid="stRadio"] > div[role="radiogroup"] > label {
        background-color: white;
        border: 1px solid #DCE3EE;
        border-radius: 10px;
        padding: 10px 18px;
        font-weight: 600;
        color: #172033;
        cursor: pointer;
    }

    div[data-testid="stRadio"] > div[role="radiogroup"] > label[data-checked="true"] {
        background-color: #E00000;
        color: white;
        border-color: #E00000;
    }

    div[data-baseweb="tab-list"] {
        gap: 10px;
        flex-wrap: wrap;
    }

    button[data-baseweb="tab"] {
        background-color: white;
        border-radius: 9px;
        padding: 10px 18px;
        font-weight: 600;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #E00000;
        color: white;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
    }

    div.stButton > button {
        border-radius: 8px;
    }

    h1, h2, h3 {
        color: #172033;
    }

    .stDownloadButton button {
        background-color: #2391FF;
        color: white;
        border-radius: 9px;
        border: none;
        font-weight: 600;
    }
</style>
""",
    unsafe_allow_html=True,
)


# -----------------------------------------
# 2. ENCABEZADO Y TARJETAS (PANTALLA PRINCIPAL)
# -----------------------------------------

st.markdown(
    '<p class="main-title">📊 Salud Mental en Adolescentes</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Análisis de datos sobre la salud mental en adolescentes | Haz clic en una pestaña superior para desplegar su contenido</p>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="tarjetas">
        <div class="tarjeta c1">
            <div class="icono">🧠</div>
            <h3>Salud mental y rutina</h3>
            <p>Evalúa el bienestar psicológico de jóvenes de 13 a 19 años frente a su rutina diaria y hábitos digitales.</p>
        </div>
        <div class="tarjeta c2">
            <div class="icono">📊</div>
            <h3>Condiciones clave</h3>
            <p>Estrés (prom. 5.60/10), ansiedad (prom. 5.16/10) y riesgo de depresión (bajo, medio y alto).</p>
        </div>
        <div class="tarjeta c3">
            <div class="icono">⚠️</div>
            <h3>Causas principales</h3>
            <p>Uso excesivo de redes, bajo rendimiento académico, poco sueño y baja actividad física.</p>
        </div>
        <div class="tarjeta c4">
            <div class="icono">🔍</div>
            <h3>Comparación por riesgo</h3>
            <p>A mayor riesgo de depresión: más redes (2.97 a 6.60 h), menos sueño (6.85 a 5.23 h) y menor rendimiento.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

RUTA = "Teen_Mental_Health_Dataset.csv"


# -----------------------------------------
# 3. CARGAR DATOS
# -----------------------------------------

@st.cache_data
def cargar_datos(ruta):
    datos = pd.read_csv(ruta, encoding="utf-8-sig")
    datos.columns = datos.columns.str.strip()
    return datos


df = cargar_datos(RUTA)


# -----------------------------------------
# 4. NORMALIZAR COLUMNAS
# -----------------------------------------

def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )
    return re.sub(r"[^A-Z0-9]", "", texto.upper())


# -----------------------------------------
# 5. TODAS LAS COLUMNAS DEL DATASET
# -----------------------------------------

columnas_requeridas = {
    "Edad": ["AGE"],
    "Género": ["GENDER"],
    "Horas diarias en redes sociales": ["DAILY_SOCIAL_MEDIA_HOURS"],
    "Plataforma de uso": ["PLATFORM_USAGE"],
    "Horas de sueño": ["SLEEP_HOURS"],
    "Pantalla antes de dormir": ["SCREEN_TIME_BEFORE_SLEEP"],
    "Rendimiento académico": ["ACADEMIC_PERFORMANCE"],
    "Actividad física": ["PHYSICAL_ACTIVITY"],
    "Nivel de interacción social": ["SOCIAL_INTERACTION_LEVEL"],
    "Nivel de estrés": ["STRESS_LEVEL"],
    "Nivel de ansiedad": ["ANXIETY_LEVEL"],
    "Riesgo de depresión": ["DEPRESSION_RISK"],
}

columnas_normalizadas = {
    normalizar(col): col for col in df.columns
}

columnas = {}

for nombre, alternativas in columnas_requeridas.items():
    encontrada = None
    for alternativa in alternativas:
        clave = normalizar(alternativa)
        if clave in columnas_normalizadas:
            encontrada = columnas_normalizadas[clave]
            break

    if encontrada is None:
        st.error(f"No se encontró la columna: {nombre}")
        st.write("Columnas disponibles:", df.columns.tolist())
        st.stop()

    columnas[nombre] = encontrada


# -----------------------------------------
# 6. PREPARAR CATEGORÍAS PARA FILTROS Y GRÁFICOS
# -----------------------------------------

def convertir_a_categoria(serie, clave_logica):
    if clave_logica == "Edad":
        return serie.fillna("(Sin valor)").astype(int).astype(str) + " años"
    elif clave_logica == "Horas diarias en redes sociales":
        return pd.cut(
            serie,
            bins=[0, 2, 4, 6, 8, 24],
            labels=["0–2 h", "2–4 h", "4–6 h", "6–8 h", "8+ h"],
            include_lowest=True
        ).astype(str)
    elif clave_logica == "Horas de sueño":
        return pd.cut(
            serie,
            bins=[0, 5, 6, 7, 8, 24],
            labels=["< 5 h", "5–6 h", "6–7 h", "7–8 h", "8+ h"],
            include_lowest=True
        ).astype(str)
    elif clave_logica == "Pantalla antes de dormir":
        return pd.cut(
            serie,
            bins=[0, 1, 2, 3, 24],
            labels=["0–1 h", "1–2 h", "2–3 h", "3+ h"],
            include_lowest=True
        ).astype(str)
    elif clave_logica == "Rendimiento académico":
        return pd.cut(
            serie,
            bins=[0, 2.5, 3.0, 3.5, 4.0],
            labels=["Bajo (< 2.5)", "Medio (2.5–3.0)", "Bueno (3.0–3.5)", "Alto (3.5–4.0)"],
            include_lowest=True
        ).astype(str)
    elif clave_logica == "Actividad física":
        return pd.cut(
            serie,
            bins=[-0.1, 0.5, 1.0, 1.5, 2.5],
            labels=["0–0.5 h/d", "0.5–1.0 h/d", "1.0–1.5 h/d", "1.5–2.0 h/d"],
            include_lowest=True
        ).astype(str)
    elif clave_logica in ["Nivel de estrés", "Nivel de ansiedad"]:
        return "Nivel " + serie.fillna("(Sin valor)").astype(int).astype(str)
    else:
        return serie.fillna("(Sin valor)").astype(str).str.strip()


df_cat = pd.DataFrame(index=df.index)
for nombre, col_real in columnas.items():
    df_cat[nombre] = convertir_a_categoria(df[col_real], nombre)

filtros = list(columnas.keys())


# -----------------------------------------
# 7. FILTROS LATERALES ENTRELAZADOS (TODAS LAS COLUMNAS)
# -----------------------------------------

st.sidebar.markdown("## 🔎 Panel de filtros entrelazados")
st.sidebar.caption(
    "Cada filtro actualiza dinámicamente las opciones disponibles según las demás selecciones."
)

for nombre in filtros:
    clave = f"filtro_{nombre}"
    if clave not in st.session_state:
        st.session_state[clave] = []


def aplicar_filtros(datos_cat, excluir=None):
    mascara = pd.Series(True, index=datos_cat.index)
    for nombre in filtros:
        if nombre == excluir:
            continue
        seleccion = st.session_state[f"filtro_{nombre}"]
        if seleccion:
            mascara = mascara & datos_cat[nombre].isin(seleccion)
    return mascara


for nombre in filtros:
    clave = f"filtro_{nombre}"
    mascara_opciones = aplicar_filtros(df_cat, excluir=nombre)
    opciones = sorted(
        df_cat.loc[mascara_opciones, nombre].dropna().unique().tolist()
    )

    st.session_state[clave] = [
        valor for valor in st.session_state[clave] if valor in opciones
    ]

    st.sidebar.multiselect(
        nombre,
        options=opciones,
        key=clave,
        placeholder="Todos"
    )

if st.sidebar.button("🔄 Restablecer todos los filtros", use_container_width=True):
    for nombre in filtros:
        st.session_state[f"filtro_{nombre}"] = []
    st.rerun()


# -----------------------------------------
# 8. DATOS FILTRADOS
# -----------------------------------------

mascara_final = aplicar_filtros(df_cat)
df_filtrado = df.loc[mascara_final].copy()
df_cat_filtrado = df_cat.loc[mascara_final].copy()


# -----------------------------------------
# 9. RESUMEN GENERAL (PANTALLA PRINCIPAL)
# -----------------------------------------

st.markdown("## Resumen general")

c1, c2, c3 = st.columns(3)

metricas = [
    ("Adolescentes filtrados", len(df_filtrado), ROJO),
    ("Total de registros", len(df), AZUL),
    (
        "Riesgo alto de depresión",
        int((df_filtrado[columnas["Riesgo de depresión"]].astype(str).str.lower() == "high").sum()),
        ROJO
    )
]

for col, (titulo, valor, color) in zip([c1, c2, c3], metricas):
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{titulo}</div>
                <div class="metric-value" style="color:{color}">
                    {valor:,}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# -----------------------------------------
# 10. TEORÍA PRINCIPAL UNIFICADA POR CATEGORÍA
# -----------------------------------------

teoria_unificada_categorias = {
    "Edad": {
        "etiqueta": "Demografía · Impacto mínimo aislado",
        "dato": "13 a 19 años (prom. 15.98)",
        "texto": "Variable demográfica discreta (13 a 19 años). En este dataset es un factor de impacto mínimo frente a los niveles de estrés, ansiedad o depresión, pero ubica la etapa evolutiva del joven; aunque la adolescencia abarca cambios madurativos progresivos, la edad por sí sola no determina el malestar si no se acompaña de hábitos diarios críticos."
    },
    "Género": {
        "etiqueta": "Demografía · Composición muestral",
        "dato": "50.2% mujeres · 49.8% hombres",
        "texto": "Variable categórica nominal. Permite contextualizar la composición de la muestra y observar si la distribución de hábitos y bienestar emocional se mantiene equilibrada entre grupos; contar con proporciones equilibradas garantiza que los patrones observados representen a toda la muestra y no a un solo grupo."
    },
    "Horas diarias en redes sociales": {
        "etiqueta": "Detonante digital · Desplazamiento del tiempo",
        "dato": "Bajo: 2.97 h → Alto: 6.60 h/día",
        "texto": "Detonante digital clave: a mayor tiempo en redes aumentan estrés y ansiedad. En riesgo bajo de depresión promedia 2.97 h/día, sube a 5.42 h en riesgo medio y llega a 6.60 h en riesgo alto; bajo la lógica del desplazamiento del tiempo y la sobrecarga atencional, cada hora extra compite con el descanso y el estudio y suma estímulos constantes."
    },
    "Plataforma de uso": {
        "etiqueta": "Ecosistema digital · Impacto mínimo aislado",
        "dato": "4 categorías (~25% c/u)",
        "texto": "Variable categórica nominal (Instagram, TikTok, Both, Other). En estos registros la plataforma específica por sí sola muestra un impacto mínimo en comparación con la cantidad de horas y el hábito acumulado; más allá del nombre de la aplicación, el volumen diario y la continuidad del uso pesan más sobre el desgaste."
    },
    "Horas de sueño": {
        "etiqueta": "Hábito restaurador · Regulación emocional",
        "dato": "Bajo: 6.85 h → Alto: 5.23 h",
        "texto": "Relación inversa marcada con el malestar: quienes tienen riesgo bajo de depresión duermen en promedio 6.85 h, frente a 5.78 h en riesgo medio y 5.23 h en riesgo alto; el sueño restaura los circuitos de regulación afectiva y atención, por lo que dormir poco eleva la reactividad emocional y dificulta manejar la presión diaria."
    },
    "Pantalla antes de dormir": {
        "etiqueta": "Higiene nocturna · Rutina previa al descanso",
        "dato": "Promedio general: 1.71 h",
        "texto": "Mide el tiempo de pantalla previo al descanso; aunque en este dataset su efecto aislado es menor que el de las horas totales de sueño o redes, se vincula con la rutina nocturna y suele acompañar hábitos que retrasan el cierre del día y reducen las horas efectivas de sueño."
    },
    "Rendimiento académico": {
        "etiqueta": "Desempeño escolar · Relación inversa fuerte",
        "dato": "Bajo: 3.31 → Alto: 2.28",
        "texto": "Escala de 2.0 a 4.0 con fuerte relación inversa frente al deterioro emocional: promedia 3.31 en riesgo bajo de depresión, baja a 2.62 en riesgo medio y cae a 2.28 en riesgo alto; el bajo rendimiento académico se asocia con presión escolar, frustración y menor autoeficacia percibida, reforzando el malestar emocional."
    },
    "Actividad física": {
        "etiqueta": "Hábito protector · Relación inversa moderada",
        "dato": "Bajo: 1.09 h/d → Alto: 0.84 h/d",
        "texto": "Relación inversa moderada: el ejercicio diario pasa de 1.09 h/día en riesgo bajo de depresión a 0.94 h/día en riesgo medio y 0.84 h/día en riesgo alto; moverse favorece la descarga de tensión corporal y el bienestar general, aunque su efecto en este dataset es moderado frente a redes, sueño y rendimiento."
    },
    "Nivel de interacción social": {
        "etiqueta": "Vínculo social · Impacto mínimo aislado",
        "dato": "Low · Medium · High",
        "texto": "Variable categórica ordinal (low, medium, high). En este conjunto de datos su variación aislada tiene un impacto mínimo frente a factores como el sueño, el rendimiento académico o las horas de redes, ya que la interacción social por sí sola no compensa cuando se acumulan privación de sueño, sobrecarga digital y dificultades académicas."
    },
    "Nivel de estrés": {
        "etiqueta": "Condición psicológica · Tensión y sobrecarga",
        "dato": "Prom. 5.60 · Bajo: 3.17 → Alto: 9.11",
        "texto": "Tensión física o emocional ante exigencias y sobrecarga de estímulos (escala 1 a 10; promedio general 5.60). Sube de 3.17 en riesgo bajo de depresión a 7.16 en riesgo medio y 9.11 en riesgo alto; cuando se sostiene en el tiempo, actúa como puente hacia la ansiedad elevada y agrava el deterioro del bienestar."
    },
    "Nivel de ansiedad": {
        "etiqueta": "Condición psicológica · Activación y amenaza percibida",
        "dato": "Prom. 5.16 · Bajo: 2.87 → Alto: 8.49",
        "texto": "Respuesta emocional ante amenaza o peligro percibido (escala 1 a 10; promedio general 5.16). Pasa de 2.87 en riesgo bajo de depresión a 6.65 en riesgo medio y 8.49 en riesgo alto; la ansiedad sostenida incrementa la preocupación anticipatoria y el agotamiento mental, especialmente cuando coincide con altos niveles de estrés."
    },
    "Riesgo de depresión": {
        "etiqueta": "Indicador de desenlace · Efecto acumulativo",
        "dato": "Low (50.6%) · Medium (26.0%) · High (23.4%)",
        "texto": "Indicador categórico de riesgo (low, medium, high) que sintetiza la vulnerabilidad emocional cuando coinciden menos horas de sueño, menor rendimiento académico, mayor uso de redes y puntajes altos de estrés y ansiedad; bajo el efecto acumulativo, el riesgo alto se potencia al sumarse varios factores desfavorables y la retroalimentación clínica entre estrés y ansiedad."
    },
}


def render_bloque_teoria_principal(etiqueta, dato, texto_principal):
    st.markdown(
        f"""
        <div class="theory-card">
            <div class="theory-header">
                <span class="theory-tag">{etiqueta}</span>
                <span class="theory-stat">{dato}</span>
            </div>
            <p class="theory-body">{texto_principal}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# -----------------------------------------
# 11. FUNCIONES PARA CREAR GRÁFICOS
# -----------------------------------------

def crear_grafico(serie_cat):
    frecuencias = (
        serie_cat
        .value_counts()
        .reset_index()
    )
    frecuencias.columns = ["Categoría", "Cantidad"]
    frecuencias = frecuencias.sort_values("Cantidad", ascending=True)

    total = frecuencias["Cantidad"].sum()
    frecuencias["Porcentaje"] = (
        frecuencias["Cantidad"] / total * 100
    ).round(1)

    fig = px.bar(
        frecuencias,
        x="Cantidad",
        y="Categoría",
        orientation="h",
        text="Cantidad",
        color="Porcentaje",
        color_continuous_scale=[AZUL, ROJO],
        hover_data={
            "Cantidad": True,
            "Porcentaje": True
        }
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(size=12, color="#344054"),
        marker_line_width=0,
        cliponaxis=False
    )

    fig.update_layout(
        height=max(340, len(frecuencias) * 42),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", color="#344054", size=12),
        margin=dict(l=20, r=55, t=30, b=30),
        xaxis=dict(
            title="Cantidad de registros",
            showgrid=True,
            gridcolor="#EDF1F7",
            zeroline=False
        ),
        yaxis=dict(
            title="",
            showgrid=False,
            automargin=True
        ),
        coloraxis_showscale=False,
        showlegend=False,
        bargap=0.35
    )

    return fig, frecuencias


def crear_grafico_comparacion(datos_num, col_riesgo, col_metrica, titulo_metrica, unidad):
    orden_riesgo = ["low", "medium", "high"]
    etiquetas_riesgo = {"low": "Riesgo Bajo", "medium": "Riesgo Medio", "high": "Riesgo Alto"}

    resumen = (
        datos_num.groupby(col_riesgo)[col_metrica]
        .mean()
        .reindex(orden_riesgo)
        .dropna()
        .reset_index()
    )
    resumen["Riesgo"] = resumen[col_riesgo].map(etiquetas_riesgo)
    resumen[col_metrica] = resumen[col_metrica].round(2)

    fig = px.bar(
        resumen,
        x="Riesgo",
        y=col_metrica,
        text=col_metrica,
        color=col_metrica,
        color_continuous_scale=[AZUL, ROJO],
        labels={col_metrica: f"{titulo_metrica} ({unidad})"}
    )

    fig.update_traces(
        textposition="outside",
        texttemplate=f"%{{text}} {unidad}",
        textfont=dict(size=12, color="#344054"),
        marker_line_width=0,
        cliponaxis=False
    )

    fig.update_layout(
        title=dict(text=titulo_metrica, x=0.02, font=dict(size=15, color="#172033")),
        height=340,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Arial", color="#344054", size=12),
        margin=dict(l=20, r=20, t=45, b=30),
        xaxis=dict(title="", showgrid=False),
        yaxis=dict(title=unidad, showgrid=True, gridcolor="#EDF1F7", zeroline=False),
        coloraxis_showscale=False,
        showlegend=False
    )

    return fig


def render_subtema_categoria(nombre_col, datos_cat_sub, total_filtrados):
    info = teoria_unificada_categorias[nombre_col]
    st.markdown(f"### {nombre_col}")
    render_bloque_teoria_principal(
        info["etiqueta"],
        info["dato"],
        info["texto"]
    )

    fig, frecuencias = crear_grafico(datos_cat_sub[nombre_col])
    predominante = frecuencias.sort_values("Cantidad", ascending=False).iloc[0]

    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric("Registros mostrados", f"{total_filtrados:,}")
    with m2:
        st.metric("Categorías activas", f"{len(frecuencias):,}")
    with m3:
        st.metric("Categoría predominante", str(predominante["Categoría"])[:28])

    st.plotly_chart(fig, use_container_width=True)


# -----------------------------------------
# 12. ACCESO SUPERIOR A PESTAÑAS (SOLO SE MUESTRAN AL CLICAR)
# -----------------------------------------

st.markdown("## Pestañas temáticas (haz clic para desplegar)")

OPCION_INICIAL = "— Selecciona una pestaña para desplegar —"
PESTANA_1 = "📱 Contexto, perfil y entorno digital"
PESTANA_2 = "🌙 Sueño, rendimiento y hábitos de vida"
PESTANA_3 = "🧠 Condiciones emocionales y riesgo de depresión"

pestana_activa = st.radio(
    "Selecciona el tema que deseas explorar:",
    options=[OPCION_INICIAL, PESTANA_1, PESTANA_2, PESTANA_3],
    index=0,
    horizontal=True,
    label_visibility="collapsed"
)

if pestana_activa == OPCION_INICIAL:
    st.info("Selecciona una pestaña en la parte superior para ver sus subpestañas, teoría integrada y gráficas.")

elif pestana_activa == PESTANA_1:
    if df_filtrado.empty:
        st.warning("No hay registros disponibles para la combinación actual de filtros.")
    else:
        sub1_1, sub1_2, sub1_3, sub1_4, sub1_5 = st.tabs([
            "1. Enfoque general y redes vs. riesgo",
            "2. Edad",
            "3. Género",
            "4. Horas diarias en redes",
            "5. Plataforma de uso"
        ])

        with sub1_1:
            st.subheader("Salud mental adolescente vinculada a hábitos digitales y estilo de vida")
            render_bloque_teoria_principal(
                "Enfoque integral · Desplazamiento del tiempo",
                "Redes: 2.97 h (bajo) → 6.60 h (alto)",
                "El conjunto de datos evalúa el bienestar psicológico de jóvenes entre 13 y 19 años frente a su rutina diaria (exposición a redes sociales, pantallas antes de dormir, horas de sueño, rendimiento académico, actividad física e interacción social). El uso excesivo de redes sociales es un detonante clave que pasa de 2.97 h/día en riesgo bajo de depresión a 5.42 h/día en riesgo medio y 6.60 h/día en riesgo alto; bajo la lógica del desplazamiento del tiempo y la sobrecarga atencional, dedicar más horas diarias a redes compite con el descanso y el estudio y suma estímulos constantes."
            )
            st.plotly_chart(
                crear_grafico_comparacion(
                    df_filtrado,
                    columnas["Riesgo de depresión"],
                    columnas["Horas diarias en redes sociales"],
                    "Comparación: Horas diarias en redes vs. Riesgo de depresión",
                    "h/día"
                ),
                use_container_width=True
            )

        with sub1_2:
            render_subtema_categoria("Edad", df_cat_filtrado, len(df_filtrado))

        with sub1_3:
            render_subtema_categoria("Género", df_cat_filtrado, len(df_filtrado))

        with sub1_4:
            render_subtema_categoria("Horas diarias en redes sociales", df_cat_filtrado, len(df_filtrado))

        with sub1_5:
            render_subtema_categoria("Plataforma de uso", df_cat_filtrado, len(df_filtrado))

elif pestana_activa == PESTANA_2:
    if df_filtrado.empty:
        st.warning("No hay registros disponibles para la combinación actual de filtros.")
    else:
        sub2_1, sub2_2, sub2_3, sub2_4, sub2_5 = st.tabs([
            "1. Comparación de causas y hábitos",
            "2. Horas de sueño",
            "3. Pantalla antes de dormir",
            "4. Rendimiento académico",
            "5. Actividad física"
        ])

        with sub2_1:
            st.subheader("Causas por las que se generan estas condiciones y comparación")
            render_bloque_teoria_principal(
                "Comparación de causas · Impacto diferencial y regulación",
                "Sueño: 6.85 → 5.23 h · Rend.: 3.31 → 2.28",
                "Al comparar las causas frente al riesgo de depresión se observa que la privación de sueño baja de 6.85 h (riesgo bajo) a 5.23 h (riesgo alto), el rendimiento académico cae de 3.31 a 2.28 y la actividad física pasa de 1.09 h/día a 0.84 h/día, mientras que factores aislados como edad, plataforma específica o interacción social tienen impacto mínimo; el sueño insuficiente y las dificultades académicas merman la regulación emocional y la atención, y la menor actividad física reduce un apoyo moderado frente a la tensión."
            )
            c_a, c_b, c_c = st.columns(3)
            with c_a:
                st.plotly_chart(
                    crear_grafico_comparacion(
                        df_filtrado,
                        columnas["Riesgo de depresión"],
                        columnas["Horas de sueño"],
                        "Sueño vs. Riesgo de depresión",
                        "h"
                    ),
                    use_container_width=True
                )
            with c_b:
                st.plotly_chart(
                    crear_grafico_comparacion(
                        df_filtrado,
                        columnas["Riesgo de depresión"],
                        columnas["Rendimiento académico"],
                        "Rendimiento vs. Riesgo de depresión",
                        "pts"
                    ),
                    use_container_width=True
                )
            with c_c:
                st.plotly_chart(
                    crear_grafico_comparacion(
                        df_filtrado,
                        columnas["Riesgo de depresión"],
                        columnas["Actividad física"],
                        "Actividad física vs. Riesgo de depresión",
                        "h/d"
                    ),
                    use_container_width=True
                )

        with sub2_2:
            render_subtema_categoria("Horas de sueño", df_cat_filtrado, len(df_filtrado))

        with sub2_3:
            render_subtema_categoria("Pantalla antes de dormir", df_cat_filtrado, len(df_filtrado))

        with sub2_4:
            render_subtema_categoria("Rendimiento académico", df_cat_filtrado, len(df_filtrado))

        with sub2_5:
            render_subtema_categoria("Actividad física", df_cat_filtrado, len(df_filtrado))

elif pestana_activa == PESTANA_3:
    if df_filtrado.empty:
        st.warning("No hay registros disponibles para la combinación actual de filtros.")
    else:
        sub3_1, sub3_2, sub3_3, sub3_4, sub3_5 = st.tabs([
            "1. Condiciones clínicas y efecto acumulativo",
            "2. Interacción social",
            "3. Nivel de estrés",
            "4. Nivel de ansiedad",
            "5. Riesgo de depresión"
        ])

        with sub3_1:
            st.subheader("Condiciones que aparecen en la base de datos y efecto acumulativo")
            render_bloque_teoria_principal(
                "Condiciones y retroalimentación · Efecto acumulativo",
                "Estrés: 3.17 → 9.11 · Ansiedad: 2.87 → 8.49",
                "1. Estrés: tensión física o emocional ante exigencias y sobrecarga (promedio general 5.60; sube de 3.17 en riesgo bajo a 9.11 en riesgo alto). 2. Ansiedad: respuesta emocional ante amenaza o preocupación (promedio general 5.16; sube de 2.87 en riesgo bajo a 8.49 en riesgo alto). 3. Depresión: estado de ánimo afectado (tristeza, pérdida de interés, fatiga); existe retroalimentación clínica y un efecto acumulativo cuando se suman más redes, menos sueño y menor rendimiento académico."
            )
            e_izq, e_der = st.columns(2)
            with e_izq:
                st.plotly_chart(
                    crear_grafico_comparacion(
                        df_filtrado,
                        columnas["Riesgo de depresión"],
                        columnas["Nivel de estrés"],
                        "Estrés promedio según Riesgo de depresión",
                        "/10"
                    ),
                    use_container_width=True
                )
            with e_der:
                st.plotly_chart(
                    crear_grafico_comparacion(
                        df_filtrado,
                        columnas["Riesgo de depresión"],
                        columnas["Nivel de ansiedad"],
                        "Ansiedad promedio según Riesgo de depresión",
                        "/10"
                    ),
                    use_container_width=True
                )

        with sub3_2:
            render_subtema_categoria("Nivel de interacción social", df_cat_filtrado, len(df_filtrado))

        with sub3_3:
            render_subtema_categoria("Nivel de estrés", df_cat_filtrado, len(df_filtrado))

        with sub3_4:
            render_subtema_categoria("Nivel de ansiedad", df_cat_filtrado, len(df_filtrado))

        with sub3_5:
            render_subtema_categoria("Riesgo de depresión", df_cat_filtrado, len(df_filtrado))


# -----------------------------------------
# 13. ÚNICA TABLA (OCULTA EN EXPANDER)
# -----------------------------------------

with st.expander("📑 Consultar registros filtrados (tabla oculta)"):
    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )


# -----------------------------------------
# 14. EXPORTAR INFORMACIÓN
# -----------------------------------------

st.markdown("### Exportar información")

st.download_button(
    label="⬇️ Descargar datos filtrados",
    data=df_filtrado.to_csv(index=False).encode("utf-8-sig"),
    file_name="salud_mental_adolescente_filtrado.csv",
    mime="text/csv"
)

st.caption(
    "Dashboard de análisis estadístico | Salud Mental en Adolescentes"
)