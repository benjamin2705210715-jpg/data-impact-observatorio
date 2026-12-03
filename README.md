# Proyecto DataImpact — Observatorio de Datos Ciudadanos

Aplicación web modular desarrollada en **Streamlit** para consultar, limpiar y visualizar datos públicos de Chile (`datos.gob.cl`) con enfoque en toma de decisiones cívicas y territoriales.

## Estructura del Proyecto
```text
data_impact/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── src/
    ├── __init__.py
    ├── api_client.py
    ├── data_processor.py
    └── visualizations.py
```

## Ejecución Local
```bash
pip install -r requirements.txt
streamlit run app.py
```
