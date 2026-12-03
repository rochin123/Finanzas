"""Configuración central del proyecto Financial News Sentiment Monitor.

Aquí se concentran todas las "constantes" que el resto de los módulos
necesitan: rutas de archivos, direcciones de los feeds RSS, tickers de los
índices bursátiles y modelos de análisis de sentimiento.

La idea es que, si mañana cambia una URL o se agrega otro índice, solo se
modifique este archivo y no todo el código.
"""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Rutas del proyecto
# ---------------------------------------------------------------------------
# __file__ es la ruta de este archivo (config/settings.py).
# parents[0] = config/  |  parents[1] = raíz del repositorio.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
CACHE_DIR = PROJECT_ROOT / ".cache"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Archivos de salida (CSV para que cualquiera pueda abrirlos en Excel).
NEWS_RAW_PATH = RAW_DIR / "news_raw.csv"
NEWS_SENTIMENT_PATH = PROCESSED_DIR / "news_sentiment.csv"
DAILY_SENTIMENT_PATH = PROCESSED_DIR / "daily_sentiment.csv"
MARKET_PRICES_PATH = PROCESSED_DIR / "market_prices.csv"
ANALYSIS_DATASET_PATH = PROCESSED_DIR / "analysis_dataset.csv"
SENTIMENT_CACHE_PATH = CACHE_DIR / "sentiment_cache.csv"
MARKET_CACHE_DIR = CACHE_DIR / "market"


def ticker_slug(ticker: str) -> str:
    """Convierte '^GSPC' en 'GSPC' para usarlo en nombres de archivo."""
    return ticker.replace("^", "").replace(".", "_").upper()


def market_prices_path(ticker: str) -> Path:
    """Ruta del CSV de precios de un ticker concreto."""
    return RAW_DIR / f"market_prices_{ticker_slug(ticker)}.csv"


def daily_sentiment_path(ticker: str) -> Path:
    """Ruta del indicador diario de sentimiento para un ticker."""
    return PROCESSED_DIR / f"daily_sentiment_{ticker_slug(ticker)}.csv"


def analysis_dataset_path(ticker: str) -> Path:
    """Ruta del dataset unido (sentimiento + mercado) para un ticker."""
    return PROCESSED_DIR / f"analysis_dataset_{ticker_slug(ticker)}.csv"


def ensure_directories() -> None:
    """Crea las carpetas de datos si no existen.

    Se llama al importar el módulo para que los scripts puedan guardar
    resultados sin fallar por carpetas inexistentes.
    """
    for folder in (DATA_DIR, RAW_DIR, PROCESSED_DIR, CACHE_DIR):
        folder.mkdir(parents=True, exist_ok=True)


ensure_directories()

# ---------------------------------------------------------------------------
# 2. Fuente de noticias
# ---------------------------------------------------------------------------
# Endpoint verificado el 2026-12-01: responde HTTP 200, RSS 2.0 en español
# (idioma es-mx) con los campos title, link, description, pubDate y category.
EXPANSION_RSS_URL = "https://expansion.mx/rss"

# Diccionario {nombre legible: URL}. Permite agregar más feeds en el futuro.
RSS_FEEDS: dict[str, str] = {
    "Expansión México": EXPANSION_RSS_URL,
}

DEFAULT_FEED_TIMEOUT = 20  # segundos
USER_AGENT = (
    "FinancialNewsSentimentMonitor/1.0 "
    "(proyecto academico; contacto: estudiante@ejemplo.com)"
)

# Categorías de Expansión que suelen tener relación con mercados/economía.
# Se usan solo como filtro opcional en el dashboard, no se descarta nada al guardar.
RELEVANT_CATEGORIES: tuple[str, ...] = (
    "Economía",
    "Mercados",
    "Finanzas",
    "Empresas",
    "Negocios",
    "Política",
    "Dinero",
    "México",
    "Estados Unidos",
    "Comercio exterior",
    "Inversión extranjera directa",
)

# Palabras clave para reconocer noticias económicas cuando el feed no trae
# categorías (se usan en minúsculas y sin acentos).
FINANCIAL_KEYWORDS: tuple[str, ...] = (
    "economia",
    "mercado",
    "mercados",
    "bolsa",
    "acciones",
    "inflacion",
    "banxico",
    "fed",
    "tasas",
    "dolar",
    "peso",
    "pib",
    "arancel",
    "inversion",
    "deuda",
    "petroleo",
    "pemex",
    "hacienda",
    "empleo",
    "desempleo",
    "exportaciones",
    "importaciones",
    "empresas",
    "ganancias",
    "ventas",
    "wall street",
    "ipc",
    "s&p",
)

# ---------------------------------------------------------------------------
# 3. Datos bursátiles
# ---------------------------------------------------------------------------
# Tickers verificados en Yahoo Finance (2026-12-01).
MARKET_INDICES: dict[str, str] = {
    "S&P 500": "^GSPC",
    "IPC México": "^MXX",
}

DEFAULT_INDEX = "IPC México"

# Zona horaria y hora de cierre de cada mercado. Se usan para decidir a qué
# día de cotización corresponde una noticia publicada después del cierre.
MARKET_TIMEZONES: dict[str, str] = {
    "^GSPC": "America/New_York",
    "^MXX": "America/Mexico_City",
}
MARKET_CLOSE_HOUR: dict[str, int] = {
    "^GSPC": 16,
    "^MXX": 15,
}

# Periodos que acepta yfinance y que ofrecemos en la interfaz.
PERIOD_OPTIONS: dict[str, str] = {
    "1 mes": "1mo",
    "3 meses": "3mo",
    "6 meses": "6mo",
    "1 año": "1y",
    "2 años": "2y",
    "5 años": "5y",
}
DEFAULT_PERIOD = "1y"

# Horas de validez de la caché de mercado antes de volver a descargar.
MARKET_CACHE_TTL_HOURS = 12

# ---------------------------------------------------------------------------
# 4. Modelos de sentimiento
# ---------------------------------------------------------------------------
# Cada entrada describe un modelo de Hugging Face. El proyecto usa por defecto
# un modelo ESPAÑOL entrenado con noticias financieras, porque FinBERT solo
# entiende inglés y los titulares de Expansión están en español.
SENTIMENT_MODELS: dict[str, dict[str, str]] = {
    "es_finance": {
        "id": "bardsai/finance-sentiment-es-base",
        "language": "es",
        "description": (
            "BERT en español (BETO) ajustado con Financial PhraseBank traducido. "
            "3 clases: positivo, neutral y negativo."
        ),
    },
    "finbert": {
        "id": "ProsusAI/finbert",
        "language": "en",
        "description": (
            "FinBERT original, entrenado con noticias financieras en inglés. "
            "Se ofrece como comparación; su desempeño baja con titulares en español."
        ),
    },
    "multilingual": {
        "id": "nlptown/bert-base-multilingual-uncased-sentiment",
        "language": "multilingual",
        "description": (
            "Modelo multilingüe de 1 a 5 estrellas. Las estrellas se agrupan en "
            "negativo (1-2), neutral (3) y positivo (4-5)."
        ),
    },
}

DEFAULT_SENTIMENT_MODEL = "es_finance"

# Etiquetas internas del proyecto (siempre en inglés para simplificar el código).
SENTIMENT_LABELS: tuple[str, ...] = ("positive", "neutral", "negative")
SENTIMENT_LABELS_ES: dict[str, str] = {
    "positive": "Positiva",
    "neutral": "Neutral",
    "negative": "Negativa",
}

# ---------------------------------------------------------------------------
# 5. Parámetros del análisis estadístico
# ---------------------------------------------------------------------------
MIN_OBSERVATIONS = 10  # mínimo de días con noticias para calcular estadísticos
DEFAULT_MAX_LAG = 5  # días de rezago a explorar
DEFAULT_ROLLING_WINDOW = 7  # media móvil de sentimiento (días)

# Nivel de significancia usado en las interpretaciones (5%).
ALPHA = 0.05

# ---------------------------------------------------------------------------
# 6. Streamlit
# ---------------------------------------------------------------------------
APP_TITLE = "Financial News Sentiment Monitor"
APP_ICON = "📈"
APP_SUBTITLE = "Sentimiento de noticias y comportamiento del mercado"

# Colores usados en las gráficas (paleta consistente en todo el dashboard).
COLORS: dict[str, str] = {
    "positive": "#16a34a",
    "neutral": "#94a3b8",
    "negative": "#dc2626",
    "market": "#1d4ed8",
    "sentiment": "#7c3aed",
    "accent": "#f59e0b",
    "grid": "#e2e8f0",
    "text": "#0f172a",
}

# Permite desactivar la caché en pruebas o en entornos sin permisos de escritura.
USE_CACHE = os.getenv("FNSM_USE_CACHE", "1") == "1"
