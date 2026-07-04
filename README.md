# IAEsport Backend

Backend para IAEsport que utiliza la API de Google Gemini para generar contenido estructurado en JSON.

## Requisitos

- Python 3.8+
- API Key de Google Gemini (gratuita)

## Configuración

1. Copia el archivo de ejemplo de variables de entorno:

```bash
cp .env.example .env
```

2. Edita `.env` y configura tu API Key de Google Gemini:

```
GEMINI_API_KEY=tu_api_key_aqui
```

Puedes obtener tu API Key gratuitamente en: https://aistudio.google.com/app/apikey

## Modelos Disponibles

El backend soporta los modelos de Gemini disponibles en la capa gratuita:

- `gemini-2.5-flash` (por defecto)
- `gemini-3-flash-lite`

Para cambiar el modelo, modifica la variable `GEMINI_MODEL` en tu `.env`.

## Ejecución

### Modo desarrollo:

```bash
python server.py
```

### Con variable de entorno inline:

```bash
GEMINI_API_KEY=tu_api_key python server.py
```

## Endpoints

### GET /health
Verifica el estado del servicio.

**Respuesta:**
```json
{
  "status": "ok",
  "service": "IAEsport Backend"
}
```

### GET /
Información de la API.

**Respuesta:**
```json
{
  "message": "IAEsport Backend API",
  "endpoints": {
    "GET /health": "Verificar estado del servicio",
    "POST /api/generate": "Generar contenido con Gemini API"
  },
  "model": "gemini-2.5-flash"
}
```

### POST /api/generate
Genera contenido usando la API de Gemini con respuesta estructurada en JSON.

**Cuerpo de la solicitud:**
```json
{
  "prompt": "Tu pregunta o instrucción aquí",
  "system_instruction": "Instrucciones adicionales opcionales para el sistema"
}
```

**Respuesta exitosa:**
```json
{
  "success": true,
  "data": {
    // Contenido JSON generado por Gemini
  }
}
```

**Respuesta de error:**
```json
{
  "error": "Descripción del error"
}
```

## Ejemplo de Uso

### cURL:

```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Genera un objeto JSON con información sobre 3 equipos de esports, incluyendo nombre, juego y región",
    "system_instruction": "Responde únicamente con JSON válido, sin texto adicional"
  }'
```

### Python:

```python
import requests
import json

response = requests.post(
    "http://localhost:8000/api/generate",
    json={
        "prompt": "Genera un objeto JSON con información sobre 3 equipos de esports",
        "system_instruction": "Responde únicamente con JSON válido"
    }
)

if response.status_code == 200:
    data = response.json()
    print(json.dumps(data["data"], indent=2))
else:
    print(f"Error: {response.json()}")
```

## Características

- ✅ Usa la API de Google Gemini (endpoint: generativelanguage.googleapis.com)
- ✅ Soporta modelos gratuitos: gemini-2.5-flash y gemini-3-flash-lite
- ✅ Respuestas estructuradas en JSON (generationConfig.responseMimeType: "application/json")
- ✅ Variable de entorno GEMINI_API_KEY para configuración segura
- ✅ CORS habilitado para uso desde frontend
- ✅ Manejo de errores robusto
- ✅ Logging de solicitudes

## Licencia

MIT