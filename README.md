# Gestor de Tareas y Hábitos — Proyecto Final Python Ucademy

## ¿Cómo ejecutar?

Requiere **Python 3.8+**. No necesita librerías externas.

```bash
python main.py
```

En PyCharm: abre la carpeta como proyecto y ejecuta `main.py` con el botón ▶ o con `Shift+F10`.

---

## Menús disponibles

```
Menú principal
├── 1. Gestión de tareas
│   ├── Crear tarea
│   ├── Listar tareas (con orden y paginación)
│   ├── Ver detalle
│   ├── Cambiar estado (con reglas de transición)
│   ├── Editar tarea (ENTER mantiene valor actual)
│   ├── Eliminar tarea (confirmación con "ELIMINAR")
│   └── Plan del día (vista priorizada)
├── 2. Gestión de hábitos
│   ├── Crear hábito
│   ├── Listar hábitos
│   ├── Marcar hábito como realizado
│   ├── Ver detalle (últimos 7 días o semana actual)
│   ├── Editar hábito
│   └── Eliminar hábito
├── 3. Búsqueda y filtros
│   ├── Por estado
│   ├── Por prioridad mínima
│   ├── Por etiqueta
│   ├── Por palabra en título
│   ├── Solo vencidas
│   ├── Vencen hoy
│   └── Sin fecha de vencimiento
├── 4. Estadísticas
│   ├── Conteo por estado
│   ├── Conteo por prioridad
│   ├── Tareas vencidas
│   ├── Tiempo estimado vs real
│   ├── Top 5 etiquetas
│   └── Progreso de hábitos
└── 5. Registro de sesión (log con paginación y limpieza)
```

---

## Datos que maneja

### Tareas
| Campo | Descripción |
|---|---|
| `id` | Entero autoincremental |
| `titulo` | Obligatorio, máx 60 caracteres |
| `descripcion` | Opcional |
| `prioridad` | 1=Baja, 2=Media, 3=Alta |
| `estado` | pendiente / en_progreso / hecha / cancelada |
| `fecha_creacion` | YYYY-MM-DD (automática) |
| `fecha_vencimiento` | YYYY-MM-DD opcional |
| `etiquetas` | Lista de strings en minúsculas |
| `tiempo_estimado_min` | Entero >= 0, opcional |
| `tiempo_real_min` | Se registra al marcar como hecha |

**Reglas de estado:**
- `cancelada` → `en_progreso` no está permitido directamente (hay que pasar por `pendiente`)
- `hecha` → `en_progreso` requiere confirmación explícita (`SI`)

### Hábitos
| Campo | Descripción |
|---|---|
| `id` | Entero autoincremental |
| `nombre` | Obligatorio |
| `frecuencia` | `diaria` o `semanal` |
| `objetivo` | Entero >= 1 (veces por periodo) |
| `registros` | Lista de fechas YYYY-MM-DD |

**Regla:** Para hábitos diarios, no se permiten dos registros el mismo día.

### Log de sesión
Cada acción (crear, editar, cambiar estado, eliminar...) queda registrada con `timestamp`, `acción` y `detalle`.

---

## 📁 Documentación adicional

En la carpeta [`Doc_Test_Solicitados/`](./Doc_Test_Solicitados/) se incluye la documentación requerida para el proyecto:

- [`Casos de prueba mínimos.pdf`](./Doc_Test_Solicitados/Casos%20de%20prueba%20m%C3%ADnimos.pdf) — Casos de prueba solicitados con las situaciones a verificar y los resultados esperados.

---


## ⚠️ Sin persistencia

> **Al salir del programa se pierde todo.** Los datos se almacenan únicamente en memoria durante la ejecución. No se usan archivos ni bases de datos.

---

## Casos de prueba incluidos

El programa cumple todos los requisitos del enunciado:

1. Título vacío → se repite hasta que sea válido
2. Prioridad 9 → error y repetir
3. Sin vencimiento → permitido
4. Marcar como hecha → pide tiempo real
5. Filtro con etiqueta inexistente → muestra 0 resultados sin error
6. Hábito diario dos veces el mismo día → no duplica
7. Paginación → navegar con `n`/`p` sin errores
8. Editar pulsando ENTER en todo → no modifica nada
9. Eliminar sin escribir `ELIMINAR` → no elimina
