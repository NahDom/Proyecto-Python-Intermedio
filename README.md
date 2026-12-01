# Mayorista Sin TACC — TPI Tecno3F

Sistema de gestión de pedidos de un mayorista de productos libres de gluten (Sin TACC). Trabajo Práctico Integrador de Tecno3F.

**Autores:** Victoria [Apellido] y Nahuel [Apellido].

La consigna del trabajo está en [`trabajo final v2.pdf`](trabajo%20final%20v2.pdf).

- **Backend:** API REST con **FastAPI**, arquitectura **MVC** (routes / controllers / models / views) y **SQLite nativo** (`sqlite3`, sin ORM).
- **Frontend:** aplicación de escritorio en **Tkinter** con diseño modular (components / services / views). Consume la API con `requests`.

La operación transaccional es el **pedido mayorista**. Tiene una cabecera (cliente, fecha y total) y un detalle (productos, cantidad de bultos y precio unitario). El **stock** son los bultos/cajas disponibles en depósito y se descuenta en la misma transacción.

---

## Requisitos

- **Python 3.10 o superior.** Tkinter viene incluido con el instalador oficial de Python para Windows.
- Git (para clonar el repositorio).

## Instalación y configuración del entorno

Los comandos son para **Windows / PowerShell** y se ejecutan desde la carpeta del proyecto.

```powershell
# 1. Clonar el repositorio y entrar a la carpeta
git clone <URL-del-repositorio>
cd <carpeta-del-repositorio>

# 2. Crear el entorno virtual
python -m venv .venv

# 3. Activarlo
.venv\Scripts\Activate.ps1
```

> Si PowerShell bloquea la ejecución de scripts, ejecutá una sola vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y volvé a activar.

```powershell
# 4. Instalar las dependencias (versiones fijas)
pip install -r requirements.txt
```

No hace falta configurar la base de datos. El archivo `mayorista_sin_tacc.db` **se crea solo** la primera vez que se levanta el servidor y ya trae datos de prueba.

## Cómo ejecutar

Se necesitan **dos terminales**, las dos con el entorno virtual activado.

**Terminal 1 — Servidor (backend):**

```powershell
python main.py
```

La API queda disponible en `http://127.0.0.1:8000`. La documentación interactiva (Swagger) está en **http://127.0.0.1:8000/docs**.

**Terminal 2 — Aplicación de escritorio (frontend):**

```powershell
python run_gui.py
```

Si el servidor no está levantado, la aplicación no se cierra: cada pantalla muestra en rojo *"No se pudo conectar con el servidor"*. Para reintentar, levantá `python main.py` y volvé a entrar a la solapa.

> **Reiniciar los datos:** cerrá el servidor (Ctrl + C), borrá `mayorista_sin_tacc.db` y volvé a ejecutar `python main.py`.

---

## Estructura del proyecto

```
TPI/
├── app/                        # Backend (MVC)
│   ├── controllers/            # Reglas de negocio y transacción (commit / rollback)
│   ├── models/                 # Acceso a datos: SQL con parámetros "?"
│   ├── routes/                 # Endpoints REST (APIRouter)
│   ├── views/                  # Schemas Pydantic (validación de entrada y salida)
│   └── database.py             # Conexión, creación de tablas y datos de prueba
├── frontend/                   # Frontend de escritorio (Tkinter)
│   ├── components/             # cards.py, forms.py, sidebar.py (componentes reutilizables)
│   ├── services/               # Consumo de la API con requests
│   ├── views/                  # Pantallas (incluida la Pauta Desafío)
│   ├── config.py               # URL de la API, colores, fuentes
│   └── app.py                  # MainWindow: orquestador y navegación
├── main.py                     # Levanta el servidor Uvicorn
├── run_gui.py                  # Lanza la aplicación de escritorio
└── requirements.txt            # Dependencias con versión fija
```

**Flujo de una petición:** vista Tkinter → service (`requests`) → route → controller → model → SQLite.

---

## Modelo de datos

| Tabla | Rol | Campos principales |
|---|---|---|
| `clientes` | Entidad A | `id`, `cuit` (UNIQUE, 11 dígitos), `razon_social`, `email`, `estado` (`activo`/`inactivo`) |
| `productos` | Entidad B | `id`, `nombre`, `marca`, `precio` (≥ 0), `stock` (≥ 0) |
| `pedidos` | Cabecera | `id`, `cliente_id` (FK), `fecha`, `total` |
| `detalle_pedido` | Detalle | `id`, `pedido_id` (FK, ON DELETE CASCADE), `producto_id` (FK), `cantidad` (> 0), `precio_unitario`; UNIQUE(`pedido_id`, `producto_id`) |

Integridad: `PRAGMA foreign_keys = ON` en cada conexión, restricciones `CHECK` y `UNIQUE` en la base y validación previa con Pydantic. Por ejemplo, no se puede borrar un cliente que tiene pedidos ni un producto que figura en un pedido.

## Reglas de negocio

1. Un cliente **inactivo** (cuenta suspendida o dada de baja) no puede hacer pedidos → `400`.
2. No se pueden pedir más bultos que el **stock disponible**. El stock se valida y se descuenta **dentro de la misma transacción** que crea la cabecera y el detalle → `400` y **rollback**.
3. **Mínimo mayorista:** cada producto se pide de a **3 bultos como mínimo** → `400`.
4. El mismo producto **no puede repetirse** en un pedido → `400`.

**Atomicidad:** el pedido se procesa con una sola conexión, dentro de un `try...except` y con `BEGIN IMMEDIATE`. Si cualquier paso falla, `conn.rollback()` deshace todo: no queda una cabecera sin detalle ni stock descontado a medias. Si todo sale bien, un único `commit` confirma todo junto.

## Endpoints

| Método | Ruta | Descripción | Códigos |
|---|---|---|---|
| GET | `/clientes` | Listar clientes | 200 |
| GET | `/clientes/search?cuit=` | **Búsqueda unívoca por CUIT** (Pauta A) | 200 / 400 / 404 |
| GET | `/clientes/{id}` | Obtener cliente | 200 / 404 |
| POST | `/clientes` | Crear cliente | 201 / 400 |
| PUT | `/clientes/{id}` | Modificar cliente | 200 / 400 / 404 |
| DELETE | `/clientes/{id}` | Eliminar cliente (si no tiene pedidos) | 200 / 400 / 404 |
| GET | `/productos` | Listar productos | 200 |
| GET | `/productos/search?nombre=` | **Búsqueda parcial** con `LIKE %texto%` (Pauta B) | 200 / 400 |
| GET | `/productos/{id}` | Obtener producto (stock actualizado) | 200 / 404 |
| POST | `/productos` | Crear producto | 201 / 400 |
| PUT | `/productos/{id}` | Modificar producto | 200 / 400 / 404 |
| DELETE | `/productos/{id}` | Eliminar producto (si no figura en pedidos) | 200 / 400 / 404 |
| GET | `/pedidos` | Historial (cabeceras) | 200 |
| GET | `/pedidos/{id}` | Pedido con su detalle | 200 / 404 |
| POST | `/pedidos` | **Crear pedido** (transacción) | 201 / 400 / 404 |

Los errores de validación de datos se devuelven como `400` (no `422`), con el formato `{"detail": "mensaje"}`.

Ejemplo de cuerpo para `POST /pedidos` (el precio y el total los calcula el servidor):

```json
{ "cliente_id": 1, "items": [ { "producto_id": 1, "cantidad": 5 }, { "producto_id": 3, "cantidad": 3 } ] }
```

## Pauta Desafío (pantalla "Nuevo pedido")

No se usan desplegables con listas completas de clientes o productos.

- **Requerimiento A — búsqueda unívoca:** campo de **CUIT** (11 dígitos, sin guiones) + botón **Buscar** (o tecla **Enter**) → `GET /clientes/search`. Si el cliente existe, queda **fijado** y se muestran su razón social, ID y estado con confirmación visual (**✓ en verde**). Si no existe, se muestra un aviso en pantalla y la aplicación sigue funcionando.
- **Requerimiento B — búsqueda parcial:** campo de texto en lugar de un selector de productos → `GET /productos/search`. Con **un resultado**, el producto se selecciona directamente. Con **varios**, se muestra un listado con las coincidencias para elegir. Antes de habilitar la cantidad y el botón **Agregar al pedido** se muestran el **ID**, la **marca**, el **precio mayorista unitario** y el **stock en tiempo real** (se vuelve a consultar el producto a la API).

## Datos de prueba

Se cargan automáticamente si las tablas están vacías.

| Cliente | CUIT | Estado |
|---|---|---|
| Dietética Raíces Naturales | 30712345678 | activo |
| Almacén Celíaco del Norte | 27345678901 | activo |
| Mercado Saludable Sur | 30799888776 | **inactivo** (prueba la regla 1) |

| Producto | Marca | Precio | Stock |
|---|---|---|---|
| Premezcla Universal Sin TACC x 5kg | Santa María | $ 18.500 | 25 |
| Premezcla para Pizza Sin TACC x 5kg | Kapac | $ 16.200 | 4 (prueba la regla 2) |
| Fideos de Arroz Tirabuzón (Caja x 12) | Gallo | $ 22.000 | 15 |
| Galletitas de Vainilla Sin TACC (Caja x 24) | Smams | $ 28.400 | 10 |
| Alfajores de Maicena Sin TACC (Caja x 12) | Celienergy | $ 19.800 | **0** (prueba la regla 2) |

**Recorrido sugerido:**

1. Buscar el CUIT `20111111111`: aviso de cliente inexistente.
2. Buscar el CUIT `30712345678`: Dietética Raíces Naturales queda fijada (✓ verde).
3. Buscar el producto `fideos`: un resultado, se selecciona directamente.
4. Buscar el producto `premezcla`: dos resultados, se elige uno del listado.
5. Buscar el producto `alfajores`: aviso de producto sin stock.
6. Agregar *Premezcla Universal* x 5 y *Premezcla para Pizza* x 5 y confirmar: el servidor lo rechaza por stock insuficiente (regla 2). En **Productos** se ve que el stock de la Universal **sigue en 25**, porque se hizo rollback.
7. Quitar la Pizza, agregar *Fideos* x 2 y confirmar: el servidor lo rechaza por el mínimo mayorista (regla 3).
8. Quitar los Fideos, volver a agregarlos x 3 y confirmar (*Premezcla Universal* x 5 + *Fideos* x 3 = $ 158.500). Revisar el pedido en **Historial**: el stock baja a 20 y 12.
9. Fijar a Mercado Saludable Sur (`30799888776`) e intentar hacer un pedido: el servidor lo rechaza (regla 1).
