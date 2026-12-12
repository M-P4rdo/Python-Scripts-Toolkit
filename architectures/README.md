# 🏗️ architectures

![tipo](https://img.shields.io/badge/tipo-architecture-6f42c1?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![sin dependencias](https://img.shields.io/badge/dependencias-ninguna-brightgreen?style=flat-square)

Generador de estructuras iniciales de proyecto para **12 arquitecturas de software**. Cada patrón está en su propio archivo (`patterns/`) con una descripción, cuándo usarlo y cuándo evitarlo.

[🇬🇧 English version](#-english-version)

## ▶️ Uso

```bash
python -m architectures list                                   # ver todas
python -m architectures show hexagonal                         # descripción + árbol
python -m architectures create clean my_api --output ./work    # generar
python -m architectures create microservices shop --units 3    # 3 servicios
python -m architectures create serverless jobs --dry-run       # solo previsualizar
```

Cada proyecto incluye `main.py`, `README.md`, `requirements.txt` y `.env.example`. Los archivos existentes **nunca se sobrescriben**.

## 🧭 ¿Cuál elegir?

| Patrón | Clave | Ideal para | Evitar si |
|---|---|---|---|
| Layered (N-Tier) | `layered` | CRUD empresariales, equipos que empiezan | Dominio muy complejo |
| Monolithic (MVC) | `monolithic` | MVPs y productos pequeños | Varios equipos despliegan por separado |
| Client-Server | `client-server` | SPA + API propia | Solo páginas renderizadas en servidor |
| RESTful API | `restful-api` | Backends que exponen recursos | Consultas muy flexibles o streaming |
| Clean Architecture | `clean` | Reglas de negocio complejas, larga vida | Prototipos simples |
| Hexagonal | `hexagonal` | Cambiar BD/proveedores/canales fácilmente | App pequeña sin integraciones |
| Microservices | `microservices` | Varios equipos, escalado independiente | Equipo pequeño, dominio difuso |
| Service-Oriented | `service-oriented` | Integrar ERP, CRM y otros sistemas | Una sola aplicación aislada |
| Event-Driven | `event-driven` | Procesos desacoplados y asíncronos | Flujos síncronos simples |
| Serverless | `serverless` | Tareas programadas, webhooks, cargas intermitentes | Procesos largos o con estado |
| Plugin-Based | `plugin-based` | Herramientas extensibles, RPAs con pasos intercambiables | Funcionalidad fija |
| Modular Frontend | `modular-frontend` | SPAs grandes por funcionalidades | Sitios estáticos |

## 🗺️ Diagramas

<details>
<summary><b>Layered</b></summary>

```mermaid
flowchart TB
    P[presentation] --> B[business] --> D[data] --> I[(infrastructure)]
    B --> DM[domain]
```
</details>

<details>
<summary><b>Monolithic (MVC)</b></summary>

```mermaid
flowchart LR
    U[Usuario] --> C[controllers] --> M[models] --> DB[(database)]
    C --> V[views / templates] --> U
```
</details>

<details>
<summary><b>Client-Server</b></summary>

```mermaid
flowchart LR
    subgraph client
      PG[pages] --> S[services/api.js]
    end
    subgraph server
      R[routes] --> CT[controllers] --> SV[services] --> M[models]
    end
    S -- HTTP/JSON --> R
```
</details>

<details>
<summary><b>RESTful API</b></summary>

```mermaid
flowchart LR
    Req[Request] --> MW[middlewares<br/>auth · logging · rate limit] --> R[routes] --> C[controllers] --> S[services] --> M[(models)]
```
</details>

<details>
<summary><b>Clean Architecture</b></summary>

```mermaid
flowchart LR
    I[infrastructure<br/>web · persistence] --> IF[interfaces<br/>controllers · presenters] --> UC[use_cases] --> D[domain]
```
Las dependencias apuntan siempre hacia el dominio.
</details>

<details>
<summary><b>Hexagonal</b></summary>

```mermaid
flowchart LR
    W[adapters/inbound<br/>web · cli] --> PI[ports/inbound] --> APP[application + domain] --> PO[ports/outbound] --> O[adapters/outbound<br/>persistence · external]
```
</details>

<details>
<summary><b>Microservices</b></summary>

```mermaid
flowchart LR
    C[Cliente] --> G[gateway]
    G --> S1[service_1] --> DB1[(db 1)]
    G --> S2[service_2] --> DB2[(db 2)]
```
</details>

<details>
<summary><b>Service-Oriented</b></summary>

```mermaid
flowchart LR
    G[gateway] --> M1[module_1] & M2[module_2]
    M1 & M2 --> CM[commons]
    M1 & M2 --> IN[integration] --> EXT[Sistemas externos]
```
</details>

<details>
<summary><b>Event-Driven</b></summary>

```mermaid
flowchart LR
    P[producers] -- evento --> B[(broker)] -- evento --> C[consumers] --> H[handlers]
```
</details>

<details>
<summary><b>Serverless</b></summary>

```mermaid
flowchart LR
    T[HTTP · timer · cola] --> F1[function_1] & F2[function_2]
    F1 & F2 --> SH[shared] --> DB[(storage / db)]
```
</details>

<details>
<summary><b>Plugin-Based</b></summary>

```mermaid
flowchart LR
    APP[core/app] --> L[plugin_loader] --> BP[[base_plugin]]
    BP --> P1[plugin_1] & P2[plugin_2]
```
</details>

<details>
<summary><b>Modular Frontend</b></summary>

```mermaid
flowchart LR
    CORE[core<br/>router · httpClient · store] --> F1[feature_1] & F2[feature_2]
    F1 & F2 --> SH[shared]
```
</details>

## ➕ Agregar un patrón

Crea `patterns/<nombre>.py` con `KEY`, `TITLE`, `SUMMARY`, `WHEN_TO_USE`, `AVOID_WHEN` y una función `structure(name, units)` que devuelva el árbol. El registro lo detecta automáticamente.

---

## 🇬🇧 English version

Project scaffolding generator for **12 software architectures** (layered, monolithic, client-server, REST API, clean, hexagonal, microservices, SOA, event-driven, serverless, plugin-based, modular frontend). Each pattern lives in its own module with a description, when to use it and when to avoid it.

```bash
python -m architectures list
python -m architectures show hexagonal
python -m architectures create clean my_api --output ./work
python -m architectures create microservices shop --units 3 --dry-run
```

Generated projects include `main.py`, `README.md`, `requirements.txt` and `.env.example`; existing files are never overwritten. No third-party dependencies.
