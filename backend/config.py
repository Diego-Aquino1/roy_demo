"""
Configuración global del sistema NL2SQL.
Define parámetros por defecto y constantes del sistema.
"""

# Parámetros del modelo
D_MODEL = 512
NUM_ENCODER_LAYERS = 6
NUM_DECODER_LAYERS = 6
NUM_HEADS = 8
D_FF = 2048
MAX_SEQ_LEN = 512
DROPOUT = 0.1

# Parámetros de entrenamiento
DEFAULT_EPOCHS = 300
DEFAULT_BATCH_SIZE = 16
DEFAULT_LEARNING_RATE = 0.0001
DEFAULT_WEIGHT_DECAY = 0.01

# Rutas por defecto
DEFAULT_TRAIN_DATA_PATH = "backend/training/training_data/train_pairs.csv"
DEFAULT_VALIDATION_DATA_PATH = "backend/training/training_data/validation_pairs.csv"
DEFAULT_TEST_DATA_PATH = "backend/verify/test_pairs.csv"
DEFAULT_VOCAB_DIR = "backend/training/vocab"
DEFAULT_CHECKPOINT_DIR = "backend/checkpoints"

# Límites del sistema
MAX_TABLES = 8
MAX_CSV_SIZE_MB = 50
MAX_COLUMNS_PER_TABLE = 200

# Tokens especiales
PAD_TOKEN = "<PAD>"
UNK_TOKEN = "<UNK>"
BOS_TOKEN = "<BOS>"
EOS_TOKEN = "<EOS>"

