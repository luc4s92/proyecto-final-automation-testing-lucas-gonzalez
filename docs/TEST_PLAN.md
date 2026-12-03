# Plan de pruebas y trazabilidad

Implementar los ocho casos UI y los cinco API de la consigna. La parametrización genera más ejecuciones que casos lógicos. Las assertions verifican resultados observables; los Page Objects solo interactúan y exponen estado.

## UI — SauceDemo

Cada caso inicia un Chrome nuevo. Los casos protegidos realizan su propio login mediante una fixture; no dependen de otro test.

| ID | Caso y entradas | Resultado esperado |
|---|---|---|
| UI-001 | Login con `standard_user` y contraseña pública de demostración | URL de inventario, catálogo visible y productos presentes. |
| UI-002 | Parametrizar usuario inválido/contraseña válida y usuario válido/contraseña inválida desde JSON | Permanece en login, catálogo ausente y error exacto: `Epic sadface: Username and password do not match any user in this service`. |
| UI-003 | Login con `locked_out_user` | Permanece en login y error exacto: `Epic sadface: Sorry, this user has been locked out.`. |
| UI-004 | Consultar catálogo después de login | Seis productos esperados con nombre y precio; producto de referencia presente. |
| UI-005 | Parametrizar precio ascendente `lohi` y descendente `hilo` | Precios numéricos ordenados; se conserva el conjunto y la cantidad de productos. |
| UI-006 | Agregar `Sauce Labs Backpack` y abrir carrito | Contador 1; nombre, precio y cantidad 1 correctos. |
| UI-007 | Preparar su propio carrito y eliminar producto | Producto ausente, carrito vacío y contador ausente. |
| UI-008 | Agregar producto, completar datos ficticios JSON, revisar y finalizar | Producto y cantidad correctos; subtotal igual al precio, total igual a subtotal más impuesto; mensaje `Thank you for your order!`. |

Los inputs se leen desde `data/users.json`, `data/products.json` y `data/checkout.json`. No incluir contraseñas en IDs de parametrización o logs. Confirmar selectores y comportamientos sobre el sitio real antes de implementarlos.

## API — JSONPlaceholder (Fase 3)

| ID | Petición | Validaciones |
|---|---|---|
| API-001 | GET `/posts` | 200; lista no vacía; cada entrada incluye `id`/`userId` enteros y `title`/`body` strings; existe ID 1. |
| API-002 | GET `/posts/1` | 200; objeto con claves y tipos correctos; `id == 1`, `userId == 1`; título `sunt aut facere repellat provident occaecati excepturi optio reprehenderit`. |
| API-003 | GET `/posts/99999` | 404 y objeto JSON `{}`; no lanzar excepción antes de validar este negativo esperado. |
| API-004 | POST `/posts` con dos payloads JSON externos | 201; ID entero positivo; título, cuerpo y usuario iguales a lo enviado, con tipos correctos. |
| API-005 | DELETE `/posts/1` | 200 y objeto JSON `{}`. |

Cliente reutilizable con sesión por prueba y timeout explícito. POST y DELETE son simulados: no comprobar persistencia mediante peticiones posteriores.

## Verificación técnica

| Requisito | Evidencia necesaria |
|---|---|
| Independencia | Suite completa, UI/API por separado, repetición UI y casos individuales; fixtures por función. |
| Diez pruebas locales | Configuración, defaults/overrides, timeouts y lector JSON: UTF-8, rutas relativas, archivos ausentes y malformados sin modificar datos. |
| Navegador | Modos visible y headless; cierre después de éxito y fallo controlado; unit/API sin inicializar Chrome. |
| Reporte HTML | IDs, estados, duración y errores; archivo local sin CSS/JS externos. |
| Screenshots (Fase 4) | Fallo UI controlado, nombre test/fecha/hora, captura antes de `quit`, imagen incrustada visible sin archivos externos. Retirar el probe y repetir suite sana. |
| Logging (Fase 4) | Inicio/fin, acciones UI, HTTP, errores y screenshots; sin credenciales. |
| Control de versiones | `main`, ramas reales, commits descriptivos e integración autorizada; ignorar entorno, cachés, evidencias e internos de herramientas. |
| README (Fase 5) | Propósito, tecnologías, arquitectura, requisitos, instalación/activación, ejecución total/UI/API/headless, reportes, evidencias y limitaciones. |
| Entrega | Repositorio público verificado; publicación y merge requieren autorización. CI opcional después de completar requisitos obligatorios. |

## Estado de validación

| Ejecución real de Fase 2 | Resultado | Duración Pytest |
|---|---|---|
| UI headless, primera pasada | 10 aprobadas; cubre UI-001–UI-008 | 51,71 s |
| UI headless, segunda pasada | 10 aprobadas | 49,68 s |
| Diez pruebas locales existentes | 10 aprobadas | 0,34 s |
| Suite completa disponible | 20 aprobadas | 50,71 s |
| Checkout individual headless | 1 aprobada | 6,20 s |
| Login individual visible | 1 aprobada | 2,99 s |

Colección: 20 pruebas; markers y ayuda verificados. Login inválido tiene dos combinaciones externas y ordenamiento tiene dos sentidos. Un probe con fallo intencional confirmó `quit`, salida del servicio 0 y puerto cerrado; luego se retiró. No es un fallo de la suite ni valida screenshots.

Comparación diferencial con el commit base: las selecciones unitarias/API con `--headless` conservan stdout, stderr y código de salida; una guarda impidió inicializar Chrome durante esas comprobaciones. API sigue sin casos: selección vacía con salida 5, no cobertura aprobada.

Fase 1 continúa validada: Python 3.11.4, diez pruebas locales originales y `pip check` correctos. API funcional, screenshots/logging completos y CI no están implementados en esta fase.

### Comandos desde PowerShell

```powershell
.\.venv\Scripts\python.exe -m pytest -m ui --headless -v --html=reports/ui.html
.\.venv\Scripts\python.exe -m pytest tests/unit -q --html=reports/unit.html
.\.venv\Scripts\python.exe -m pytest --headless -v --html=reports/full.html
.\.venv\Scripts\python.exe -m pytest tests/ui/test_checkout.py --headless -v
.\.venv\Scripts\python.exe -m pytest tests/ui/test_login.py::test_ui_001_successful_login -v
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest --markers
```

Los reportes HTML son autocontenidos por configuración. Los resultados de arriba corresponden a las ejecuciones observadas; los comandos permiten repetirlas, no garantizan disponibilidad futura del sitio público. Las salidas locales exactas se conservan en `logs/phase2-validation.json` y `logs/phase2-ui-first.txt`, fuera de Git.

Registrar comandos, resultados y duración reales; diferenciar fallos externos de defectos del framework. La colección de tests no constituye ejecución ni demuestra cobertura. Las evidencias generadas permanecen locales, fuera del control de versiones.
