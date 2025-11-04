"""
Ruta para generar SQL a partir de consultas en lenguaje natural.
Soporta múltiples tablas CSV y genera SQL complejo con JOINs.
"""

import os
import torch
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.clinic_nl2sql import ClinicNL2SQL
from model.utils import (
    Vocabulary, tokenize_natural_language, load_csv_schema,
    detect_table_relationships, create_padding_mask
)


router = APIRouter()


class GenerateSQLRequest(BaseModel):
    """Request para generar SQL."""
    input_text: str
    csv_files: List[str] = []


def load_vocabulary(vocab_path: str) -> Vocabulary:
    """
    Carga vocabulario desde checkpoint.
    
    Args:
        vocab_path: Ruta al archivo de vocabulario guardado
        
    Returns:
        Vocabulary cargado
    """
    vocab_data = torch.load(vocab_path, map_location='cpu')
    
    vocab = Vocabulary()
    vocab.token_to_idx = vocab_data['token_to_idx']
    vocab.idx_to_token = vocab_data['idx_to_token']
    vocab.token_counts = vocab_data.get('token_counts', {})
    
    return vocab


def load_model(checkpoint_path: str, vocab_size: int, device: torch.device) -> ClinicNL2SQL:
    """
    Carga modelo desde checkpoint.
    
    Args:
        checkpoint_path: Ruta al checkpoint del modelo
        vocab_size: Tamaño del vocabulario
        device: Dispositivo (CPU/GPU)
        
    Returns:
        Modelo cargado y en modo evaluación
    """
    checkpoint = torch.load(checkpoint_path, map_location=device)
    
    model = ClinicNL2SQL(
        vocab_size=vocab_size,
        d_model=checkpoint.get('d_model', 512),
        num_encoder_layers=checkpoint.get('num_encoder_layers', 6),
        num_decoder_layers=checkpoint.get('num_decoder_layers', 6),
        num_heads=checkpoint.get('num_heads', 8),
        d_ff=checkpoint.get('d_ff', 2048),
        max_seq_len=512,
        dropout=0.1
    )
    
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(device)
    model.eval()  # Modo evaluación (desactiva dropout, etc.)
    
    return model


def build_sql_from_tokens(tokens: List[str], table_schemas: Dict[str, Dict],
                          relationships: Dict[str, List]) -> str:
    """
    Construye SQL válido a partir de tokens generados.
    
    El modelo genera tokens SQL que se unen para formar la consulta.
    Esta función realiza post-procesamiento básico para asegurar
    formato SQL válido, aunque el modelo debería generar SQL
    sintácticamente correcto.
    
    Args:
        tokens: Lista de tokens generados por el modelo
        table_schemas: Diccionario con esquemas de tablas (no usado actualmente)
        relationships: Relaciones entre tablas (no usado actualmente)
        
    Returns:
        String con SQL generado
    """
    # Filtrar tokens especiales de control (<BOS>, <EOS>, <PAD>, <UNK>)
    filtered_tokens = []
    for token in tokens:
        token_lower = token.lower()
        if token_lower not in ['<bos>', '<eos>', '<pad>', '<unk>']:
            filtered_tokens.append(token)
    
    # Unir tokens con espacios, pero manejar puntuación correctamente
    sql_parts = []
    for i, token in enumerate(filtered_tokens):
        if i == 0:
            sql_parts.append(token)
        else:
            prev_token = filtered_tokens[i - 1]
            # Si el token anterior o actual es puntuación, no agregar espacio
            if (prev_token in [',', '(', '.'] or 
                token in [',', ';', ')', '.', '=', '>', '<', '>=', '<=', '<>', '!=']):
                sql_parts.append(token)
            else:
                sql_parts.append(' ' + token)
    
    sql = ''.join(sql_parts)
    
    # Asegurar que termine con punto y coma si no está presente
    sql = sql.strip()
    if sql and not sql.endswith(';'):
        sql += ';'
    
    return sql


@router.post("/generate")
async def generate_sql(request: GenerateSQLRequest):
    """
    Genera SQL a partir de una consulta en lenguaje natural.
    
    Proceso:
    1. Cargar modelo y vocabulario entrenados
    2. Cargar esquemas de tablas CSV
    3. Detectar relaciones entre tablas
    4. Tokenizar consulta natural
    5. Generar SQL usando el modelo
    6. Post-procesar para asegurar SQL válido
    
    El modelo puede manejar:
    - Consultas largas y complejas
    - Errores ortográficos en la consulta
    - Múltiples tablas con JOINs automáticos
    """
    try:
        # Configurar dispositivo
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 1. Cargar vocabulario
        vocab_path = "backend/checkpoints/vocab_map.pth"
        if not os.path.exists(vocab_path):
            raise HTTPException(
                status_code=404,
                detail="Vocabulario no encontrado. Entrene el modelo primero."
            )
        vocab = load_vocabulary(vocab_path)
        
        # 2. Cargar modelo
        checkpoint_path = "backend/checkpoints/model_epoch300.pth"
        if not os.path.exists(checkpoint_path):
            # Buscar el checkpoint más reciente
            checkpoint_dir = "backend/checkpoints"
            checkpoints = [f for f in os.listdir(checkpoint_dir) if f.startswith("model_epoch") and f.endswith(".pth")]
            if not checkpoints:
                raise HTTPException(
                    status_code=404,
                    detail="Modelo no encontrado. Entrene el modelo primero."
                )
            checkpoint_path = os.path.join(checkpoint_dir, sorted(checkpoints)[-1])
        
        model = load_model(checkpoint_path, len(vocab), device)
        print(f"Modelo cargado desde {checkpoint_path}")
        
        # 3. Cargar esquemas de tablas si se proporcionan CSV
        table_schemas = {}
        relationships = {}
        
        if request.csv_files:
            for csv_file in request.csv_files:
                if os.path.exists(csv_file):
                    schema = load_csv_schema(csv_file)
                    table_schemas[schema['table_name']] = schema
            
            # Detectar relaciones entre tablas
            # Esto identifica columnas comunes como patient_id que permiten JOINs
            relationships = detect_table_relationships(request.csv_files)
            print(f"Tablas detectadas: {list(table_schemas.keys())}")
            print(f"Relaciones: {relationships}")
        
        # 4. Tokenizar consulta natural
        nl_tokens = tokenize_natural_language(request.input_text)
        
        # 5. Codificar a índices
        src_ids = []
        for token in nl_tokens:
            src_ids.append(vocab.token_to_index(token))
        
        # Padding
        max_len = 256
        while len(src_ids) < max_len:
            src_ids.append(vocab.token_to_index(vocab.PAD_TOKEN))
        src_ids = src_ids[:max_len]
        
        # Convertir a tensor
        src_tensor = torch.tensor([src_ids], device=device)
        src_mask = create_padding_mask(src_tensor, pad_idx=vocab.token_to_index(vocab.PAD_TOKEN))
        
        # 6. Generar SQL
        # El modelo genera tokens SQL uno por uno usando beam search (o greedy)
        generated_indices = model.generate(
            src_tensor,
            src_mask=src_mask,
            max_len=200,
            bos_idx=vocab.token_to_index(vocab.BOS_TOKEN),
            eos_idx=vocab.token_to_index(vocab.EOS_TOKEN),
            beam_size=1,  # Greedy decoding (beam_size=1)
            device=device
        )
        
        # 7. Decodificar tokens a texto
        generated_tokens = vocab.decode(generated_indices)
        
        # 8. Construir SQL válido
        generated_sql = build_sql_from_tokens(generated_tokens, table_schemas, relationships)
        
        return {
            "generated_sql": generated_sql,
            "tokens": generated_tokens,
            "input_text": request.input_text,
            "tables_used": list(table_schemas.keys()) if table_schemas else []
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando SQL: {str(e)}")

