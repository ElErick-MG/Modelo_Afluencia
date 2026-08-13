from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "railway_deploy" / "modelo_api_export"
MODEL_PATH = MODEL_DIR / "modelo_turismo_ecuador.pkl"
FEATURES_PATH = MODEL_DIR / "features_modelo.json"
PATRONES_PATH = MODEL_DIR / "patrones_correccion.json"

app = Flask(__name__)

modelo = None
features_info = None
patrones = None


def cargar_modelo():
    global modelo, features_info, patrones

    try:
        if not MODEL_PATH.exists() or not FEATURES_PATH.exists() or not PATRONES_PATH.exists():
            raise FileNotFoundError("Faltan archivos del modelo en railway_deploy/modelo_api_export")

        modelo = joblib.load(MODEL_PATH)
        with FEATURES_PATH.open("r", encoding="utf-8") as fh:
            features_info = json.load(fh)
        with PATRONES_PATH.open("r", encoding="utf-8") as fh:
            patrones = json.load(fh)

        return True
    except Exception as exc:  # pragma: no cover - solo para diagnóstico de arranque
        print(f"❌ Error cargando recursos del modelo: {exc}")
        return False


def aplicar_correccion_avanzada(prediccion_base, provincia, dia_semana, es_vacaciones=0, mes=1):
    try:
        factor_total = 1.0
        factores_aplicados = {
            "provincia": 1.0,
            "dia_semana": 1.0,
            "vacaciones": 1.0,
            "estacional": 1.0,
        }

        provincia_upper = provincia.upper()
        if provincia_upper in patrones["PATRONES_PROVINCIA"]:
            factor_provincia = patrones["PATRONES_PROVINCIA"][provincia_upper].get("factor_base", 1.0)
            factores_aplicados["provincia"] = factor_provincia
            factor_total *= factor_provincia

        if str(dia_semana) in patrones["PATRONES_DIA_SEMANA"]:
            factor_dia = patrones["PATRONES_DIA_SEMANA"][str(dia_semana)].get("factor", 1.0)
            factores_aplicados["dia_semana"] = factor_dia
            factor_total *= factor_dia

        if es_vacaciones:
            factor_vacaciones = 1.15
            factores_aplicados["vacaciones"] = factor_vacaciones
            factor_total *= factor_vacaciones

        factores_estacionales = {
            1: 1.1,
            2: 1.05,
            3: 0.95,
            4: 0.9,
            5: 0.9,
            6: 1.2,
            7: 1.25,
            8: 1.3,
            9: 0.9,
            10: 0.95,
            11: 1.0,
            12: 1.15,
        }

        factor_estacional = factores_estacionales.get(mes, 1.0)
        factores_aplicados["estacional"] = factor_estacional
        factor_total *= factor_estacional

        prediccion_corregida = prediccion_base * factor_total

        return {
            "prediccion_corregida": prediccion_corregida,
            "factores_aplicados": factores_aplicados,
            "factor_total": factor_total,
        }
    except Exception as exc:
        print(f"Error en corrección: {exc}")
        return {
            "prediccion_corregida": prediccion_base,
            "factores_aplicados": {"error": str(exc)},
            "factor_total": 1.0,
        }


def categorizar_afluencia(afluencia):
    if afluencia >= 35:
        return {
            "categoria": "MUY ALTA",
            "emoji": "🔥🔥🔥",
            "recomendacion": "Excelente día para turismo - alta demanda",
        }
    elif afluencia >= 25:
        return {
            "categoria": "ALTA",
            "emoji": "🔥🔥",
            "recomendacion": "Muy buen día para actividades turísticas",
        }
    elif afluencia >= 15:
        return {
            "categoria": "MEDIA",
            "emoji": "🔥",
            "recomendacion": "Día moderado para turismo",
        }
    return {
        "categoria": "BAJA",
        "emoji": "❄️",
        "recomendacion": "Día tranquilo, menos turismo",
    }


@app.get("/")
def index():
    if features_info is None:
        cargar_modelo()

    provincias = sorted({
        key.replace("_", " ").title()
        for key in patrones["PATRONES_PROVINCIA"].keys()
    }) if patrones else ["Pichincha", "Guayas", "Manabí", "Azuay", "Tungurahua", "Pastaza", "Morona Santiago", "Santa Elena", "Galápagos"]

    return render_template(
        "index.html",
        provincias=provincias,
        dias_semana=[
            {"value": 0, "label": "Lunes"},
            {"value": 1, "label": "Martes"},
            {"value": 2, "label": "Miércoles"},
            {"value": 3, "label": "Jueves"},
            {"value": 4, "label": "Viernes"},
            {"value": 5, "label": "Sábado"},
            {"value": 6, "label": "Domingo"},
        ],
        meses=[{"value": i, "label": f"Mes {i}"} for i in range(1, 13)],
        trimestres=[{"value": i, "label": f"Trimestre {i}"} for i in range(1, 5)],
        temporadas=[{"value": i, "label": f"Temporada {i}"} for i in range(1, 5)],
    )


@app.get("/health")
def health():
    return jsonify({
        "status": "ok" if modelo is not None else "error",
        "modelo_cargado": modelo is not None,
        "features_cargadas": features_info is not None,
        "patrones_cargados": patrones is not None,
    })


@app.post("/api/predict")
def predict_endpoint():
    if modelo is None or features_info is None:
        cargar_modelo()

    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "No se enviaron datos", "success": False}), 400

    try:
        payload = {
            "Es_Feriado": int(data.get("Es_Feriado", 0)),
            "Es_Vacaciones": int(data.get("Es_Vacaciones", 0)),
            "Es_Normal": int(data.get("Es_Normal", 0)),
            "Es_Puente": int(data.get("Es_Puente", 0)),
            "Mes": int(data.get("Mes", 1)),
            "Dia_Semana_Encoded": int(data.get("Dia_Semana_Encoded", 1)),
            "Trimestre": int(data.get("Trimestre", 1)),
            "Temporada_Turistica_Encoded": int(data.get("Temporada_Turistica_Encoded", 1)),
            "Cobertura_Cantonal": int(data.get("Cobertura_Cantonal", 0)),
            "Descripcion_Encoded": int(data.get("Descripcion_Encoded", 0)),
            "Diversidad_Actividades": int(data.get("Diversidad_Actividades", 1)),
            "provincia": data.get("provincia", "Pichincha"),
        }

        df_input = pd.DataFrame([payload])
        for feature in features_info["features"]:
            if feature not in df_input.columns:
                df_input[feature] = 0
        df_input = df_input[features_info["features"]]

        prediccion_base = float(modelo.predict(df_input)[0])
        provincia = payload.get("provincia", "PICHINCHA")
        dia_semana = payload.get("Dia_Semana_Encoded", 1)
        es_vacaciones = payload.get("Es_Vacaciones", 0)
        mes = payload.get("Mes", 1)

        resultado_correccion = aplicar_correccion_avanzada(
            prediccion_base,
            provincia,
            dia_semana,
            es_vacaciones,
            mes,
        )

        afluencia_final = resultado_correccion["prediccion_corregida"]
        categoria = categorizar_afluencia(afluencia_final)

        return jsonify({
            "success": True,
            "afluencia": round(float(afluencia_final), 2),
            "prediccion_base": round(float(prediccion_base), 2),
            "categoria": categoria["categoria"],
            "emoji": categoria["emoji"],
            "recomendacion": categoria["recomendacion"],
            "factores_aplicados": resultado_correccion["factores_aplicados"],
            "factor_total": round(float(resultado_correccion["factor_total"]), 3),
            "provincia": provincia.upper(),
        })
    except Exception as exc:
        return jsonify({"error": str(exc), "success": False}), 400


if __name__ == "__main__":
    if cargar_modelo():
        print("✅ Modelo cargado correctamente para la UI local")
        app.run(host="0.0.0.0", port=5001, debug=False)
    else:
        print("❌ No se pudo cargar el modelo. Revisa la ruta de railway_deploy/modelo_api_export")
