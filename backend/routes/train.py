"""
Ruta de entrenamiento del modelo NL2SQL.
Implementa el loop de entrenamiento completo con PyTorch.
"""

import os
import random
import torch
import torch.nn as nn
import torch.optim as optim
from typing import Dict, List, Tuple
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model.clinic_nl2sql import ClinicNL2SQL
from model.utils import (
    Vocabulary, tokenize_natural_language, tokenize_sql,
    build_vocabulary_from_files, load_training_pairs,
    create_padding_mask, create_causal_mask
)
from model.noise_augmentation import add_noise


router = APIRouter()


class TrainRequest(BaseModel):
    """Request para entrenar el modelo."""
    epochs: int = 300
    batch_size: int = 16
    learning_rate: float = 0.0001
    train_data_path: str = "backend/training/training_data/train_pairs.csv"
    vocab_dir: str = "backend/training/vocab"
    checkpoint_dir: str = "backend/checkpoints"
    device: str = "cpu"  # "cpu" o "cuda"


def encode_sequence(tokens: List[str], vocab: Vocabulary, max_len: int = 512,
                    add_bos: bool = False, add_eos: bool = False,
                    pad_idx: int = 0) -> List[int]:
    """
    Codifica una secuencia de tokens a índices.
    
    Args:
        tokens: Lista de tokens
        vocab: Vocabulario
        max_len: Longitud máxima
        add_bos: Si True, agrega token <BOS> al inicio
        add_eos: Si True, agrega token <EOS> al final
        pad_idx: Índice del token PAD
        
    Returns:
        Lista de índices codificados
    """
    indices = []
    
    if add_bos:
        indices.append(vocab.token_to_index(vocab.BOS_TOKEN))
    
    # Codificar tokens
    for token in tokens:
        indices.append(vocab.token_to_index(token))
    
    if add_eos:
        indices.append(vocab.token_to_index(vocab.EOS_TOKEN))
    
    # Padding
    while len(indices) < max_len:
        indices.append(pad_idx)
    
    # Truncar si es muy largo
    return indices[:max_len]


@router.post("/train")
async def train_model(request: TrainRequest):
    """
    Endpoint para entrenar el modelo NL2SQL.
    
    Proceso:
    1. Cargar datos de entrenamiento
    2. Construir vocabulario
    3. Inicializar modelo
    4. Loop de entrenamiento con PyTorch
    5. Guardar checkpoint final
    
    Durante el entrenamiento:
    - Se aplica "teacher forcing": el decoder recibe la secuencia SQL completa
    - Se calcula pérdida entre predicción y SQL esperado
    - Se optimiza con AdamW
    - Se aplica ruido ortográfico a las consultas para robustez
    """
    try:
        # Configurar dispositivo
        device = torch.device(request.device)
        if request.device == "cuda" and not torch.cuda.is_available():
            print("CUDA no disponible, usando CPU")
            device = torch.device("cpu")
        
        print(f"Iniciando entrenamiento en {device}")
        
        # 1. Cargar datos de entrenamiento
        print("Cargando datos de entrenamiento...")
        training_data = load_training_pairs(request.train_data_path)
        
        if not training_data:
            raise HTTPException(
                status_code=400,
                detail=f"No se encontraron datos en {request.train_data_path}"
            )
        
        print(f"Cargados {len(training_data)} pares de entrenamiento")
        
        # 2. Construir vocabulario
        print("Construyendo vocabulario...")
        vocab = build_vocabulary_from_files(request.vocab_dir, training_data)
        vocab_size = len(vocab)
        print(f"Vocabulario construido: {vocab_size} tokens")
        
        # Guardar vocabulario
        vocab_path = os.path.join(request.checkpoint_dir, "vocab_map.pth")
        os.makedirs(request.checkpoint_dir, exist_ok=True)
        torch.save({
            'token_to_idx': vocab.token_to_idx,
            'idx_to_token': vocab.idx_to_token,
            'token_counts': vocab.token_counts
        }, vocab_path)
        print(f"Vocabulario guardado en {vocab_path}")
        
        # 3. Inicializar modelo
        print("Inicializando modelo...")
        model = ClinicNL2SQL(
            vocab_size=vocab_size,
            d_model=512,
            num_encoder_layers=6,
            num_decoder_layers=6,
            num_heads=8,
            d_ff=2048,
            max_seq_len=512,
            dropout=0.1
        ).to(device)
        
        # 4. Configurar optimizador y función de pérdida
        # AdamW: variante de Adam con decaimiento de pesos mejorado
        # Útil para entrenar transformers y evitar overfitting
        optimizer = optim.AdamW(model.parameters(), lr=request.learning_rate, weight_decay=0.01)
        
        # CrossEntropyLoss: estándar para tareas de generación de secuencias
        # Calcula pérdida entre logits predichos y tokens esperados
        criterion = nn.CrossEntropyLoss(ignore_index=vocab.token_to_index(vocab.PAD_TOKEN))
        
        # 5. Loop de entrenamiento
        print(f"Iniciando entrenamiento por {request.epochs} épocas...")
        model.train()
        
        for epoch in range(request.epochs):
            # Mezclar datos cada época para mejor generalización
            random.shuffle(training_data)
            
            total_loss = 0.0
            num_batches = 0
            
            # Procesar en batches
            for i in range(0, len(training_data), request.batch_size):
                batch = training_data[i:i + request.batch_size]
                
                # Preparar batch
                src_batch = []
                tgt_batch = []
                
                for query, sql in batch:
                    # Aplicar ruido ortográfico para robustez
                    # Esto simula errores de tipeo que el modelo debe manejar
                    noisy_query = add_noise(query, noise_prob=0.1)
                    
                    # Tokenizar
                    nl_tokens = tokenize_natural_language(noisy_query)
                    sql_tokens = tokenize_sql(sql)
                    
                    # Codificar a índices
                    src_ids = encode_sequence(nl_tokens, vocab, max_len=256, pad_idx=vocab.token_to_index(vocab.PAD_TOKEN))
                    tgt_ids = encode_sequence(sql_tokens, vocab, max_len=256, 
                                            add_bos=True, add_eos=True,
                                            pad_idx=vocab.token_to_index(vocab.PAD_TOKEN))
                    
                    src_batch.append(src_ids)
                    tgt_batch.append(tgt_ids)
                
                # Convertir a tensores
                src_tensor = torch.tensor(src_batch, device=device)
                tgt_input = torch.tensor(tgt_batch, device=device)
                
                # Para teacher forcing: la entrada al decoder es tgt_ids[:-1]
                # y la salida esperada es tgt_ids[1:]
                tgt_input_decoder = tgt_input[:, :-1]
                tgt_output = tgt_input[:, 1:]
                
                # Crear máscaras
                src_mask = create_padding_mask(src_tensor, pad_idx=vocab.token_to_index(vocab.PAD_TOKEN))
                tgt_mask = create_causal_mask(tgt_input_decoder.size(1), device)
                
                # Forward pass
                # Teacher forcing: el decoder recibe la secuencia SQL completa
                # Esto permite entrenamiento paralelo y más eficiente
                logits = model(src_tensor, tgt_input_decoder, src_mask, tgt_mask, teacher_forcing=True)
                
                # Calcular pérdida
                # Reshape: [batch, seq_len, vocab_size] -> [batch*seq_len, vocab_size]
                # Target: [batch, seq_len] -> [batch*seq_len]
                loss = criterion(logits.reshape(-1, vocab_size), tgt_output.reshape(-1))
                
                # Backward pass
                optimizer.zero_grad()  # Limpiar gradientes anteriores
                loss.backward()  # Calcular gradientes
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)  # Clipping para estabilidad
                optimizer.step()  # Actualizar parámetros
                
                total_loss += loss.item()
                num_batches += 1
            
            # Logging cada 10 épocas
            if epoch % 10 == 0 or epoch == request.epochs - 1:
                avg_loss = total_loss / num_batches if num_batches > 0 else 0.0
                print(f"Epoch {epoch:3d}/{request.epochs} | Loss: {avg_loss:.4f}")
        
        # 6. Guardar modelo final
        checkpoint_path = os.path.join(request.checkpoint_dir, f"model_epoch{request.epochs}.pth")
        torch.save({
            'model_state_dict': model.state_dict(),
            'vocab_size': vocab_size,
            'd_model': 512,
            'num_encoder_layers': 6,
            'num_decoder_layers': 6,
            'num_heads': 8,
            'd_ff': 2048,
            'epoch': request.epochs,
            'loss': avg_loss
        }, checkpoint_path)
        
        print(f"Modelo guardado en {checkpoint_path}")
        
        return {
            "status": "success",
            "message": f"Entrenamiento completado en {request.epochs} épocas",
            "final_loss": avg_loss,
            "vocab_size": vocab_size,
            "checkpoint_path": checkpoint_path
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en entrenamiento: {str(e)}")

