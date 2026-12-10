# Dashboard ejecutivo de operaciones bancarias

Aplicación Streamlit que muestra cuatro visualizaciones construidas a partir de `OB-OperacionesBancarias.xlsx`.

## Publicar en Streamlit Community Cloud

1. Subí **los tres archivos** de esta carpeta (`app.py`, `requirements.txt`, `OB-OperacionesBancarias.xlsx`) a un repositorio de GitHub.
2. Entrá a https://share.streamlit.io/ e iniciá sesión.
3. Seleccioná **Create app** y el repositorio, rama y archivo principal `app.py`.
4. Hacé clic en **Deploy**. Streamlit mostrará la URL pública de la aplicación, bajo el dominio `streamlit.app`.

## Ejecutar localmente

`pip install -r requirements.txt`

`streamlit run app.py`

## Notas

- Los filtros afectan las tarjetas y los gráficos de barras y torta. Histograma y mapa de calor conservan los datos originales para reproducir el análisis solicitado.
- La categoría **Otros** agrupa los productos fuera del Top 5.
- Los porcentajes del mapa de calor tienen como denominador todas las operaciones de cada sucursal.
- No se modifica el Excel original.
- Revisá si podés publicar estos datos en un repositorio público antes de desplegar. Si contienen información sensible, no los subas a un repositorio público.
