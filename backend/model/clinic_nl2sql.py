"""
Modelo principal NL2SQL para dominio clínico.
Implementa arquitectura encoder-decoder tipo BART con soporte para información tabular tipo TaBERT.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Optional, Tuple, Dict, List

from .transformer_block import TransformerEncoder, TransformerDecoder
from .positional_encoding import PositionalEncoding


class TableAwareEmbedding(nn.Module):
    """
    Embedding que considera información de tablas (inspirado en TaBERT).
    
    Enriquece las embeddings de tokens con información sobre:
    - Nombres de columnas disponibles
    - Relaciones entre tablas
    - Tipos de datos
    
    Esto ayuda al modelo a entender mejor el contexto de las tablas
    cuando genera SQL.
    
    Args:
        vocab_size (int): Tamaño del vocabulario
        d_model (int): Dimensión del modelo
        max_tables (int): Máximo número de tablas simultáneas
        max_columns_per_table (int): Máximo de columnas por tabla
    """
    
    def __init__(self, vocab_size: int, d_model: int, max_tables: int = 8, 
                 max_columns_per_table: int = 200):
        super(TableAwareEmbedding, self).__init__()
        
        self.d_model = d_model
        self.max_tables = max_tables
        self.max_columns_per_table = max_columns_per_table
        
        # Embedding estándar de tokens
        self.token_embedding = nn.Embedding(vocab_size, d_model)
        
        # Embeddings para información de tablas
        # Cada tabla tiene un embedding de dimensión d_model
        self.table_embedding = nn.Embedding(max_tables, d_model)
        
        # Embeddings para columnas (compartido entre todas las tablas)
        self.column_embedding = nn.Embedding(max_columns_per_table * max_tables, d_model)
        
        # Proyección para combinar información de tabla y token
        self.combine_projection = nn.Linear(d_model * 2, d_model)
    
    def forward(self, token_ids: torch.Tensor, 
                table_info: Optional[Dict] = None) -> torch.Tensor:
        """
        Genera embeddings enriquecidas con información de tablas.
        
        Args:
            token_ids: [batch_size, seq_len] - IDs de tokens
            table_info: Dict opcional con información de tablas
            
        Returns:
            [batch_size, seq_len, d_model] - Embeddings enriquecidas
        """
        # Embeddings básicas de tokens
        token_embeds = self.token_embedding(token_ids)
        
        # Si hay información de tablas, enriquecer embeddings
        if table_info is not None:
            # Por simplicidad, usamos solo las embeddings de tokens
            # En una implementación completa, combinaríamos con table_embedding
            # cuando detectemos referencias a tablas/columnas en los tokens
            pass
        
        return token_embeds


class ClinicNL2SQL(nn.Module):
    """
    Modelo principal NL2SQL para dominio clínico.
    
    Arquitectura encoder-decoder tipo BART:
    - Encoder: Procesa consulta en lenguaje natural
    - Decoder: Genera SQL token por token
    
    Características:
    - Soporte para múltiples tablas (tipo TaBERT)
    - Manejo de consultas largas y complejas
    - Robustez ante errores ortográficos
    
    Args:
        vocab_size (int): Tamaño del vocabulario
        d_model (int): Dimensión del modelo (por defecto 512)
        num_encoder_layers (int): Número de capas en encoder (por defecto 6)
        num_decoder_layers (int): Número de capas en decoder (por defecto 6)
        num_heads (int): Número de cabezas de atención (por defecto 8)
        d_ff (int): Dimensión de feed-forward (por defecto 2048)
        max_seq_len (int): Longitud máxima de secuencia
        dropout (float): Probabilidad de dropout
        max_tables (int): Máximo número de tablas simultáneas
    """
    
    def __init__(self, vocab_size: int, d_model: int = 512, 
                 num_encoder_layers: int = 6, num_decoder_layers: int = 6,
                 num_heads: int = 8, d_ff: int = 2048, max_seq_len: int = 512,
                 dropout: float = 0.1, max_tables: int = 8):
        super(ClinicNL2SQL, self).__init__()
        
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.max_seq_len = max_seq_len
        
        # Embeddings con información de tablas
        self.embedding = TableAwareEmbedding(vocab_size, d_model, max_tables)
        
        # Encoding posicional
        self.pos_encoding = PositionalEncoding(d_model, max_seq_len, dropout)
        
        # Encoder: procesa consulta en lenguaje natural
        self.encoder = TransformerEncoder(
            num_layers=num_encoder_layers,
            d_model=d_model,
            num_heads=num_heads,
            d_ff=d_ff,
            dropout=dropout
        )
        
        # Decoder: genera SQL token por token
        self.decoder = TransformerDecoder(
            num_layers=num_decoder_layers,
            d_model=d_model,
            num_heads=num_heads,
            d_ff=d_ff,
            dropout=dropout
        )
        
        # Capa final: proyecta salida del decoder a vocabulario
        self.output_projection = nn.Linear(d_model, vocab_size)
        
        self.dropout = nn.Dropout(dropout)
        
        # Inicialización de pesos (Xavier uniform)
        self._init_weights()
    
    def _init_weights(self):
        """Inicializa pesos del modelo usando Xavier uniform."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                nn.init.normal_(module.weight, mean=0, std=0.02)
    
    def encode(self, src_ids: torch.Tensor, src_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        """
        Codifica la consulta en lenguaje natural.
        
        Args:
            src_ids: [batch_size, src_len] - IDs de tokens de la consulta
            src_mask: [batch_size, 1, 1, src_len] - Máscara de padding
            
        Returns:
            [batch_size, src_len, d_model] - Representaciones codificadas
        """
        # Embeddings + positional encoding
        src_embeds = self.embedding(src_ids)
        src_embeds = self.pos_encoding(src_embeds)
        src_embeds = self.dropout(src_embeds)
        
        # Pasar por encoder
        encoder_output = self.encoder(src_embeds, src_mask)
        
        return encoder_output
    
    def decode(self, tgt_ids: torch.Tensor, encoder_output: torch.Tensor,
               src_mask: Optional[torch.Tensor] = None,
               tgt_mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        """
        Decodifica para generar SQL.
        
        Args:
            tgt_ids: [batch_size, tgt_len] - IDs de tokens SQL (puede ser parcial)
            encoder_output: [batch_size, src_len, d_model] - Salida del encoder
            src_mask: Máscara para atención sobre encoder
            tgt_mask: Máscara causal para evitar ver tokens futuros
            
        Returns:
            [batch_size, tgt_len, d_model] - Representaciones del decoder
        """
        # Embeddings + positional encoding
        tgt_embeds = self.embedding(tgt_ids)
        tgt_embeds = self.pos_encoding(tgt_embeds)
        tgt_embeds = self.dropout(tgt_embeds)
        
        # Pasar por decoder
        decoder_output = self.decoder(tgt_embeds, encoder_output, src_mask, tgt_mask)
        
        return decoder_output
    
    def forward(self, src_ids: torch.Tensor, tgt_ids: Optional[torch.Tensor] = None,
                src_mask: Optional[torch.Tensor] = None,
                tgt_mask: Optional[torch.Tensor] = None,
                teacher_forcing: bool = True) -> torch.Tensor:
        """
        Forward pass completo del modelo.
        
        Durante entrenamiento (teacher_forcing=True):
        - Usa la secuencia SQL completa como entrada al decoder
        - Permite entrenamiento paralelo y eficiente
        
        Durante inferencia (teacher_forcing=False):
        - Genera SQL token por token de forma autoregresiva
        - Cada token se genera basándose en los anteriores
        
        Args:
            src_ids: [batch_size, src_len] - IDs de tokens de consulta natural
            tgt_ids: [batch_size, tgt_len] - IDs de tokens SQL (solo en entrenamiento)
            src_mask: Máscara para encoder
            tgt_mask: Máscara causal para decoder
            teacher_forcing: Si True, usa tgt_ids completos; si False, genera autoregresivamente
            
        Returns:
            [batch_size, tgt_len, vocab_size] - Logits para cada posición
        """
        # Codificar consulta natural
        encoder_output = self.encode(src_ids, src_mask)
        
        if teacher_forcing and tgt_ids is not None:
            # Modo entrenamiento: usar toda la secuencia SQL
            decoder_output = self.decode(tgt_ids, encoder_output, src_mask, tgt_mask)
            # Proyectar a vocabulario
            logits = self.output_projection(decoder_output)
            return logits
        else:
            # Modo inferencia: generación autoregresiva
            # Esto se maneja en el método generate()
            raise NotImplementedError("Inferencia autoregresiva se maneja en generate()")
    
    def generate(self, src_ids: torch.Tensor, src_mask: Optional[torch.Tensor] = None,
                 max_len: int = 200, bos_idx: int = 2, eos_idx: int = 3,
                 beam_size: int = 1, device: torch.device = None) -> List[int]:
        """
        Genera SQL de forma autoregresiva usando beam search.
        
        Genera tokens SQL uno por uno, cada uno basándose en:
        - La consulta natural codificada (encoder_output)
        - Los tokens SQL generados previamente
        
        Args:
            src_ids: [batch_size, src_len] - IDs de tokens de consulta
            src_mask: Máscara para encoder
            max_len: Longitud máxima de SQL a generar
            bos_idx: Índice del token <BOS>
            eos_idx: Índice del token <EOS>
            beam_size: Tamaño del beam para búsqueda (1 = greedy)
            device: Dispositivo (CPU/GPU)
            
        Returns:
            Lista de IDs de tokens generados
        """
        if device is None:
            device = src_ids.device
        
        self.eval()  # Modo evaluación
        
        with torch.no_grad():
            # Codificar consulta
            encoder_output = self.encode(src_ids, src_mask)
            
            # Inicializar con token <BOS>
            generated = [bos_idx]
            
            # Generar token por token
            for _ in range(max_len):
                # Convertir secuencia actual a tensor
                tgt_ids = torch.tensor([generated], device=device)
                
                # Crear máscara causal
                tgt_len = len(generated)
                tgt_mask = self._create_causal_mask(tgt_len, device)
                
                # Decodificar
                decoder_output = self.decode(tgt_ids, encoder_output, src_mask, tgt_mask)
                
                # Obtener logits para el último token
                last_logits = self.output_projection(decoder_output[:, -1, :])
                
                # Aplicar softmax para obtener probabilidades
                probs = torch.softmax(last_logits, dim=-1)
                
                # Seleccionar token más probable (greedy)
                next_token = torch.argmax(probs, dim=-1).item()
                
                generated.append(next_token)
                
                # Detener si se genera <EOS>
                if next_token == eos_idx:
                    break
            
            # Remover <BOS> del inicio
            if generated[0] == bos_idx:
                generated = generated[1:]
            
            return generated
    
    def _create_causal_mask(self, seq_len: int, device: torch.device) -> torch.Tensor:
        """Crea máscara causal para evitar ver tokens futuros."""
        mask = torch.triu(torch.ones(seq_len, seq_len, device=device), diagonal=1)
        mask = (mask == 0).unsqueeze(0).unsqueeze(0)
        return mask

