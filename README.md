# Análisis Heurístico ResearchXL

Herramienta web para analizar cualquier URL usando el framework **ResearchXL** de CXL Institute, con IA de Claude como motor de análisis.

## ¿Qué analiza?

Las **6 dimensiones del framework ResearchXL**:

| Dimensión | Qué evalúa |
|-----------|-----------|
| 🎯 Relevancia y Claridad | Propuesta de valor, qué ofrece la página |
| ⚡ Fricción | Obstáculos cognitivos y de proceso |
| 🎭 Distracción | Elementos que desvían del objetivo |
| 💡 Motivación e Incentivos | Urgencia, beneficios, prueba social |
| 🛡️ Ansiedad y Confianza | Señales de confianza, seguridad |
| 🧭 Orientación y Usabilidad | Jerarquía visual, navegación |

Para cada dimensión genera: puntuación (1-10), hallazgos y recomendaciones. El reporte final incluye Top 3 problemas críticos y quick wins.

## Requisitos

- Python 3.12+
- API Key de Anthropic (`ANTHROPIC_API_KEY`)

## Inicio rápido (sin Docker)

```bash
# Backend
cd backend
pip install -r requirements.txt
ANTHROPIC_API_KEY=tu_key uvicorn main:app --reload

# Frontend (otra terminal)
cd frontend
python -m http.server 3000
```

Abre http://localhost:3000

## Con Docker

```bash
cp .env.example .env  # edita con tu ANTHROPIC_API_KEY
docker compose up
```

Abre http://localhost:3000

## Stack

- **Backend**: FastAPI + httpx + BeautifulSoup4 + Anthropic SDK
- **Frontend**: HTML/CSS/JS vanilla (sin dependencias)
- **IA**: Claude claude-sonnet-4-6
