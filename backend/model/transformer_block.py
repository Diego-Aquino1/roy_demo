"""
Bloques Transformer: Encoder y Decoder implementados desde cero.
Basados en la arquitectura "Attention is All You Need" adaptada para NL2SQL.
"""

import torch
import torch.nn as nn
import numpy as np


class MultiHeadAttention(nn.Module):
    """
    Mecanismo de atención multi-cabeza (Multi-Head Attention).
    
    Divide la atención en múltiples "cabezas" paralelas, cada una aprendiendo
    diferentes tipos de relaciones entre tokens. Luego combina las salidas.
    
    Args:
        d_model (int): Dimensión del modelo
        num_heads (int): Número de cabezas de atención
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, d_model: int, num_heads: int, dropout: float = 0.1):
        super(MultiHeadAttention, self).__init__()
        
        assert d_model % num_heads == 0, "d_model debe ser divisible por num_heads"
        
        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads  # Dimensión por cabeza
        
        # Proyecciones lineales para Query, Key, Value
        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        
        # Proyección final para combinar todas las cabezas
        self.W_o = nn.Linear(d_model, d_model)
        
        self.dropout = nn.Dropout(dropout)
        self.scale = np.sqrt(self.d_k)  # Factor de escala para estabilizar gradients
    
    def forward(self, query: torch.Tensor, key: torch.Tensor, value: torch.Tensor, 
                mask: torch.Tensor = None) -> torch.Tensor:
        """
        Calcula atención multi-cabeza.
        
        Args:
            query: [batch_size, seq_len_q, d_model]
            key: [batch_size, seq_len_k, d_model]
            value: [batch_size, seq_len_v, d_model]
            mask: Máscara para evitar atención a tokens inválidos
            
        Returns:
            Tensor de atención: [batch_size, seq_len_q, d_model]
        """
        batch_size = query.size(0)
        
        # Proyectar y dividir en cabezas
        # [batch_size, seq_len, d_model] -> [batch_size, seq_len, num_heads, d_k]
        # -> [batch_size, num_heads, seq_len, d_k]
        Q = self.W_q(query).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        K = self.W_k(key).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        V = self.W_v(value).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        
        # Calcular atención: Q @ K^T / sqrt(d_k)
        scores = torch.matmul(Q, K.transpose(-2, -1)) / self.scale
        
        # Aplicar máscara si existe (valores grandes negativos se vuelven ~0 después de softmax)
        if mask is not None:
            scores = scores.masked_fill(mask == 0, -1e9)
        
        # Softmax sobre la última dimensión (normalizar atención)
        attention_weights = torch.softmax(scores, dim=-1)
        attention_weights = self.dropout(attention_weights)
        
        # Aplicar atención a los valores
        # [batch_size, num_heads, seq_len_q, d_k]
        attention_output = torch.matmul(attention_weights, V)
        
        # Concatenar cabezas: [batch_size, seq_len_q, num_heads, d_k]
        # -> [batch_size, seq_len_q, d_model]
        attention_output = attention_output.transpose(1, 2).contiguous().view(
            batch_size, -1, self.d_model
        )
        
        # Proyección final
        return self.W_o(attention_output)


class FeedForward(nn.Module):
    """
    Red Feed-Forward de dos capas con activación ReLU.
    
    Aplica transformaciones no lineales a cada posición de la secuencia
    de forma independiente. Es parte esencial del bloque Transformer.
    
    Args:
        d_model (int): Dimensión del modelo
        d_ff (int): Dimensión de la capa oculta (normalmente 4x d_model)
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super(FeedForward, self).__init__()
        
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(dropout)
        self.activation = nn.ReLU()
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass: Linear -> ReLU -> Dropout -> Linear
        
        Args:
            x: [batch_size, seq_len, d_model]
            
        Returns:
            [batch_size, seq_len, d_model]
        """
        return self.linear2(self.dropout(self.activation(self.linear1(x))))


class TransformerEncoderLayer(nn.Module):
    """
    Capa única del Encoder Transformer.
    
    Contiene:
    1. Self-attention (atención sobre la propia secuencia)
    2. Feed-forward network
    3. Normalización y conexiones residuales
    
    Args:
        d_model (int): Dimensión del modelo
        num_heads (int): Número de cabezas de atención
        d_ff (int): Dimensión de la capa feed-forward
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, d_model: int, num_heads: int, d_ff: int, dropout: float = 0.1):
        super(TransformerEncoderLayer, self).__init__()
        
        self.self_attn = MultiHeadAttention(d_model, num_heads, dropout)
        self.feed_forward = FeedForward(d_model, d_ff, dropout)
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor, mask: torch.Tensor = None) -> torch.Tensor:
        """
        Forward pass con conexiones residuales.
        
        Args:
            x: [batch_size, seq_len, d_model]
            mask: Máscara para atención
            
        Returns:
            [batch_size, seq_len, d_model]
        """
        # Self-attention con conexión residual y normalización
        attn_output = self.self_attn(x, x, x, mask)
        x = self.norm1(x + self.dropout(attn_output))
        
        # Feed-forward con conexión residual y normalización
        ff_output = self.feed_forward(x)
        x = self.norm2(x + self.dropout(ff_output))
        
        return x


class TransformerDecoderLayer(nn.Module):
    """
    Capa única del Decoder Transformer.
    
    Contiene:
    1. Self-attention (atención sobre tokens generados hasta ahora)
    2. Cross-attention (atención sobre la salida del encoder)
    3. Feed-forward network
    4. Normalización y conexiones residuales
    
    Args:
        d_model (int): Dimensión del modelo
        num_heads (int): Número de cabezas de atención
        d_ff (int): Dimensión de la capa feed-forward
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, d_model: int, num_heads: int, d_ff: int, dropout: float = 0.1):
        super(TransformerDecoderLayer, self).__init__()
        
        self.self_attn = MultiHeadAttention(d_model, num_heads, dropout)
        self.cross_attn = MultiHeadAttention(d_model, num_heads, dropout)
        self.feed_forward = FeedForward(d_model, d_ff, dropout)
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)
        self.norm3 = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)
    
    def forward(self, x: torch.Tensor, encoder_output: torch.Tensor,
                src_mask: torch.Tensor = None, tgt_mask: torch.Tensor = None) -> torch.Tensor:
        """
        Forward pass del decoder.
        
        Args:
            x: Output del decoder hasta ahora [batch_size, tgt_len, d_model]
            encoder_output: Salida del encoder [batch_size, src_len, d_model]
            src_mask: Máscara para atención sobre encoder
            tgt_mask: Máscara para self-attention (evita ver tokens futuros)
            
        Returns:
            [batch_size, tgt_len, d_model]
        """
        # Self-attention sobre tokens generados (con máscara causal)
        attn_output = self.self_attn(x, x, x, tgt_mask)
        x = self.norm1(x + self.dropout(attn_output))
        
        # Cross-attention: decoder atiende a encoder
        cross_attn_output = self.cross_attn(x, encoder_output, encoder_output, src_mask)
        x = self.norm2(x + self.dropout(cross_attn_output))
        
        # Feed-forward
        ff_output = self.feed_forward(x)
        x = self.norm3(x + self.dropout(ff_output))
        
        return x


class TransformerEncoder(nn.Module):
    """
    Encoder Transformer completo (stack de capas).
    
    Procesa la consulta en lenguaje natural y genera representaciones
    contextualizadas que el decoder usará para generar SQL.
    
    Args:
        num_layers (int): Número de capas encoder
        d_model (int): Dimensión del modelo
        num_heads (int): Número de cabezas de atención
        d_ff (int): Dimensión de feed-forward
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, num_layers: int, d_model: int, num_heads: int, 
                 d_ff: int, dropout: float = 0.1):
        super(TransformerEncoder, self).__init__()
        
        self.layers = nn.ModuleList([
            TransformerEncoderLayer(d_model, num_heads, d_ff, dropout)
            for _ in range(num_layers)
        ])
    
    def forward(self, x: torch.Tensor, mask: torch.Tensor = None) -> torch.Tensor:
        """
        Forward pass a través de todas las capas.
        
        Args:
            x: [batch_size, seq_len, d_model]
            mask: Máscara de atención
            
        Returns:
            [batch_size, seq_len, d_model]
        """
        for layer in self.layers:
            x = layer(x, mask)
        return x


class TransformerDecoder(nn.Module):
    """
    Decoder Transformer completo (stack de capas).
    
    Genera SQL token por token, usando información del encoder
    y los tokens SQL generados previamente.
    
    Args:
        num_layers (int): Número de capas decoder
        d_model (int): Dimensión del modelo
        num_heads (int): Número de cabezas de atención
        d_ff (int): Dimensión de feed-forward
        dropout (float): Probabilidad de dropout
    """
    
    def __init__(self, num_layers: int, d_model: int, num_heads: int, 
                 d_ff: int, dropout: float = 0.1):
        super(TransformerDecoder, self).__init__()
        
        self.layers = nn.ModuleList([
            TransformerDecoderLayer(d_model, num_heads, d_ff, dropout)
            for _ in range(num_layers)
        ])
    
    def forward(self, x: torch.Tensor, encoder_output: torch.Tensor,
                src_mask: torch.Tensor = None, tgt_mask: torch.Tensor = None) -> torch.Tensor:
        """
        Forward pass a través de todas las capas.
        
        Args:
            x: Tokens del decoder [batch_size, tgt_len, d_model]
            encoder_output: Salida del encoder [batch_size, src_len, d_model]
            src_mask: Máscara para atención sobre encoder
            tgt_mask: Máscara causal (evita ver tokens futuros)
            
        Returns:
            [batch_size, tgt_len, d_model]
        """
        for layer in self.layers:
            x = layer(x, encoder_output, src_mask, tgt_mask)
        return x

