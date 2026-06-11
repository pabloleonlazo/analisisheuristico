import os
import httpx
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import anthropic

app = FastAPI(title="Análisis Heurístico ResearchXL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

HEURISTIC_PROMPT = """Eres un experto en CRO (Conversion Rate Optimization) y análisis heurístico usando el framework ResearchXL de CXL Institute.

Analiza el siguiente contenido de una página web y genera un análisis heurístico completo basado en las 6 dimensiones del framework ResearchXL:

1. **Relevancia y Claridad del Valor** — ¿La propuesta de valor es clara e inmediata? ¿El visitante entiende qué ofrece la página en 5 segundos?
2. **Fricción** — ¿Qué elementos causan fricción cognitiva o de proceso? (formularios complejos, pasos innecesarios, texto difícil de leer)
3. **Distracción** — ¿Qué elementos desvían la atención del objetivo principal? (elementos irrelevantes, múltiples CTAs compitiendo)
4. **Motivación e Incentivos** — ¿Qué tan bien la página motiva al usuario a actuar? (urgencia, beneficios claros, prueba social)
5. **Ansiedad y Confianza** — ¿Qué genera miedo o incertidumbre? ¿Hay suficientes señales de confianza? (reviews, certificados, políticas)
6. **Orientación y Usabilidad** — ¿El usuario sabe dónde está, qué puede hacer y cómo navegar? (jerarquía visual, navegación clara)

Para cada dimensión proporciona:
- **Puntuación**: del 1 al 10 (10 = excelente)
- **Hallazgos**: lista de observaciones específicas (máximo 5 por dimensión)
- **Recomendaciones**: acciones concretas para mejorar (máximo 3 por dimensión)

Al final incluye:
- **Puntuación Global**: promedio ponderado con tu justificación
- **Top 3 Problemas Críticos**: los problemas más urgentes a resolver
- **Quick Wins**: cambios rápidos de alto impacto que se pueden implementar de inmediato

Responde SIEMPRE en español. Sé específico y basate en el contenido real de la página.

URL analizada: {url}

Contenido de la página:
---
{content}
---
"""

class AnalysisRequest(BaseModel):
    url: str

class AnalysisResponse(BaseModel):
    url: str
    title: str
    analysis: str
    error: str | None = None


async def fetch_page(url: str) -> tuple[str, str]:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client_http:
        response = await client_http.get(url, headers=headers)
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript", "svg", "path"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title else "Sin título"

    # Extract meaningful text preserving structure
    content_parts = []

    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc and meta_desc.get("content"):
        content_parts.append(f"[Meta descripción]: {meta_desc['content']}")

    for tag in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "a", "button", "label", "input"]):
        text = tag.get_text(strip=True)
        if text and len(text) > 3:
            tag_name = tag.name.upper()
            if tag.name == "a":
                href = tag.get("href", "")
                content_parts.append(f"[{tag_name} href={href}]: {text}")
            elif tag.name == "input":
                input_type = tag.get("type", "text")
                placeholder = tag.get("placeholder", "")
                content_parts.append(f"[INPUT type={input_type} placeholder={placeholder}]")
            else:
                content_parts.append(f"[{tag_name}]: {text}")

    content = "\n".join(content_parts[:300])  # limit tokens
    return title, content


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_url(request: AnalysisRequest):
    url = request.url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        title, content = await fetch_page(url)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=400, detail=f"No se pudo acceder a la URL: {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al cargar la URL: {str(e)}")

    prompt = HEURISTIC_PROMPT.format(url=url, content=content)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    analysis = message.content[0].text

    return AnalysisResponse(url=url, title=title, analysis=analysis)


@app.get("/health")
async def health():
    return {"status": "ok"}
