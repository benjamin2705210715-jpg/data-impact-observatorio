import streamlit as st

from src.api_client import DEFAULT_API_URL, obtener_datos
from src.data_processor import limpiar_datos
from src.visualizations import (
    grafico_plotly_cobertura,
    grafico_seaborn_boxplot,
    grafico_seaborn_heatmap,
)

st.set_page_config(
    page_title="DataImpact | Observatorio de Datos Ciudadanos",
    layout="wide",
)

st.title("Observatorio de Datos Ciudadanos — DataImpact")
st.caption("Monitoreo de cobertura y brecha de atención pública a partir de datos abiertos")

with st.expander("Metodología, Fuente de Datos y Limpieza"):
    st.markdown(
        """
        - **Fuente de datos:** Catálogo de datos abiertos de Chile (`datos.gob.cl`), consumido mediante peticiones HTTP (`requests.get`) en `src/api_client.py`. Si el endpoint externo no responde o no entrega registros, se activa un conjunto de respaldo equivalente para garantizar continuidad operativa.
        - **Procesamiento y limpieza (`src/data_processor.py`):** Se aplica `json_normalize` para aplanar estructuras anidadas, se normalizan nombres de columnas, se convierten campos a tipo numérico y se eliminan filas sin población objetivo o atenciones válidas.
        - **Indicadores calculados:**
          - *Tasa de cobertura (%)* $= (\text{Atenciones realizadas} / \text{Población objetivo}) \times 100$.
          - *Brecha de atención* $= \text{Atenciones realizadas} - \text{Población objetivo}$.
          - *Variación % respecto al promedio* $= ((\text{Promedio filtrado} - \text{Promedio general}) / \text{Promedio general}) \times 100$.
        """
    )

st.sidebar.header("Filtros del Observatorio")
api_url = st.sidebar.text_input("URL API datos.gob.cl", value=DEFAULT_API_URL)


@st.cache_data(ttl=600)
def cargar_y_procesar(url: str):
    registros, uso_respaldo = obtener_datos(url)
    df_limpio = limpiar_datos(registros)
    return df_limpio, uso_respaldo


df, uso_respaldo = cargar_y_procesar(api_url)

if uso_respaldo:
    st.sidebar.info("Mostrando datos de respaldo cívicos (API externa sin respuesta o sin registros).")

regiones = sorted(df["region"].unique())
categorias = sorted(df["categoria_servicio"].unique())
comunas = sorted(df["comuna"].unique())

regiones_sel = st.sidebar.multiselect("Región", regiones, default=regiones)
categorias_sel = st.sidebar.multiselect("Categoría de servicio", categorias, default=categorias)
comunas_sel = st.sidebar.multiselect("Comuna", comunas, default=comunas)

df_filtrado = df[
    df["region"].isin(regiones_sel)
    & df["categoria_servicio"].isin(categorias_sel)
    & df["comuna"].isin(comunas_sel)
].copy()

# Métricas de impacto (Reto 4)
promedio_general = df["tasa_cobertura_pct"].mean() if not df.empty else 0.0
promedio_filtrado = df_filtrado["tasa_cobertura_pct"].mean() if not df_filtrado.empty else 0.0
variacion_pct = (
    ((promedio_filtrado - promedio_general) / promedio_general) * 100
    if promedio_general != 0
    else 0.0
)
total_atenciones = int(df_filtrado["atenciones_realizadas"].sum()) if not df_filtrado.empty else 0
brecha_total = int(df_filtrado["brecha_atencion"].sum()) if not df_filtrado.empty else 0
comunas_activas = int(df_filtrado["comuna"].nunique()) if not df_filtrado.empty else 0

# 3 Pestañas obligatorias (Reto 2)
tab1, tab2, tab3 = st.tabs(
    ["Resumen Ejecutivo", "Análisis Detallado", "Datos Crudos"]
)

with tab1:
    st.subheader("Indicadores de Impacto Ciudadano")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(
        "Cobertura Promedio (%)",
        f"{promedio_filtrado:.2f}%",
        delta=f"{variacion_pct:+.2f}% vs. promedio general",
    )
    m2.metric("Total Atenciones (Comunas filtradas)", f"{total_atenciones:,}")
    m3.metric("Brecha Neta de Atención", f"{brecha_total:+,}")
    m4.metric("Comunas Analizadas", f"{comunas_activas}")

    st.subheader("Visualización Interactiva (Plotly)")
    fig_plotly = grafico_plotly_cobertura(df_filtrado)
    st.plotly_chart(fig_plotly, use_container_width=True)

with tab2:
    st.subheader("Análisis Estadístico Dinámico (Seaborn)")
    st.caption("Ambos gráficos se actualizan automáticamente con los filtros de la barra lateral.")
    g1, g2 = st.columns(2)
    with g1:
        st.pyplot(grafico_seaborn_boxplot(df_filtrado))
    with g2:
        st.pyplot(grafico_seaborn_heatmap(df_filtrado))

with tab3:
    st.subheader("Tabla de Datos Procesados")
    st.dataframe(df_filtrado, use_container_width=True)

    csv_bytes = df_filtrado.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Descargar datos filtrados (CSV)",
        data=csv_bytes,
        file_name="data_impact_observatorio.csv",
        mime="text/csv",
    )
