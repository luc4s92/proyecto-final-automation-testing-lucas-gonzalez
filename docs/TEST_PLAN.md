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
| Entrega | Repositorio público publicado, integración en `main` realizada y CI opcional ejecutado exitosamente con artefacto disponible. |

## Estado de validación

| Ejecución real de Fase 6 | Resultado | Duración Pytest |
|---|---|---|
| Unitarias | 19 aprobadas | 0,39 s |
| API sin Selenium | 6 aprobadas | 1,66 s |
| UI headless | 10 aprobadas | 45,96 s |
| Suite completa headless | 35 aprobadas | 53,37 s |

Son 13 casos funcionales (ocho UI y cinco API), con 16 ejecuciones parametrizadas, más 19 unitarias: 35 ejecuciones totales. No se modificaron código ni assertions durante esta validación. Una instalación temporal separada reprodujo exactamente los 29 paquetes de `requirements.txt`, pasó `pip check` y las 19 unitarias, y coleccionó las 35 pruebas sin PyYAML ni herramientas de agentes. El entorno principal no se modificó.

Colección: 35 pruebas; markers y `pip check` correctos. POST utiliza dos payloads ficticios de `data/posts.json`. Login inválido mantiene dos combinaciones externas y ordenamiento dos sentidos. Las pruebas unitarias del cliente verifican URL/timeout, retorno de 404 sin excepción, propagación de timeout/conexión sin retry y cierre de sesión. En Fase 4 se agregaron solo tres checks: dos de nombres/archivos de screenshots y uno de privacidad del log (payload, excepción y token de query).

La suite API se ejecutó bloqueando todo import de Selenium: no necesita ni inicializa Chrome. Los cinco probes de reporting provocaron cuatro fallos y un error de setup, con salida Pytest 1 esperada. No son defectos de los sitios públicos. Verificaron captura en call/setup, manejo de error del driver y de escritura, fallo sin driver y cierre de los cuatro navegadores. Los probes se retiraron; las evidencias locales se conservaron.

Las 32 pruebas anteriores conservan sus assertions. Dos PNG válidos se capturaron antes de cerrar Chrome y quedaron incrustados byte a byte en el reporte. Una copia del HTML mostró ambas imágenes con Chrome sin conexión y los PNG originales temporalmente fuera de su ruta; luego se restauraron. Los errores originales siguieron visibles incluso al fallar la captura o la escritura.

La auditoría verificó inicio/fin único por test, acciones UI, HTTP y errores, sin usuarios, contraseñas, payloads ni secretos ficticios del check de privacidad en los logs de ejecución. Una prueba detectó y corrigió el registro de tokens de query; se omiten query/fragmento y texto de excepciones, sin modificar la petición HTTP. No se generaron screenshots UI en las suites exitosas. El [README](../README.md) documenta instalación y ejecución; no se afirma aprobación de la verificación independiente adicional de privacidad, que continúa incompleta.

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

Los reportes HTML son autocontenidos por configuración. Los resultados de arriba corresponden a las ejecuciones observadas; los comandos permiten repetirlas, no garantizan disponibilidad futura del sitio público. Las salidas finales se conservan en `logs/phase6-validation.json`, con reportes `reports/phase6-{unit,api,ui,full}.html` y logs `logs/phase6-{unit,api,ui,full}.log`. El HTML autocontenido final contiene las 35 aprobadas y el log registra un inicio y un fin por prueba; `logs/phase6-report-log-review.json` registra esta comprobación. `logs/phase6-clean-install.json` registra la instalación limpia. Los controles reales de fallo e imágenes offline de Fase 4 no se repitieron: se conservaron y comprobaron sus evidencias `reports/phase4-controlled.html`, `logs/phase4-controlled.json`, `logs/phase4-offline.json` y `logs/phase4-audit.json`. Todo queda fuera de Git.

Registrar comandos, resultados y duración reales; diferenciar fallos externos de defectos del framework. La colección de tests no constituye ejecución ni demuestra cobertura. Las evidencias generadas permanecen locales, fuera del control de versiones.

## Matriz de cumplimiento para la entrega

### Obligatorios

| Requisito | Evidencia | Estado real y limitación |
|---|---|---|
| Python | Python 3.11.4; ejecución principal e instalación limpia | Cumplido localmente |
| Pytest | `pytest.ini`, pytest 9.2.0; colección de 35 pruebas | Cumplido |
| Selenium WebDriver | Selenium 4.54.0; 10 UI headless aprobadas localmente; workflow exitoso en Ubuntu | Cumplido; resultados individuales locales separados de CI |
| Requests | Requests 2.34.2; 6 API aprobadas | Cumplido; requiere Internet |
| Git y GitHub | Historial y ramas reales; [repositorio público](https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez) | Cumplido |
| Organización clara de directorios | `pages/`, `api/`, `tests/{ui,api,unit}/`, `utils/`, `data/`, `docs/` | Cumplido; internos y evidencias ignorados |
| Page Object Model | Cinco Page Objects en `pages/`, explicit waits y selectores `data-test` | Cumplido; sin assertions ni sleeps en POM |
| Mínimo cinco casos UI | Ocho casos funcionales, 10 ejecuciones aprobadas | Cumplido |
| Escenario negativo UI | Login inválido y usuario bloqueado en `test_login.py` | Cumplido |
| Parametrización | Login inválido, ordenamiento y creación de posts | Cumplido; 13 casos funcionales generan 16 ejecuciones |
| Datos externos | Cuatro JSON en `data/`, `utils/data_loader.py` | Cumplido; datos ficticios/cuentas públicas |
| Screenshots automáticos ante fallos | Hook raíz y `utils/screenshot.py`; controles reales de call/setup | Cumplido en Fase 4; no se repitieron los probes |
| Nombres descriptivos de screenshots | Nombre de prueba, fecha, hora, microsegundos y UUID; unitarias | Cumplido; nombre seguro para Windows |
| Mínimo tres casos API | Cinco casos funcionales, 6 ejecuciones aprobadas | Cumplido |
| GET, POST y DELETE | `api/api_client.py`, `tests/api/test_posts.py` | Cumplido; POST/DELETE no persisten en JSONPlaceholder |
| Validación de códigos HTTP | Assertions de 200, 201 y 404 | Cumplido |
| Validación de estructura y contenido JSON | Campos, tipos, IDs, contenido y respuesta vacía en `test_posts.py` | Cumplido |
| Escenarios positivos y negativos | Login válido/inválido/bloqueado y API 404, además de GET/POST/DELETE válidos | Cumplido |
| Reportes HTML | pytest-html 4.2.0; `reports/phase6-full.html` con 35 aprobadas | Cumplido localmente; HTML autocontenido |
| Screenshots incluidos en reportes | Dos PNG incrustados byte a byte y visualizados offline en Fase 4 | Cumplido; sin captura cuando no existe driver activo |
| Logging | Inicio/fin único por test, acciones UI y metadatos HTTP; check ficticio de privacidad | Cumplido localmente; no es un dictamen independiente completo |
| Independencia de pruebas | Fixtures por prueba; `driver.quit()` y `session.close()`; API sin Selenium | Cumplido; timeout HTTP `(5, 15)` y navegación acotada |
| Historial de commits | Inicialización, UI, API, reporting, documentación y CI; merges reales | Cumplido; historial preservado |
| Ramas y merges | `main`, `feature/ui-tests`, `feature/api-tests`, `feature/reporting`; merges no-ff | Cumplido; reporting integrado mediante `2547e83` |
| README | Instalación, ejecución, estructura, resultados locales/CI, reportes, limitaciones y asistencia declarada | Cumplido; incluye enlaces reales |
| Repositorio público en GitHub | [Repositorio publicado](https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez) | Cumplido |

### Opcionales

| Requisito | Evidencia | Estado real y limitación |
|---|---|---|
| Encadenamiento de peticiones API | No se implementó dependencia entre pruebas | No implementado; no obligatorio; escrituras simuladas |
| GitHub Actions | [Actions](https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez/actions): `main`/`2547e83` y `feature/reporting`/`2eaa542`, 4 de diciembre de 2026 | Ejecutado exitosamente; workflows de 58 s y 55 s, respectivamente, no tiempos locales de Pytest |
| Artefactos de ejecución en GitHub | Artefacto generado en Actions; `upload-artifact` con `if: always()` | Generación verificada; descarga desde el resumen de la ejecución |

**Control adicional, separado de la consigna académica:** la verificación independiente de privacidad de Fase 4 continúa incompleta y no aprobada. Pasaron 19 unitarias aisladas; un lote adicional fue denegado antes de ejecutarse y no se reintentó ni se eludió. La revisión de fuentes permitidas y las comprobaciones locales existentes con datos ficticios no sustituyen ese dictamen. No se identificó un defecto concreto de privacidad; falta esa garantía independiente, no una funcionalidad académica de la lista anterior.

**Estado final:** proyecto integrado en `main` y publicado en GitHub; requisitos obligatorios de la matriz cumplidos. GitHub Actions se ejecutó exitosamente y generó un artefacto de ejecución. La preparación técnica conserva el dictamen **READY WITH LIMITATIONS**: la verificación independiente de privacidad y el checker estructural auxiliar permanecen incompletos y no aprobados; no se reintentaron las operaciones denegadas. Estos controles no se confunden con funcionalidades académicas ni se consideran resueltos por CI. La revisión final de fuentes no identificó defectos concretos ni requirió correcciones de código. La declaración sobre herramientas de asistencia debe ajustarse a la consigna docente; no se proporcionó una fórmula académica específica.
