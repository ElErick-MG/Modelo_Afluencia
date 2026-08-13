<div align="center">

# 🇪🇨 API de Predicción de Afluencia Turística en Ecuador

**Sistema inteligente basado en Machine Learning para la estimación y análisis del flujo turístico en Ecuador.**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Machine%20Learning-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Railway Ready](https://img.shields.io/badge/Deploy-Railway-0B0D0E?style=for-the-badge&logo=railway&logoColor=white)](https://railway.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

---

</div>

## 📌 Descripción del Proyecto

El **Modelo de Predicción de Afluencia Turística** es una solución tecnológica desarrollada con técnicas de **Machine Learning** e inteligencia predictiva para estimar la demanda y el nivel de concurrencia de visitantes en distintas provincias y regiones del Ecuador (Costa, Sierra, Oriente e Insular).

El sistema combina un modelo principal de ensamble (**Random Forest**) entrenado con variables temporales, calendarias y territoriales, suplementado por un **Motor de Corrección Multidimensional** que ajusta los resultados en función de:
- **Patrones por Provincia** (sensibilidad turística, tipo de región y comportamientos locales).
- **Estacionalidad Mensual** (vacaciones escolares, festividades nacionales y temporadas altas/bajas).
- **Dinámica Semanal** (diferenciación entre días laborales, pre-fines de semana y fines de semana).

Además, incluye un endpoint optimizado para integrarse directamente con plataformas de automatización sin código como **N8N** o **Make**.

> [!NOTE]
> **Aviso sobre los Datos y Propósito del Proyecto:**
> Los datos utilizados para el entrenamiento y calibración de este modelo son **datos sintéticos y de prueba**, no corresponden a registros estadísticos oficiales en tiempo real. Sin embargo, han sido elaborados a partir de un **análisis del comportamiento del turismo en Ecuador** (variaciones por provincia, feriados nacionales, estacionalidad y fines de semana).
>
> Este proyecto ha sido desarrollado con **fines académicos y de práctica profesional**, demostrando el flujo completo del ciclo de vida de Machine Learning: desde el modelado de datos y calibración de reglas del negocio, hasta la construcción de una API REST lista para producción y su integración con sistemas de automatización.

---

## ✨ Características Principales

- 🤖 **Modelo ML Ensamble**: Clasificación y regresión predictiva optimizada con `scikit-learn` y `joblib`.
- 📊 **Post-procesamiento Avanzado**: Factores dinámicos de corrección por provincia, día de semana y estacionalidad.
- ⚡ **API REST Ultra-Rápida**: Construida con Flask y lista para producción utilizando Gunicorn.
- 🔄 **Integración N8N & Webhooks**: Endpoint simplificado (`POST /predict/simple`) diseñado para consumir desde flujos no-code.
- 🎯 **Categorización Inteligente**: Clasificación automática del nivel de afluencia en 4 niveles (`MUY ALTA 🔥🔥🔥`, `ALTA 🔥🔥`, `MEDIA 🔥`, `BAJA ❄️`) con recomendaciones operativas.
- 🚀 **Cloud Ready**: Configuración lista para despliegue continuo en **Railway**.

---

## 🛠️ Arquitectura del Sistema

```mermaid
graph TD
    A[Cliente / N8N Workflow] -->|Request JSON| B[API REST - Flask]
    B --> C{Carga de Recursos}
    C -->|features_modelo.json| D[Validación de Features - 11 vars]
    C -->|modelo_turismo_ecuador.pkl| E[Predicción Base ML - RandomForest]
    C -->|patrones_correccion.json| F[Engine de Corrección Avanzada]
    D --> E
    E --> F
    F --> G[Categorización & Recomendaciones]
    G -->|Response JSON| A
```

---

## 📁 Estructura del Proyecto

```bash
Modelo_Afluencia/
├── LICENSE                     # Licencia MIT del proyecto
├── README.md                   # Documentación principal del repositorio
├── .gitignore                  # Exclusiones para repositorio GitHub
├── ui_app.py                   # Interfaz gráfica local para pruebas del modelo
├── templates/                  # Plantillas HTML de la UI
│   └── index.html              # Dashboard interactivo de predicción
├── static/                     # Archivos frontend de la UI
│   ├── styles.css              # Estilos visuales de la interfaz
│   └── script.js               # Lógica del formulario y llamadas al backend
├── railway_deploy/             # Código fuente de la API y recursos del modelo
│   ├── app.py                  # Servidor Flask principal y rutas API
│   ├── Procfile                # Comando de arranque para Gunicorn en Railway
│   ├── railway.toml            # Configuración de despliegue Railway
│   ├── requirements.txt        # Dependencias de Python
│   ├── README.md               # Notas técnicas de despliegue
│   └── modelo_api_export/      # Modelos y metadatos exportados
│       ├── features_modelo.json        # Definición de las 11 features del modelo
│       ├── modelo_turismo_ecuador.pkl  # Modelo serializado
│       └── patrones_correccion.json    # Factores regionalizados y estacionales
```

---

## 🔌 Referencia de la API REST

### Endpoints Disponibles

| Método | Endpoint | Descripción |
| :--- | :--- | :--- |
| `GET` | `/` | Información general de la API y estado del servicio |
| `GET` | `/ping` | Verificación simple de conectividad |
| `GET` | `/health` | Chequeo detallado de salud y carga de modelos |
| `GET` | `/features` | Retorna la lista de las 11 variables requeridas por el modelo |
| `POST` | `/predict` | **Predicción Completa**: Retorna afluencia, factores aplicados y recomendaciones |
| `POST` | `/predict/simple` | **Predicción para N8N**: Respuesta compacta y optimizada para automatizaciones |

---

### 💡 Ejemplos de Uso

#### 1. Predicción Completa (`POST /predict`)

**Request:**
```bash
curl -X POST https://tu-app.railway.app/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Es_Feriado": 0,
    "Es_Vacaciones": 1,
    "Es_Normal": 0,
    "Es_Puente": 0,
    "Mes": 8,
    "Dia_Semana_Encoded": 6,
    "Trimestre": 3,
    "Temporada_Turistica_Encoded": 2,
    "Cobertura_Cantonal": 1,
    "Descripcion_Encoded": 1,
    "Diversidad_Actividades": 3,
    "provincia": "PICHINCHA"
  }'
```

**Response:**
```json
{
  "prediccion": {
    "afluencia": 42.15,
    "prediccion_base": 28.1,
    "categoria": "MUY ALTA",
    "emoji": "🔥🔥🔥",
    "recomendacion": "Excelente día para turismo - alta demanda"
  },
  "detalles": {
    "provincia": "PICHINCHA",
    "dia_semana": 6,
    "mes": 8,
    "es_vacaciones": true,
    "factores_aplicados": {
      "provincia": 1.3,
      "dia_semana": 1.3,
      "vacaciones": 1.15,
      "estacional": 1.3
    },
    "factor_total": 1.5
  },
  "metadata": {
    "timestamp": "2026-07-29T13:00:00",
    "modelo": "RandomForest - Turismo Ecuador v1.0",
    "status": "success"
  }
}
```

---

#### 2. Predicción Simplificada para N8N (`POST /predict/simple`)

**Request:**
```json
{
  "Es_Feriado": 0,
  "Es_Vacaciones": 1,
  "Mes": 8,
  "Dia_Semana_Encoded": 6,
  "Trimestre": 3,
  "Temporada_Turistica_Encoded": 2,
  "provincia": "PICHINCHA"
}
```

**Response:**
```json
{
  "afluencia": 42.15,
  "categoria": "MUY ALTA",
  "success": true
}
```

---

## 💻 Instalación y Ejecución Local

### Prerequisitos
- Python 3.9 o superior
- Git

### Pasos

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/ElErick-MG/Modelo_Afluencia.git
   cd Modelo_Afluencia/railway_deploy
   ```

2. **Crear y activar un entorno virtual:**
   ```bash
   # En Windows
   python -m venv venv
   .\venv\Scripts\activate

   # En Linux/macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la API local (backend):**
   ```bash
   cd railway_deploy
   python app.py
   ```
   La API estará accesible en `http://localhost:5000`.

5. **Ejecutar la interfaz gráfica local para pruebas del modelo:**
   ```bash
   cd ..
   python ui_app.py
   ```
   La UI estará disponible en `http://127.0.0.1:5001`.

   > Esta interfaz es una prueba local separada y no modifica el despliegue de Railway. Reutiliza el mismo modelo y los mismos archivos exportados de la carpeta `railway_deploy/modelo_api_export`.

---

## 🖥️ Interfaz de Pruebas Local

Se añadió una interfaz web con estilo moderno para probar el modelo de predicción sin necesitar herramientas externas ni “datos quemados”. La UI permite:

- seleccionar provincia, mes, temporada y tipo de día
- activar banderas como feriado, vacaciones o puente
- enviar la solicitud real al modelo entrenado
- visualizar la afluencia estimada, categoría, recomendación y factores aplicados

Esto facilita validación manual del comportamiento real del sistema antes de integrarlo con flujos externos o despliegues en producción.

---

## ☁️ Despliegue en Railway

Este proyecto está preconfigurado para desplegarse fácilmente en **[Railway](https://railway.app)**:

1. Conecta tu repositorio de GitHub a un nuevo proyecto en Railway.
2. Selecciona la carpeta `railway_deploy` como **Root Directory** en los ajustes del servicio en Railway.
3. Railway detectará automáticamente el `Procfile` y ejecutará la aplicación usando Gunicorn:
   ```bash
   gunicorn --bind 0.0.0.0:$PORT app:app
   ```

---

## 🧰 Tecnologías Utilizadas

- **Lenguaje**: Python 3.9+
- **Framework Web**: Flask
- **Machine Learning**: Scikit-Learn, Joblib
- **Procesamiento de Datos**: Pandas, NumPy
- **Servidor Web Producción**: Gunicorn
- **Despliegue**: Railway Cloud

---

## 👤 Autor

Desarrollado por **Erick Alpusig** ([@ElErick-MG](https://github.com/ElErick-MG))  
Escuela Politécnica Nacional (EPN) — Quito, Ecuador 🇪🇨  
✉️ Contacto: erick.alpusig@epn.edu.ec

---

## 📄 Licencia

Este proyecto está licenciado bajo los términos de la Licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más detalles.
