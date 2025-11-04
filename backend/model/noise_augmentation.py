"""
Sistema de aumentación de datos con errores ortográficos controlados.
Simula errores comunes de tipeo para hacer el modelo más robusto.
"""

import random
import string
from typing import List


def add_noise(text: str, noise_prob: float = 0.1) -> str:
    """
    Agrega errores ortográficos controlados a un texto.
    
    Tipos de errores simulados:
    1. Sustitución de caracteres (typos)
    2. Eliminación de caracteres
    3. Inserción de caracteres
    4. Intercambio de caracteres adyacentes
    
    Args:
        text: Texto original
        noise_prob: Probabilidad de aplicar ruido a cada carácter
        
    Returns:
        Texto con errores ortográficos simulados
    """
    if not text or len(text) < 2:
        return text
    
    chars = list(text)
    result = []
    
    i = 0
    while i < len(chars):
        # Decidir si aplicar ruido a este carácter
        if random.random() < noise_prob:
            noise_type = random.choice(['substitute', 'delete', 'insert', 'swap'])
            
            if noise_type == 'substitute' and chars[i].isalnum():
                # Sustituir por un carácter similar o aleatorio
                if chars[i].isalpha():
                    # Sustituir por letra similar (ej: 'e' -> 'a', 'i' -> 'l')
                    similar_chars = get_similar_chars(chars[i])
                    result.append(random.choice(similar_chars) if similar_chars else chars[i])
                else:
                    result.append(random.choice(string.digits))
                i += 1
            
            elif noise_type == 'delete' and i < len(chars) - 1:
                # Eliminar carácter (saltarlo)
                i += 1
                continue
            
            elif noise_type == 'insert' and chars[i].isalnum():
                # Insertar carácter extra
                if chars[i].isalpha():
                    result.append(chars[i])
                    result.append(random.choice(string.ascii_lowercase))
                else:
                    result.append(chars[i])
                    result.append(random.choice(string.digits))
                i += 1
            
            elif noise_type == 'swap' and i < len(chars) - 1:
                # Intercambiar con siguiente carácter
                if i + 1 < len(chars):
                    result.append(chars[i + 1])
                    result.append(chars[i])
                    i += 2
                    continue
                else:
                    result.append(chars[i])
                    i += 1
            else:
                result.append(chars[i])
                i += 1
        else:
            result.append(chars[i])
            i += 1
    
    return ''.join(result)


def get_similar_chars(char: str) -> List[str]:
    """
    Retorna lista de caracteres similares a uno dado.
    Útil para simular errores de tipeo comunes.
    
    Args:
        char: Carácter a buscar similares
        
    Returns:
        Lista de caracteres similares
    """
    char = char.lower()
    
    # Mapeo de caracteres similares (basado en teclado QWERTY y similitud visual)
    similar_map = {
        'e': ['a', 'r', 'w', 's', 'd'],
        'a': ['s', 'e', 'q', 'w'],
        'i': ['o', 'l', 'k', 'j', 'u'],
        'o': ['p', 'i', 'l', 'k'],
        'u': ['y', 'i', 'j', 'h'],
        't': ['y', 'r', 'f', 'g'],
        'n': ['m', 'b', 'h', 'j'],
        's': ['a', 'w', 'e', 'd', 'x'],
        'r': ['e', 't', 'f', 'd'],
        'd': ['s', 'e', 'r', 'f', 'c'],
        'l': ['k', 'o', 'i', 'p'],
        'c': ['x', 'd', 'f', 'v'],
        'h': ['j', 'n', 'b', 'g', 'y'],
        'p': ['o', 'l', 'i'],
        'm': ['n', 'b', 'j', 'k'],
    }
    
    return similar_map.get(char, [])


def augment_training_data(queries: List[str], augment_factor: int = 2) -> List[str]:
    """
    Aumenta datos de entrenamiento agregando variantes con errores ortográficos.
    
    Args:
        queries: Lista de consultas originales
        augment_factor: Número de variantes a generar por consulta
        
    Returns:
        Lista extendida con consultas originales y variantes con ruido
    """
    augmented = list(queries)  # Mantener originales
    
    for query in queries:
        for _ in range(augment_factor):
            # Aplicar diferentes niveles de ruido
            noise_level = random.uniform(0.05, 0.15)
            noisy_query = add_noise(query, noise_prob=noise_level)
            augmented.append(noisy_query)
    
    return augmented

