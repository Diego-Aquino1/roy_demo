"""
Aplicación FastAPI principal para el sistema NL2SQL clínico.
Integra todas las rutas: entrenamiento, generación y verificación.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from routes import train, generate_sql, verify_model

# Crear aplicación FastAPI
app = FastAPI(
    title="NL2SQL Clinical System",
    description="Sistema NL2SQL para dominio clínico con modelo Transformer entrenado desde cero",
    version="1.0.0"
)

# Configurar CORS para permitir comunicación con frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas
app.include_router(train.router, prefix="/api", tags=["Training"])
app.include_router(generate_sql.router, prefix="/api", tags=["Generation"])
app.include_router(verify_model.router, prefix="/api", tags=["Verification"])


@app.get("/")
async def root():
    """Endpoint raíz."""
    return {
        "message": "NL2SQL Clinical System API",
        "version": "1.0.0",
        "endpoints": {
            "train": "/api/train",
            "generate": "/api/generate",
            "verify": "/api/verify"
        }
    }


@app.get("/api/health")
async def health_check():
    """Endpoint de verificación de salud."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

