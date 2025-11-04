"""
Positional Encoding para Transformer.
Implementa encoding posicional sinusoidal desde cero usando solo PyTorch y NumPy.
"""

import torch
import torch.nn as nn
import numpy as np


class PositionalEncoding(nn.Module):
    """
    Codificación posicional sinusoidal para secuencias.
    
    Esta clase implementa el encoding posicional descrito en "Attention is All You Need".
    Usa funciones seno y coseno de diferentes frecuencias para codificar la posición
    de cada token en la secuencia.
    
    Args:
        d_model (int): Dimensión del modelo (debe ser par)
        max_len (int): Longitud máxima de secuencia esperada
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, d_model: int, max_len: int = 5000, dropout: float = 0.1):
        super(PositionalEncoding, self).__init__()
        
        # Validar que d_model sea par para que funcione el encoding
        if d_model % 2 != 0:
            raise ValueError("d_model debe ser par para positional encoding")
        
        self.dropout = nn.Dropout(p=dropout)
        
        # Crear matriz de encoding posicional [max_len, d_model]
        # Usamos numpy para crear la matriz y luego la convertimos a tensor
        pe = torch.zeros(max_len, d_model)
        
        # Crear vector de posiciones [max_len, 1]
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        
        # Calcular el divisor para las frecuencias: 10000^(2i/d_model)
        # Dividimos por 2 porque usamos pares de dimensiones (seno y coseno)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * 
                             (-np.log(10000.0) / d_model))
        
        # Aplicar seno a las posiciones pares
        pe[:, 0::2] = torch.sin(position * div_term)
        # Aplicar coseno a las posiciones impares
        pe[:, 1::2] = torch.cos(position * div_term)
        
        # Agregar dimensión de batch: [1, max_len, d_model]
        pe = pe.unsqueeze(0)
        
        # Registrar como buffer (no es parámetro entrenable, pero debe guardarse)
        self.register_buffer('pe', pe)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Aplica encoding posicional a la entrada.
        
        Args:
            x: Tensor de forma [batch_size, seq_len, d_model]
            
        Returns:
            Tensor con encoding posicional agregado: [batch_size, seq_len, d_model]
        """
        # Sumar el encoding posicional a las embeddings
        # x.size(1) es la longitud de la secuencia actual
        x = x + self.pe[:, :x.size(1), :]
        # Aplicar dropout para regularización
        return self.dropout(x)

