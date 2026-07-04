"""
Backend para IAEsport usando Google Gemini API
Modelos disponibles en capa gratuita: gemini-2.5-flash o gemini-3-flash-lite
"""

import os
import json
import http.client
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Configuración
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_HOST = "generativelanguage.googleapis.com"
GEMINI_PORT = 443

class GeminiAPIError(Exception):
    """Excepción personalizada para errores de la API de Gemini"""
    pass

def call_gemini_api(prompt: str, system_instruction: str = None) -> dict:
    """
    Llama a la API de Google Gemini y devuelve la respuesta estructurada en JSON.
    
    Args:
        prompt: El prompt del usuario
        system_instruction: Instrucciones del sistema opcionales
    
    Returns:
        dict: La respuesta estructurada de la API
    """
    if not GEMINI_API_KEY:
        raise GeminiAPIError("GEMINI_API_KEY no está configurada")
    
    # Construir el contenido de la solicitud
    contents = {
        "parts": [
            {"text": prompt}
        ]
    }
    
    # Construir la configuración de generación
    generation_config = {
        "responseMimeType": "application/json",
        "temperature": 0.7,
        "topP": 0.95,
        "topK": 40,
        "maxOutputTokens": 8192
    }
    
    # Construir el cuerpo de la solicitud
    request_body = {
        "contents": contents,
        "generationConfig": generation_config
    }
    
    # Agregar instrucción del sistema si existe
    if system_instruction:
        request_body["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }
    
    # Endpoint de la API
    endpoint = f"/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    
    # Crear conexión HTTPS
    conn = http.client.HTTPSConnection(GEMINI_HOST, GEMINI_PORT, timeout=30)
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        # Enviar solicitud POST
        conn.request(
            "POST",
            endpoint,
            body=json.dumps(request_body),
            headers=headers
        )
        
        # Obtener respuesta
        response = conn.getresponse()
        response_data = response.read().decode("utf-8")
        
        if response.status != 200:
            raise GeminiAPIError(f"Error de la API Gemini ({response.status}): {response_data}")
        
        # Parsear respuesta JSON
        result = json.loads(response_data)
        
        # Extraer el texto de la respuesta
        if "candidates" in result and len(result["candidates"]) > 0:
            candidate = result["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                content_parts = candidate["content"]["parts"]
                if len(content_parts) > 0 and "text" in content_parts[0]:
                    response_text = content_parts[0]["text"]
                    # Parsear el JSON de la respuesta
                    try:
                        return json.loads(response_text)
                    except json.JSONDecodeError as e:
                        raise GeminiAPIError(f"Error al parsear JSON de respuesta: {e}")
        
        raise GeminiAPIError("No se pudo extraer contenido de la respuesta de Gemini")
        
    finally:
        conn.close()


class RequestHandler(BaseHTTPRequestHandler):
    """Manejador de solicitudes HTTP para el backend"""
    
    def _set_headers(self, status_code=200, content_type="application/json"):
        """Configura los headers de la respuesta"""
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
    
    def do_OPTIONS(self):
        """Manejar solicitudes CORS preflight"""
        self._set_headers(204)
    
    def do_GET(self):
        """Manejar solicitudes GET"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == "/health":
            self._set_headers()
            self.wfile.write(json.dumps({"status": "ok", "service": "IAEsport Backend"}).encode())
            return
        
        if parsed_path.path == "/":
            self._set_headers()
            self.wfile.write(json.dumps({
                "message": "IAEsport Backend API",
                "endpoints": {
                    "GET /health": "Verificar estado del servicio",
                    "POST /api/generate": "Generar contenido con Gemini API"
                },
                "model": GEMINI_MODEL
            }).encode())
            return
        
        self._set_headers(404)
        self.wfile.write(json.dumps({"error": "Endpoint no encontrado"}).encode())
    
    def do_POST(self):
        """Manejar solicitudes POST"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == "/api/generate":
            try:
                # Leer cuerpo de la solicitud
                content_length = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(content_length).decode("utf-8")
                
                if not body:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Cuerpo de solicitud vacío"}).encode())
                    return
                
                # Parsear JSON de entrada
                try:
                    data = json.loads(body)
                except json.JSONDecodeError:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "JSON inválido"}).encode())
                    return
                
                # Validar campos requeridos
                prompt = data.get("prompt")
                if not prompt:
                    self._set_headers(400)
                    self.wfile.write(json.dumps({"error": "Campo 'prompt' es requerido"}).encode())
                    return
                
                system_instruction = data.get("system_instruction")
                
                # Llamar a la API de Gemini
                try:
                    result = call_gemini_api(prompt, system_instruction)
                    self._set_headers()
                    self.wfile.write(json.dumps({"success": True, "data": result}).encode())
                except GeminiAPIError as e:
                    self._set_headers(500)
                    self.wfile.write(json.dumps({"error": str(e)}).encode())
                
            except Exception as e:
                self._set_headers(500)
                self.wfile.write(json.dumps({"error": f"Error interno: {str(e)}"}).encode())
            return
        
        self._set_headers(404)
        self.wfile.write(json.dumps({"error": "Endpoint no encontrado"}).encode())
    
    def log_message(self, format, *args):
        """Personalizar logging"""
        print(f"[{self.log_date_time_string()}] {args[0]}")


def run_server(host="0.0.0.0", port=8000):
    """Inicia el servidor HTTP"""
    server_address = (host, port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"Servidor corriendo en http://{host}:{port}")
    print(f"Usando modelo: {GEMINI_MODEL}")
    print(f"Endpoint: {GEMINI_HOST}")
    httpd.serve_forever()


if __name__ == "__main__":
    # Verificar variable de entorno
    if not GEMINI_API_KEY:
        print("ADVERTENCIA: GEMINI_API_KEY no está configurada")
        print("Configure la variable de entorno GEMINI_API_KEY antes de usar la API")
    
    # Iniciar servidor
    port = int(os.environ.get("PORT", 8000))
    run_server(port=port)
