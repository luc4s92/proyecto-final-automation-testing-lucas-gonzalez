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

## API — JSONPlaceholder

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
| Screenshots | Fallos UI de setup/call: PNG con test/fecha/hora, captura antes de `quit` e imagen incrustada. Verificar errores de captura/escritura y fallo sin driver; retirar probes y conservar evidencia local. |
| Logging | Inicio/fin y resultado, acciones UI, HTTP, errores y screenshots; sin credenciales, payloads, texto de excepciones ni query/fragmentos. Un único inicio/fin por test en el archivo de log. |
| Control de versiones | `main`, ramas reales, commits descriptivos e integración autorizada; ignorar entorno, cachés, evidencias e internos de herramientas. |
| README (Fase 5) | Propósito, tecnologías, arquitectura, requisitos, instalación/activación, ejecución total/UI/API/headless, reportes, evidencias y limitaciones. |
| Entrega | Repositorio público verificado; publicación y merge requieren autorización. CI opcional después de completar requisitos obligatorios. |

## Estado de validación

| Ejecución real de Fase 3 | Resultado | Duración Pytest |
|---|---|---|
| API, primera pasada | 6 aprobadas; cubre API-001–API-005 | 2,10 s |
| API, segunda pasada sin Selenium | 6 aprobadas | 2,17 s |
| POST individual sin Selenium | 1 aprobada | 0,67 s |
| Unitarias: diez originales y seis del cliente | 16 aprobadas | 0,44 s |
| Regresión UI headless | 10 aprobadas | 48,18 s |
| Suite completa | 32 aprobadas | 47,74 s |

Colección: 32 pruebas; markers y `pip check` correctos. POST utiliza dos payloads ficticios de `data/posts.json`. Login inválido mantiene dos combinaciones externas y ordenamiento dos sentidos. Las pruebas unitarias nuevas verifican URL/timeout, retorno de 404 sin excepción, propagación de timeout/conexión sin retry y cierre de sesión.

La segunda pasada API y el POST individual se ejecutaron bloqueando todo import de Selenium: no se necesita ni inicializa Chrome para ejecutar `tests/api`. Un probe con fallo intencional confirmó el cierre de la sesión HTTP; luego se retiró. No hubo errores de conectividad observados en esta fase.

La UI y las diez pruebas originales permanecen sin cambios. En Fase 2 se verificaron dos pasadas UI, checkout individual, login visible y cierre del driver tras fallo controlado. Screenshots automáticos y logging completo siguen pendientes de Fase 4; README definitivo, de Fase 5.

### Comandos desde PowerShell

```powershell
.\.venv\Scripts\python.exe -m pytest -m api -v --html=reports/api.html
.\.venv\Scripts\python.exe -m pytest tests/api -v --html=reports/api-independent.html
.\.venv\Scripts\python.exe -m pytest -m ui --headless -v --html=reports/ui.html
.\.venv\Scripts\python.exe -m pytest tests/unit -q --html=reports/unit.html
.\.venv\Scripts\python.exe -m pytest --headless -v --html=reports/full.html
.\.venv\Scripts\python.exe -m pytest tests/ui/test_checkout.py --headless -v
.\.venv\Scripts\python.exe -m pytest tests/ui/test_login.py::test_ui_001_successful_login -v
.\.venv\Scripts\python.exe -m pytest --collect-only -q
.\.venv\Scripts\python.exe -m pytest --markers
```

Los reportes HTML son autocontenidos por configuración. Los resultados de arriba corresponden a las ejecuciones observadas; los comandos permiten repetirlas, no garantizan disponibilidad futura del sitio público. Las salidas locales exactas se conservan en `logs/phase3-validation.json`, `logs/phase3-api-first.txt` y `logs/phase3-unit.txt`, fuera de Git.

Registrar comandos, resultados y duración reales; diferenciar fallos externos de defectos del framework. La colección de tests no constituye ejecución ni demuestra cobertura. Las evidencias generadas permanecen locales, fuera del control de versiones.
