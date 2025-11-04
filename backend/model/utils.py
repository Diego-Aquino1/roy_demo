"""
Utilidades para tokenización, lectura de CSV, detección de relaciones y manejo de vocabulario.
Implementadas desde cero usando solo Python estándar, PyTorch y NumPy.
"""

import csv
import re
import os
from typing import List, Dict, Tuple, Set, Optional
import numpy as np
import torch


class Vocabulary:
    """
    Vocabulario para tokenización de texto natural y SQL.
    
    Maneja la conversión entre tokens (palabras) e índices numéricos.
    Incluye tokens especiales: <PAD>, <UNK>, <BOS>, <EOS>
    """
    
    def __init__(self):
        # Tokens especiales
        self.PAD_TOKEN = "<PAD>"
        self.UNK_TOKEN = "<UNK>"
        self.BOS_TOKEN = "<BOS>"  # Beginning of Sequence
        self.EOS_TOKEN = "<EOS>"  # End of Sequence
        
        # Mapeos token -> índice e índice -> token
        self.token_to_idx: Dict[str, int] = {}
        self.idx_to_token: Dict[int, str] = {}
        
        # Contadores para frecuencia (útil para limpiar vocabulario)
        self.token_counts: Dict[str, int] = {}
        
        # Agregar tokens especiales primero
        self._add_token(self.PAD_TOKEN)
        self._add_token(self.UNK_TOKEN)
        self._add_token(self.BOS_TOKEN)
        self._add_token(self.EOS_TOKEN)
    
    def _add_token(self, token: str):
        """Agrega un token al vocabulario si no existe."""
        if token not in self.token_to_idx:
            idx = len(self.token_to_idx)
            self.token_to_idx[token] = idx
            self.idx_to_token[idx] = token
            self.token_counts[token] = 0
    
    def add_token(self, token: str):
        """Agrega un token y actualiza su contador."""
        self._add_token(token)
        self.token_counts[token] = self.token_counts.get(token, 0) + 1
    
    def token_to_index(self, token: str) -> int:
        """Convierte token a índice. Retorna índice de UNK si no existe."""
        return self.token_to_idx.get(token, self.token_to_idx[self.UNK_TOKEN])
    
    def index_to_token(self, idx: int) -> str:
        """Convierte índice a token."""
        return self.idx_to_token.get(idx, self.UNK_TOKEN)
    
    def __len__(self) -> int:
        """Tamaño del vocabulario."""
        return len(self.token_to_idx)
    
    def encode(self, tokens: List[str]) -> List[int]:
        """Convierte lista de tokens a lista de índices."""
        return [self.token_to_index(token) for token in tokens]
    
    def decode(self, indices: List[int]) -> List[str]:
        """Convierte lista de índices a lista de tokens."""
        return [self.index_to_token(idx) for idx in indices]


def tokenize_natural_language(text: str) -> List[str]:
    """
    Tokeniza texto en lenguaje natural (inglés).
    
    Divide el texto en palabras, convierte a minúsculas y maneja
    puntuación básica. No usa librerías externas de NLP.
    
    Args:
        text: Texto en inglés
        
    Returns:
        Lista de tokens (palabras)
    """
    # Convertir a minúsculas
    text = text.lower()
    
    # Separar puntuación de palabras (mantener algunos caracteres especiales)
    # Reemplazar puntuación con espacios
    text = re.sub(r'[^\w\s\-]', ' ', text)
    
    # Dividir por espacios y filtrar vacíos
    tokens = [token for token in text.split() if token.strip()]
    
    return tokens


def tokenize_sql(sql: str) -> List[str]:
    """
    Tokeniza una consulta SQL.
    
    Divide SQL en tokens especiales: palabras clave, operadores, 
    nombres de tablas/columnas, valores, etc.
    
    Args:
        sql: Consulta SQL
        
    Returns:
        Lista de tokens SQL
    """
    # Convertir a minúsculas para normalización
    sql = sql.lower().strip()
    
    # Lista de tokens SQL
    tokens = []
    
    # Patrones para diferentes tipos de tokens SQL
    # Operadores y símbolos especiales
    sql_patterns = [
        r'>=', r'<=', r'<>', r'!=', r'==',  # Operadores compuestos primero
        r'[(),;]',  # Paréntesis, comas, punto y coma
        r'[=<>!]',  # Operadores simples
        r'[\+\-*/]',  # Operadores aritméticos
    ]
    
    # Dividir SQL manteniendo los delimitadores
    # Usamos una expresión regular para dividir pero mantener los delimitadores
    parts = []
    current = sql
    
    for pattern in sql_patterns:
        parts = []
        for part in re.split(f'({pattern})', current):
            if part.strip():
                parts.append(part.strip())
        current = ' '.join(parts)
    
    # Dividir por espacios y procesar cada parte
    for part in current.split():
        part = part.strip()
        if not part:
            continue
        
        # Si es un número, mantenerlo como está
        if re.match(r'^\d+\.?\d*$', part):
            tokens.append(part)
        # Si contiene punto, podría ser tabla.columna
        elif '.' in part:
            tokens.extend(part.split('.'))
        # Si contiene comillas, es un string literal
        elif part.startswith("'") or part.startswith('"'):
            tokens.append(part)
        else:
            tokens.append(part)
    
    return tokens


def load_csv_schema(csv_path: str) -> Dict[str, List[str]]:
    """
    Carga el esquema de un CSV (nombres de columnas y tipos aproximados).
    
    Lee la primera fila del CSV para obtener nombres de columnas
    y opcionalmente infiere tipos de datos básicos.
    
    Args:
        csv_path: Ruta al archivo CSV
        
    Returns:
        Dict con 'columns' (lista de nombres) y 'sample_data' (primera fila de datos)
    """
    schema = {
        'columns': [],
        'sample_data': [],
        'table_name': os.path.splitext(os.path.basename(csv_path))[0]
    }
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            # Leer encabezados
            schema['columns'] = next(reader)
            # Leer primera fila de datos como muestra
            try:
                schema['sample_data'] = next(reader)
            except StopIteration:
                schema['sample_data'] = []
    except Exception as e:
        print(f"Error leyendo CSV {csv_path}: {e}")
    
    return schema


def detect_table_relationships(csv_files: List[str]) -> Dict[str, List[str]]:
    """
    Detecta relaciones entre tablas basándose en nombres de columnas comunes.
    
    Busca columnas que probablemente sean claves foráneas, como:
    - patient_id, admission_id, etc.
    - Columnas que terminan en '_id'
    
    Args:
        csv_files: Lista de rutas a archivos CSV
        
    Returns:
        Dict que mapea nombre de tabla -> lista de tablas relacionadas
    """
    schemas = {}
    for csv_file in csv_files:
        schema = load_csv_schema(csv_file)
        table_name = schema['table_name']
        schemas[table_name] = schema
    
    relationships = {}
    
    # Para cada tabla, buscar relaciones con otras
    for table1, schema1 in schemas.items():
        relationships[table1] = []
        cols1 = set(schema1['columns'])
        
        # Buscar columnas que parecen IDs (claves foráneas)
        id_cols1 = {col for col in cols1 if col.endswith('_id') or col == 'id'}
        
        for table2, schema2 in schemas.items():
            if table1 == table2:
                continue
            
            cols2 = set(schema2['columns'])
            id_cols2 = {col for col in cols2 if col.endswith('_id') or col == 'id'}
            
            # Si hay columnas ID en común, hay relación
            common_ids = id_cols1.intersection(id_cols2)
            if common_ids:
                # Tomar la primera columna común como clave de relación
                relationships[table1].append({
                    'table': table2,
                    'join_key': list(common_ids)[0]
                })
    
    return relationships


def build_vocabulary_from_files(vocab_dir: str, training_data: List[Tuple[str, str]]) -> Vocabulary:
    """
    Construye vocabulario desde archivos de vocabulario y datos de entrenamiento.
    
    Carga tokens desde archivos de texto y agrega tokens encontrados
    en los datos de entrenamiento.
    
    Args:
        vocab_dir: Directorio con archivos de vocabulario
        training_data: Lista de pares (query_natural, sql_query)
        
    Returns:
        Vocabulary construido
    """
    vocab = Vocabulary()
    
    # Cargar vocabularios desde archivos
    vocab_files = {
        'sql_tokens.txt': 'sql',
        'question_keywords.txt': 'nl',
        'columns.txt': 'nl',
        'clinical_values.txt': 'nl'
    }
    
    for filename, vocab_type in vocab_files.items():
        filepath = os.path.join(vocab_dir, filename)
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    token = line.strip().lower()
                    if token:
                        vocab.add_token(token)
    
    # Agregar tokens de datos de entrenamiento
    for query, sql in training_data:
        # Tokenizar consulta natural
        nl_tokens = tokenize_natural_language(query)
        for token in nl_tokens:
            vocab.add_token(token)
        
        # Tokenizar SQL
        sql_tokens = tokenize_sql(sql)
        for token in sql_tokens:
            vocab.add_token(token)
    
    return vocab


def create_padding_mask(seq: torch.Tensor, pad_idx: int = 0) -> torch.Tensor:
    """
    Crea máscara de padding para secuencias.
    
    Args:
        seq: Tensor [batch_size, seq_len]
        pad_idx: Índice del token PAD
        
    Returns:
        Máscara [batch_size, 1, 1, seq_len] donde 1 = válido, 0 = padding
    """
    mask = (seq != pad_idx).unsqueeze(1).unsqueeze(2)
    return mask


def create_causal_mask(seq_len: int, device: torch.device) -> torch.Tensor:
    """
    Crea máscara causal para decoder (evita ver tokens futuros).
    
    Args:
        seq_len: Longitud de la secuencia
        device: Dispositivo (CPU/GPU)
        
    Returns:
        Máscara triangular inferior [1, 1, seq_len, seq_len]
    """
    mask = torch.triu(torch.ones(seq_len, seq_len, device=device), diagonal=1)
    mask = (mask == 0).unsqueeze(0).unsqueeze(0)
    return mask


def load_training_pairs(csv_path: str) -> List[Tuple[str, str]]:
    """
    Carga pares de entrenamiento desde CSV.
    
    Espera formato: natural_query,sql_query
    
    Args:
        csv_path: Ruta al CSV con pares de entrenamiento
        
    Returns:
        Lista de tuplas (query_natural, sql_query)
    """
    pairs = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if 'natural_query' in row and 'sql_query' in row:
                    pairs.append((row['natural_query'], row['sql_query']))
                elif len(row) >= 2:
                    # Si no hay headers, usar primeras dos columnas
                    values = list(row.values())
                    if len(values) >= 2:
                        pairs.append((values[0], values[1]))
    except Exception as e:
        print(f"Error cargando pares de entrenamiento: {e}")
    
    return pairs

