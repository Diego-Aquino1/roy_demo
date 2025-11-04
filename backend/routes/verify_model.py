"""
Ruta para verificar y evaluar el modelo NL2SQL.
Calcula métricas de precisión (exact match y partial match).
"""

import os
import torch
from typing import List, Tuple, Dict
from fastapi import APIRouter, HTTPException

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.clinic_nl2sql import ClinicNL2SQL
from model.utils import (
    Vocabulary, tokenize_natural_language, tokenize_sql,
    load_training_pairs, create_padding_mask
)


router = APIRouter()


def load_vocabulary(vocab_path: str) -> Vocabulary:
    """Carga vocabulario desde checkpoint."""
    vocab_data = torch.load(vocab_path, map_location='cpu')
    vocab = Vocabulary()
    vocab.token_to_idx = vocab_data['token_to_idx']
    vocab.idx_to_token = vocab_data['idx_to_token']
    vocab.token_counts = vocab_data.get('token_counts', {})
    return vocab


def load_model(checkpoint_path: str, vocab_size: int, device: torch.device) -> ClinicNL2SQL:
    """Carga modelo desde checkpoint."""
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
    model.eval()
    return model


def normalize_sql(sql: str) -> str:
    """
    Normaliza SQL para comparación.
    
    Elimina espacios extra, convierte a minúsculas,
    y normaliza formato para comparación más justa.
    
    Args:
        sql: SQL a normalizar
        
    Returns:
        SQL normalizado
    """
    # Convertir a minúsculas
    sql = sql.lower()
    
    # Eliminar espacios múltiples
    import re
    sql = re.sub(r'\s+', ' ', sql)
    
    # Eliminar espacios alrededor de operadores
    sql = re.sub(r'\s*([=<>!]+)\s*', r'\1', sql)
    sql = re.sub(r'\s*([(),;])\s*', r'\1', sql)
    
    return sql.strip()


def exact_match(predicted: str, expected: str) -> bool:
    """
    Verifica coincidencia exacta entre SQLs.
    
    Compara SQL normalizado token por token.
    
    Args:
        predicted: SQL generado
        expected: SQL esperado
        
    Returns:
        True si coinciden exactamente
    """
    pred_norm = normalize_sql(predicted)
    exp_norm = normalize_sql(expected)
    
    # Comparar tokens
    pred_tokens = tokenize_sql(pred_norm)
    exp_tokens = tokenize_sql(exp_norm)
    
    return pred_tokens == exp_tokens


def partial_match(predicted: str, expected: str) -> float:
    """
    Calcula coincidencia parcial (porcentaje de tokens correctos).
    
    Compara tokens y calcula el porcentaje que coincide.
    Útil para medir progreso incluso cuando el SQL no es perfecto.
    
    Args:
        predicted: SQL generado
        expected: SQL esperado
        
    Returns:
        Porcentaje de coincidencia (0.0 a 1.0)
    """
    pred_norm = normalize_sql(predicted)
    exp_norm = normalize_sql(expected)
    
    pred_tokens = set(tokenize_sql(pred_norm))
    exp_tokens = set(tokenize_sql(exp_norm))
    
    if len(exp_tokens) == 0:
        return 1.0 if len(pred_tokens) == 0 else 0.0
    
    # Calcular intersección
    common_tokens = pred_tokens.intersection(exp_tokens)
    
    # Porcentaje de tokens esperados que están en la predicción
    recall = len(common_tokens) / len(exp_tokens)
    
    # Porcentaje de tokens predichos que son correctos
    precision = len(common_tokens) / len(pred_tokens) if len(pred_tokens) > 0 else 0.0
    
    # F1 score (media armónica)
    if precision + recall == 0:
        return 0.0
    f1 = 2 * (precision * recall) / (precision + recall)
    
    return f1


@router.get("/verify")
async def verify_model(
    test_data_path: str = "backend/verify/test_pairs.csv",
    checkpoint_path: str = "backend/checkpoints/model_epoch300.pth"
):
    """
    Verifica el modelo calculando métricas de precisión.
    
    Proceso:
    1. Carga pares de prueba (query, SQL esperado)
    2. Genera SQL para cada consulta
    3. Calcula exact match y partial match
    4. Guarda resultados en verify/results.txt
    
    Métricas:
    - Exact Match: Porcentaje de SQLs generados que coinciden exactamente
    - Partial Match (F1): Promedio de F1 score basado en tokens comunes
    """
    try:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 1. Cargar datos de prueba
        if not os.path.exists(test_data_path):
            raise HTTPException(
                status_code=404,
                detail=f"Archivo de prueba no encontrado: {test_data_path}"
            )
        
        test_pairs = load_training_pairs(test_data_path)
        if not test_pairs:
            raise HTTPException(
                status_code=400,
                detail="No se encontraron pares de prueba"
            )
        
        print(f"Cargados {len(test_pairs)} pares de prueba")
        
        # 2. Cargar vocabulario y modelo
        vocab_path = "backend/checkpoints/vocab_map.pth"
        if not os.path.exists(vocab_path):
            raise HTTPException(
                status_code=404,
                detail="Vocabulario no encontrado"
            )
        
        vocab = load_vocabulary(vocab_path)
        
        # Buscar checkpoint más reciente si no existe el especificado
        if not os.path.exists(checkpoint_path):
            checkpoint_dir = "backend/checkpoints"
            checkpoints = [f for f in os.listdir(checkpoint_dir) if f.startswith("model_epoch") and f.endswith(".pth")]
            if not checkpoints:
                raise HTTPException(
                    status_code=404,
                    detail="Modelo no encontrado"
                )
            checkpoint_path = os.path.join(checkpoint_dir, sorted(checkpoints)[-1])
        
        model = load_model(checkpoint_path, len(vocab), device)
        print(f"Modelo cargado desde {checkpoint_path}")
        
        # 3. Evaluar
        exact_matches = 0
        partial_scores = []
        
        results = []
        
        for i, (query, expected_sql) in enumerate(test_pairs):
            try:
                # Tokenizar consulta
                nl_tokens = tokenize_natural_language(query)
                
                # Codificar
                src_ids = []
                for token in nl_tokens:
                    src_ids.append(vocab.token_to_index(token))
                
                max_len = 256
                while len(src_ids) < max_len:
                    src_ids.append(vocab.token_to_index(vocab.PAD_TOKEN))
                src_ids = src_ids[:max_len]
                
                src_tensor = torch.tensor([src_ids], device=device)
                src_mask = create_padding_mask(src_tensor, pad_idx=vocab.token_to_index(vocab.PAD_TOKEN))
                
                # Generar SQL
                generated_indices = model.generate(
                    src_tensor,
                    src_mask=src_mask,
                    max_len=200,
                    bos_idx=vocab.token_to_index(vocab.BOS_TOKEN),
                    eos_idx=vocab.token_to_index(vocab.EOS_TOKEN),
                    beam_size=1,
                    device=device
                )
                
                generated_tokens = vocab.decode(generated_indices)
                generated_sql = ' '.join(generated_tokens)
                
                # Calcular métricas
                is_exact = exact_match(generated_sql, expected_sql)
                partial_score = partial_match(generated_sql, expected_sql)
                
                if is_exact:
                    exact_matches += 1
                partial_scores.append(partial_score)
                
                results.append({
                    "query": query,
                    "expected": expected_sql,
                    "generated": generated_sql,
                    "exact_match": is_exact,
                    "partial_score": partial_score
                })
                
                if (i + 1) % 10 == 0:
                    print(f"Procesados {i + 1}/{len(test_pairs)} pares")
            
            except Exception as e:
                print(f"Error procesando par {i}: {e}")
                continue
        
        # 4. Calcular métricas finales
        exact_match_rate = exact_matches / len(test_pairs) if test_pairs else 0.0
        avg_partial_score = sum(partial_scores) / len(partial_scores) if partial_scores else 0.0
        
        # 5. Guardar resultados
        results_dir = "backend/verify"
        os.makedirs(results_dir, exist_ok=True)
        results_path = os.path.join(results_dir, "results.txt")
        
        with open(results_path, 'w', encoding='utf-8') as f:
            f.write("=== RESULTADOS DE VERIFICACIÓN ===\n\n")
            f.write(f"Total de pares evaluados: {len(test_pairs)}\n")
            f.write(f"Exact Match Rate: {exact_match_rate:.2%}\n")
            f.write(f"Average Partial Match (F1): {avg_partial_score:.4f}\n\n")
            f.write("=" * 50 + "\n\n")
            
            for i, result in enumerate(results, 1):
                f.write(f"Par {i}:\n")
                f.write(f"  Query: {result['query']}\n")
                f.write(f"  Expected: {result['expected']}\n")
                f.write(f"  Generated: {result['generated']}\n")
                f.write(f"  Exact Match: {result['exact_match']}\n")
                f.write(f"  Partial Score: {result['partial_score']:.4f}\n")
                f.write("\n")
        
        print(f"Resultados guardados en {results_path}")
        
        return {
            "status": "success",
            "total_pairs": len(test_pairs),
            "exact_match_rate": exact_match_rate,
            "average_partial_match": avg_partial_score,
            "exact_matches": exact_matches,
            "results_path": results_path
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en verificación: {str(e)}")

