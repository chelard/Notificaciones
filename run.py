"""
Script para ejecutar la aplicación
"""
import uvicorn
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))

    print(f"""
    ╔═══════════════════════════════════════════════════════════╗
    ║         Yape Receipt Validator API                        ║
    ║         Validación de operaciones de Yape con Gemini 2.5  ║
    ╚═══════════════════════════════════════════════════════════╝

    Servidor iniciando en: http://{host}:{port}
    Documentación API: http://{host}:{port}/docs
    Documentación alternativa: http://{host}:{port}/redoc

    Presiona CTRL+C para detener el servidor
    """)

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
