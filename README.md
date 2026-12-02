# Proyecto Final UTP - Grupo 2
**Título:** Sistema Automatizado de Clasificación, Respuesta y Escalamiento de Tickets mediante IA Generativa y RPA  
**Integrantes:**
- César Abel Bustamante Inoach
- Moisés Ruiz Oblitas

## Ejecución Rápida con Docker
```bash
docker compose up --build
```
Luego abrir en el navegador: `http://localhost:8501`

## Ejecución Local (sin Docker)
```bash
pip install -r requirements.txt
streamlit run app/main.py
```

## Pruebas Automatizadas (CI)
```bash
pytest -v
```
