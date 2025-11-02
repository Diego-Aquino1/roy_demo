import pandas as pd
import torch
from transformers import BartTokenizer, BartForConditionalGeneration, AutoTokenizer, AutoModel
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class SQLGenerator:
    """
    Generador de consultas SQL a partir de lenguaje natural usando TaBERT y BART.
    """
    
    def __init__(self):
        logger.info("Inicializando modelos TaBERT y BART...")
        
        # Inicializar TaBERT para comprensión tabular
        try:
            self.tabert_tokenizer = AutoTokenizer.from_pretrained("facebook/tabert-base")
            self.tabert_model = AutoModel.from_pretrained("facebook/tabert-base")
            self.tabert_model.eval()
            logger.info("TaBERT inicializado correctamente")
        except Exception as e:
            logger.warning(f"No se pudo cargar TaBERT, usando modelo alternativo: {e}")
            # Fallback a un modelo genérico si TaBERT no está disponible
            self.tabert_tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
            self.tabert_model = AutoModel.from_pretrained("bert-base-uncased")
            self.tabert_model.eval()
        
        # Inicializar BART para generación de SQL
        try:
            self.bart_tokenizer = BartTokenizer.from_pretrained("facebook/bart-large")
            self.bart_model = BartForConditionalGeneration.from_pretrained("facebook/bart-large")
            self.bart_model.eval()
            logger.info("BART inicializado correctamente")
        except Exception as e:
            logger.warning(f"No se pudo cargar BART-large, usando BART-base: {e}")
            self.bart_tokenizer = BartTokenizer.from_pretrained("facebook/bart-base")
            self.bart_model = BartForConditionalGeneration.from_pretrained("facebook/bart-base")
            self.bart_model.eval()
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.tabert_model.to(self.device)
        self.bart_model.to(self.device)
        logger.info(f"Modelos cargados en dispositivo: {self.device}")
    
    def _infer_column_types(self, df: pd.DataFrame) -> Dict[str, str]:
        """Infiere los tipos de datos de las columnas del DataFrame."""
        type_mapping = {
            'int64': 'INTEGER',
            'float64': 'FLOAT',
            'bool': 'BOOLEAN',
            'object': 'VARCHAR',
            'datetime64[ns]': 'DATE',
            'datetime64': 'DATE'
        }
        
        column_types = {}
        for col in df.columns:
            dtype = str(df[col].dtype)
            sql_type = type_mapping.get(dtype, 'VARCHAR')
            column_types[col] = sql_type
        
        return column_types
    
    def _extract_table_context(self, df: pd.DataFrame, max_rows: int = 5) -> str:
        """
        Extrae el contexto tabular del CSV: nombres de columnas y ejemplos de filas.
        """
        # Obtener información del esquema
        column_types = self._infer_column_types(df)
        
        # Construir descripción del esquema
        schema_description = "Tabla con columnas:\n"
        for col, col_type in column_types.items():
            schema_description += f"- {col} ({col_type})\n"
        
        # Agregar ejemplos de filas
        if len(df) > 0:
            schema_description += "\nEjemplos de datos:\n"
            sample_df = df.head(max_rows)
            for idx, row in sample_df.iterrows():
                row_str = ", ".join([f"{col}: {val}" for col, val in row.items()])
                schema_description += f"Fila {idx + 1}: {row_str}\n"
        
        return schema_description
    
    def _generate_tabert_embeddings(self, table_context: str) -> torch.Tensor:
        """
        Genera embeddings tabulares usando TaBERT.
        """
        try:
            # Tokenizar el contexto tabular
            inputs = self.tabert_tokenizer(
                table_context,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512
            ).to(self.device)
            
            # Generar embeddings
            with torch.no_grad():
                outputs = self.tabert_model(**inputs)
                # Usar el embedding del [CLS] token o el promedio
                embeddings = outputs.last_hidden_state.mean(dim=1)
            
            return embeddings
        except Exception as e:
            logger.warning(f"Error al generar embeddings con TaBERT: {e}")
            # Retornar un tensor dummy si hay error
            return torch.zeros(1, 768).to(self.device)
    
    async def generate_sql(self, nl_query: str, df: pd.DataFrame) -> str:
        """
        Genera una consulta SQL a partir de una consulta en lenguaje natural y un DataFrame.
        
        Args:
            nl_query: Consulta en lenguaje natural
            df: DataFrame de pandas con los datos
        
        Returns:
            Consulta SQL generada
        """
        try:
            # Paso 1: Extraer contexto tabular
            table_context = self._extract_table_context(df)
            logger.info("Contexto tabular extraído")
            
            # Paso 2: Generar embeddings tabulares con TaBERT
            table_embeddings = self._generate_tabert_embeddings(table_context)
            logger.info("Embeddings tabulares generados")
            
            # Paso 3: Construir prompt para BART
            # Combinar el contexto tabular con la consulta en lenguaje natural
            prompt = f"Genera una consulta SQL basada en el siguiente contexto:\n\n{table_context}\n\nConsulta del usuario: {nl_query}\n\nSQL:"
            
            # Paso 4: Generar SQL con BART
            inputs = self.bart_tokenizer(
                prompt,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=1024
            ).to(self.device)
            
            with torch.no_grad():
                # Generar SQL
                outputs = self.bart_model.generate(
                    inputs.input_ids,
                    max_length=256,
                    num_beams=4,
                    early_stopping=True,
                    no_repeat_ngram_size=2
                )
            
            # Decodificar el SQL generado
            generated_sql = self.bart_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Limpiar y formatear el SQL
            generated_sql = self._post_process_sql(generated_sql, df)
            
            logger.info(f"SQL generado: {generated_sql}")
            return generated_sql
            
        except Exception as e:
            logger.error(f"Error en generación de SQL: {e}", exc_info=True)
            # Fallback: generar SQL básico basado en reglas simples
            return self._fallback_sql_generation(nl_query, df)
    
    def _post_process_sql(self, sql: str, df: pd.DataFrame) -> str:
        """
        Post-procesa el SQL generado para asegurar que sea válido.
        """
        # Limpiar el SQL
        sql = sql.strip()
        
        # Si el SQL generado no parece válido, usar el fallback
        if not sql.upper().startswith('SELECT'):
            return self._fallback_sql_generation("", df)
        
        # Asegurar que use el nombre correcto de la tabla
        if 'FROM' in sql.upper():
            sql = sql.replace('FROM data', 'FROM csv_data')
            sql = sql.replace('FROM table', 'FROM csv_data')
            # Si no hay nombre de tabla, agregarlo
            if 'FROM' in sql.upper() and 'csv_data' not in sql:
                parts = sql.split('FROM')
                if len(parts) > 1:
                    sql = f"{parts[0]}FROM csv_data"
        
        return sql
    
    def _fallback_sql_generation(self, nl_query: str, df: pd.DataFrame) -> str:
        """
        Genera SQL básico usando reglas simples como fallback.
        """
        columns = ", ".join(df.columns)
        
        # Análisis básico de la consulta
        query_lower = nl_query.lower()
        
        conditions = []
        
        # Detectar condiciones de edad
        if "edad" in query_lower or "años" in query_lower or "mayor" in query_lower:
            if "mayor" in query_lower or ">" in query_lower:
                # Intentar extraer número
                import re
                numbers = re.findall(r'\d+', nl_query)
                if numbers:
                    age_col = None
                    for col in df.columns:
                        if "edad" in col.lower() or "age" in col.lower():
                            age_col = col
                            break
                    if age_col:
                        conditions.append(f"{age_col} > {numbers[0]}")
        
        # Detectar condiciones de temperatura
        if "temperatura" in query_lower or "fiebre" in query_lower:
            temp_col = None
            for col in df.columns:
                if "temperatura" in col.lower() or "temp" in col.lower():
                    temp_col = col
                    break
            if temp_col:
                conditions.append(f"{temp_col} > 38")
        
        # Detectar condiciones de fecha
        if "mes" in query_lower or "fecha" in query_lower or "alta" in query_lower:
            date_col = None
            for col in df.columns:
                if "fecha" in col.lower() or "date" in col.lower() or "alta" in col.lower():
                    date_col = col
                    break
            if date_col:
                if "este mes" in query_lower:
                    conditions.append(f"MONTH({date_col}) = MONTH(CURRENT_DATE)")
                elif "2023" in nl_query:
                    conditions.append(f"YEAR({date_col}) = 2023")
        
        # Construir la consulta SQL
        where_clause = ""
        if conditions:
            where_clause = f" WHERE {' AND '.join(conditions)}"
        
        sql = f"SELECT {columns}\nFROM csv_data{where_clause};"
        return sql

