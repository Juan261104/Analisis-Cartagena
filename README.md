# 🏘️ Scraping Inmobiliario + API REST — Cartagena de Indias

Proyecto que recopila datos del mercado de arriendo en Cartagena de Indias mediante web scraping a Fincaraiz, los transforma con un proceso ETL y los almacena en una base de datos SQLite relacional. Los datos se exponen a través de una API REST para su consulta y posterior análisis.

## 🎯 ¿Qué hace este proyecto?

1. **Sincroniza** 200 barrios de Cartagena (infraestructura, estrato, coordenadas) desde un JSON a SQLite.
2. **Scrapea** listados de arriendo de [Fincaraiz](https://www.fincaraiz.com.co) para cada barrio registrado en la BD.
3. **Transforma** (ETL) los datos crudos: limpia precios, extrae área, habitaciones, baños, tipo de inmueble, etc.
4. **Almacena** las propiedades en la tabla `propiedades`, relacionadas por `barrio_id` con la tabla `barrios`.
5. **Expone** toda la información mediante una API REST con endpoints de consulta.

## 📂 Estructura del Proyecto

```
actividad_3/
├── src/
│   ├── config/
│   │   ├── database.js            # Conexión SQLite, tablas barrios y propiedades
│   │   └── logger.js              # Logger con Winston
│   ├── middleware/
│   │   └── errorHandler.js        # Manejo centralizado de errores
│   ├── routes/
│   │   ├── barrios.routes.js      # POST y GET de barrios
│   │   └── propiedades.routes.js  # GET de propiedades (scraping)
│   └── server.js                  # Entry point del servidor
├── scripts/
│   ├── sincronizar.js             # Carga barrios.json → BD vía API
│   ├── scraper.js                 # Módulo de scraping (Fincaraiz)
│   ├── etl.js                     # Módulo ETL (limpieza y transformación)
│   └── pipeline.js                # Orquestador: BD → Scraping → ETL → BD
├── data/
│   ├── barrios.json               # JSON fuente con 200 barrios
│   └── barrios.db                 # Base de datos SQLite (generada)
├── logs/                          # Logs de la API (generados)
├── package.json
└── README.md
```

## 🛠️ Instalación

```bash
npm install
```

## 🚀 Uso

### 1. Levantar el servidor API

```bash
npm start
```

El servidor se inicia en `http://localhost:5000` y crea automáticamente la base de datos con las tablas `barrios` y `propiedades`.

### 2. Sincronizar barrios a la BD

En otra terminal:

```bash
npm run sync
```

Lee `barrios.json`, extrae los campos de infraestructura y los envía por POST al servidor, que los guarda en SQLite.

### 3. Ejecutar el pipeline de scraping

```bash
npm run scraping
```

Este comando:
- Consulta todos los barrios almacenados en la BD (con su `id` y `slug`)
- Scrapea listados de arriendo de Fincaraiz para cada barrio
- Limpia y transforma los datos (ETL)
- Inserta las propiedades en la tabla `propiedades` con la FK `barrio_id`

## 📌 Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| `POST` | `/api/sincronizar-barrios` | Recibe un array de barrios y los guarda en la BD |
| `GET`  | `/api/barrios` | Devuelve todos los barrios almacenados |
| `GET`  | `/api/propiedades` | Todas las propiedades con info del barrio (`?limite=50&offset=0`) |
| `GET`  | `/api/propiedades/:barrioId` | Propiedades filtradas por barrio |
| `GET`  | `/api/propiedades/stats` | Total de propiedades y barrios en BD |

## 📊 Modelo de datos

### Tabla `barrios`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER PK | Identificador único |
| `nombre` | TEXT | Nombre del barrio |
| `slug` | TEXT | Slug para URLs (ej: `el-laguito`) |
| `estrato` | INTEGER | Estrato socioeconómico (1-6) |
| `latitud` / `longitud` | REAL | Coordenadas geográficas |
| `area_km2` | REAL | Área del barrio en km² |
| `estado_pavimento` | TEXT | BUENO / REGULAR / MALO |
| `iluminacion_led` | INTEGER | Si tiene iluminación LED |

### Tabla `propiedades`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER PK | Identificador único |
| `barrio_id` | INTEGER FK | Relación con `barrios.id` |
| `tipo_inmueble` | TEXT | apartamento, casa, local, etc. |
| `precio_arriendo_cop` | INTEGER | Precio mensual en COP |
| `admin_cop` | INTEGER | Costo de administración |
| `area_m2` | REAL | Área en metros cuadrados |
| `habitaciones` | INTEGER | Número de habitaciones |
| `banos` | INTEGER | Número de baños |
| `parqueaderos` | INTEGER | Número de parqueaderos |
| `titulo` | TEXT | Título del listado |
| `link` | TEXT | URL del listado en Fincaraiz |
| `fecha_scraping` | TEXT | Fecha de extracción |

## 💡 Posibles análisis de BI

Los datos recopilados abren la puerta a múltiples análisis de inteligencia de negocios. Algunas ideas:

- **Mapa de precios de arriendo por barrio** — Visualizar el precio promedio por zona y estrato, identificando barrios económicos vs. premium.
- **Relación estrato vs. precio real** — ¿Los estratos altos siempre implican arriendos más caros? ¿Hay oportunidades en estratos medios?
- **Densidad de oferta por barrio** — ¿Qué barrios tienen más propiedades disponibles? ¿Hay sobreoferta o escasez en ciertas zonas?
- **Precio por metro cuadrado** — Comparativa de valor por m² entre barrios para detectar zonas subvaloradas.
- **Tipología de inmuebles por zona** — ¿Qué tipo de propiedad predomina en cada barrio? (apartamentos, casas, locales, etc.)
- **Evolución temporal** — Con scraping periódico, analizar tendencias de precios y disponibilidad a lo largo del tiempo.
- **Correlación infraestructura ↔ precio** — ¿Los barrios con mejor pavimento e iluminación LED tienen arriendos más altos?
- **Oportunidad comercial** — Cruzar precio, tipo de inmueble y ubicación para identificar zonas ideales para abrir negocios.

## 🧰 Tecnologías

- **Node.js** + **Express** — API REST
- **better-sqlite3** — Base de datos SQLite
- **axios** — Cliente HTTP y scraping
- **cheerio** — Parsing de HTML (web scraping)
- **winston** — Logging profesional

## 👥 Autores

Proyecto académico — Electiva de Profundización C2
