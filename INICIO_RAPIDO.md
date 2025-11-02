# 🚀 Inicio Rápido

## 🐳 Opción Recomendada: Docker Compose

La forma más sencilla de ejecutar la aplicación:

### Producción:
```bash
docker-compose up --build
```

### Desarrollo (con hot-reload):
```bash
docker-compose -f docker-compose.dev.yml up --build
```

**Nota**: La primera vez descargará las imágenes Docker y los modelos (puede tardar varios minutos).

La aplicación estará disponible en:
- **Frontend**: `http://localhost:3000`
- **Backend**: `http://localhost:8000`

Para detener:
```bash
docker-compose down
```

Para ver logs:
```bash
docker-compose logs -f
```

---

## 💻 Opción Alternativa: Instalación Local

### 1. Backend (Terminal 1)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

O usa el script:
```bash
./start_backend.sh
```

**Nota**: La primera vez descargará los modelos TaBERT y BART (puede tardar varios minutos).

### 2. Frontend (Terminal 2)

```bash
cd frontend
npm install
npm run dev
```

O usa el script:
```bash
./start_frontend.sh
```

### 3. Usar la aplicación

1. Abre tu navegador en `http://localhost:3000`
2. Ingresa una consulta en lenguaje natural
3. Sube el archivo `ejemplo_pacientes.csv` (o tu propio CSV)
4. Haz clic en "Generar SQL"
5. ¡Listo! Verás el SQL generado

## Ejemplo de consulta

**Consulta en lenguaje natural:**
```
Muéstrame los pacientes mayores de 60 años que tuvieron fiebre alta y fueron dados de alta este mes
```

**Archivo CSV:** Usa `ejemplo_pacientes.csv` incluido en el proyecto

**SQL generado (ejemplo):**
```sql
SELECT nombre, edad, temperatura, fecha_alta
FROM csv_data
WHERE edad > 60 AND temperatura > 38 AND MONTH(fecha_alta) = MONTH(CURRENT_DATE);
```

## Solución de problemas

- **Backend no inicia**: Verifica que el puerto 8000 esté libre
- **Frontend no inicia**: Verifica que el puerto 3000 esté libre
- **Error de modelos**: Asegúrate de tener conexión a internet la primera vez
- **Memoria insuficiente**: Los modelos requieren al menos 8GB de RAM

