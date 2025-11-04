# 🔍 Guía de Verificación del Sistema NL2SQL

Esta guía te ayuda a verificar que el sistema está funcionando correctamente.

## 📋 Verificación Rápida

### Paso 1: Verificar que los servicios están corriendo

```bash
# Verificar estado de contenedores
docker compose ps

# Deberías ver algo como:
# nl2sql_backend   Up   0.0.0.0:8000->8000/tcp
# nl2sql_frontend  Up   0.0.0.0:3000->80/tcp
```

### Paso 2: Verificar salud del backend

```bash
curl http://localhost:8000/api/health

# Respuesta esperada:
# {"status":"healthy"}
```

### Paso 3: Verificar frontend

Abre en tu navegador: **http://localhost:3000**

Deberías ver la interfaz del sistema NL2SQL.

### Paso 4: Verificar datos de entrenamiento

```bash
# Verificar que existen los archivos necesarios
ls -la backend/training/training_data/
ls -la backend/training/vocab/

# Deberías ver:
# train_pairs.csv, validation_pairs.csv
# sql_tokens.txt, question_keywords.txt, etc.
```

---

## 🚀 Scripts Automáticos de Verificación

### Verificación Completa

```bash
./verify_setup.sh
```

Este script verifica:
- ✅ Contenedores corriendo
- ✅ Salud del backend
- ✅ Frontend accesible
- ✅ Datos de entrenamiento presentes
- ✅ Vocabularios disponibles
- ✅ Modelos existentes

### Prueba de Entrenamiento

```bash
./test_training.sh
```

Este script:
1. Verifica que el backend está corriendo
2. Entrena el modelo con 10 épocas (prueba rápida)
3. Verifica que se guardaron los archivos
4. Prueba la generación de SQL

---

## 🎓 Entrenar el Modelo

### Opción 1: Entrenamiento Rápido (10 épocas - ~5 minutos)

```bash
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 10,
    "batch_size": 4,
    "learning_rate": 0.0001
  }'
```

### Opción 2: Entrenamiento Completo (300 épocas - varias horas)

```bash
curl -X POST "http://localhost:8000/api/train" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 300,
    "batch_size": 16,
    "learning_rate": 0.0001
  }'
```

### Opción 3: Usando Make

```bash
make train
```

### Ver Progreso del Entrenamiento

```bash
# Ver logs en tiempo real
docker compose logs -f backend

# Solo ver logs del entrenamiento
docker compose logs backend | grep -i "epoch\|loss"
```

---

## ✅ Verificar que el Entrenamiento Funcionó

### 1. Verificar archivos generados

```bash
ls -lh backend/checkpoints/

# Deberías ver:
# - vocab_map.pth (vocabulario)
# - model_epochXXX.pth (modelo entrenado)
```

### 2. Verificar tamaño del modelo

```bash
# El modelo debería tener varios MB
ls -lh backend/checkpoints/*.pth
```

### 3. Probar generación de SQL

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "input_text": "show patients with high lactate values",
    "csv_files": []
  }'
```

**Respuesta esperada:**
```json
{
  "generated_sql": "SELECT ...",
  "tokens": [...],
  "input_text": "show patients with high lactate values",
  "tables_used": []
}
```

---

## 🧪 Probar desde el Frontend

1. **Abrir navegador**: http://localhost:3000

2. **Escribir consulta** en el textarea:
   ```
   show female patients with high lactate and troponin values
   ```

3. **Clic en "Generate SQL"**

4. **Ver SQL generado** en la sección de salida

---

## 🔍 Verificar Modelo Completo

### Endpoint de Verificación

```bash
curl "http://localhost:8000/api/verify"
```

Este endpoint:
- Carga el modelo entrenado
- Prueba con datos de `backend/verify/test_pairs.csv`
- Calcula métricas (exact match, partial match)
- Guarda resultados en `backend/verify/results.txt`

**Ver resultados:**
```bash
cat backend/verify/results.txt
```

---

## 🐛 Solución de Problemas

### El backend no responde

```bash
# Ver logs
docker compose logs backend

# Reiniciar
docker compose restart backend

# Reconstruir si es necesario
docker compose build backend
docker compose up -d backend
```

### El modelo no genera SQL válido

1. **Verificar que el modelo está entrenado:**
   ```bash
   ls -lh backend/checkpoints/
   ```

2. **Entrenar con más épocas:**
   - El modelo necesita al menos 50-100 épocas para funcionar bien
   - 300 épocas es el recomendado para mejor rendimiento

3. **Verificar datos de entrenamiento:**
   ```bash
   head backend/training/training_data/train_pairs.csv
   ```

### Error en el entrenamiento

```bash
# Ver logs detallados
docker compose logs backend | tail -50

# Verificar espacio en disco
df -h

# Verificar memoria disponible
docker stats
```

### El frontend no se conecta al backend

1. **Verificar que ambos servicios están corriendo:**
   ```bash
   docker compose ps
   ```

2. **Verificar que el proxy de nginx funciona:**
   ```bash
   docker compose exec frontend cat /etc/nginx/conf.d/default.conf
   ```

3. **Probar directamente el backend:**
   ```bash
   curl http://localhost:8000/api/health
   ```

---

## 📊 Monitoreo en Tiempo Real

### Ver logs de todos los servicios

```bash
docker compose logs -f
```

### Ver solo logs del backend

```bash
docker compose logs -f backend
```

### Ver uso de recursos

```bash
docker stats
```

### Ver procesos dentro del contenedor

```bash
docker compose exec backend ps aux
```

---

## ✅ Checklist de Verificación

- [ ] Contenedores corriendo (`docker compose ps`)
- [ ] Backend saludable (`curl http://localhost:8000/api/health`)
- [ ] Frontend accesible (http://localhost:3000)
- [ ] Datos de entrenamiento presentes
- [ ] Vocabularios disponibles
- [ ] Modelo entrenado (archivos .pth en checkpoints/)
- [ ] Generación de SQL funciona
- [ ] Frontend puede comunicarse con backend

---

## 🎯 Próximos Pasos

Una vez verificado que todo funciona:

1. **Entrenar modelo completo** (300 épocas)
2. **Probar con consultas más complejas**
3. **Subir archivos CSV** desde el frontend
4. **Verificar métricas** con `/api/verify`
5. **Ajustar parámetros** si es necesario

---

## 📝 Notas

- **Primera vez**: El entrenamiento puede tardar varias horas
- **GPU**: Si tienes GPU disponible, el entrenamiento será más rápido
- **Memoria**: El modelo requiere al menos 2GB de RAM disponible
- **Espacio**: Cada checkpoint ocupa ~50-100MB

---

## 💡 Tips

- Usa `docker compose logs -f backend` para ver el progreso en tiempo real
- El entrenamiento guarda checkpoints, puedes detenerlo y continuar después
- Para pruebas rápidas, usa 10-20 épocas
- Para producción, usa 300 épocas como mínimo

