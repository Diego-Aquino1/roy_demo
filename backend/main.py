from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import pandas as pd
import io
import logging
from sql_generator import SQLGenerator

app = FastAPI(title="NL2SQL API", version="1.0.0")

# Configurar CORS para permitir solicitudes del frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar el generador de SQL
sql_generator = SQLGenerator()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SQLResponse(BaseModel):
    status: str
    generated_sql: str
    error: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "NL2SQL API está funcionando"}


@app.post("/generate_sql", response_model=SQLResponse)
async def generate_sql(
    nl_query: str = Form(...),
    csv_file: UploadFile = File(...)
):
    """
    Endpoint principal para generar SQL a partir de lenguaje natural y un archivo CSV.
    
    Args:
        nl_query: Consulta en lenguaje natural
        csv_file: Archivo CSV con los datos estructurados
    
    Returns:
        SQL generado en formato JSON
    """
    try:
        logger.info(f"Procesando consulta: {nl_query}")
        logger.info(f"Archivo recibido: {csv_file.filename}")
        
        # Leer el archivo CSV
        contents = await csv_file.read()
        csv_string = contents.decode('utf-8')
        df = pd.read_csv(io.StringIO(csv_string))
        
        logger.info(f"CSV leído con {len(df)} filas y {len(df.columns)} columnas")
        
        # Generar SQL usando el generador
        generated_sql = await sql_generator.generate_sql(nl_query, df)
        
        return SQLResponse(
            status="success",
            generated_sql=generated_sql
        )
    
    except Exception as e:
        logger.error(f"Error al generar SQL: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "generated_sql": "",
                "error": str(e)
            }
        )

