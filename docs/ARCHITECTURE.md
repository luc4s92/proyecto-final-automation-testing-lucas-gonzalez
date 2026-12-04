# Arquitectura del framework

Framework académico de pruebas UI y API con Python 3.11, Pytest, Selenium, Requests y pytest-html. Se priorizan componentes pequeños, pruebas independientes y una ejecución reproducible.

## Componentes

| Ubicación | Responsabilidad |
|---|---|
| `pages/` | Page Objects: selectores, explicit waits e interacciones con SauceDemo. Las assertions pertenecen a los tests. |
| `api/` | `ApiClient`: GET, POST y DELETE mediante Requests; URL base y timeout `(5, 15)` reutilizados de configuración. |
| `tests/ui/` | Login, catálogo, ordenamiento, carrito y checkout. |
| `tests/api/` | Cinco casos JSONPlaceholder; fixture local con una sesión nueva por prueba y cierre en `finally`. |
| `tests/unit/` | Diecinueve pruebas sin navegador ni red: diez originales, seis del cliente y tres de screenshots/privacidad. |
| `data/` | Entradas externas JSON: usuarios públicos de demostración, productos y datos ficticios de checkout. |
| `utils/config.py` | Rutas desde la raíz, URLs configurables y timeouts. |
| `utils/data_loader.py` | Lectura UTF-8 de JSON; informa archivo ausente o contenido inválido sin ocultar la causa. |
| `utils/screenshot.py` | PNG local, nombre seguro para Windows y contenido base64 para pytest-html. |
| `conftest.py` | Opciones y lectura de datos compartidas; las fixtures de navegador y cliente viven en `tests/ui/` y `tests/api/`. |
| `pytest.ini` | Descubrimiento, markers, logging nativo y reporte HTML autocontenido. |
| `requirements.txt` | Cuatro dependencias directas y versiones transitivas fijadas. |

## Decisiones técnicas

- **POM simple:** `BasePage`, `LoginPage`, `InventoryPage`, `CartPage`, `CheckoutPage`. No se agregan capas de servicios ni un ejecutor propio.
- **Sin estado compartido:** cada test UI obtiene una sesión nueva. El finalizer del navegador se registra antes del setup y el driver se guarda temporalmente en `item.stash`; así puede capturarse un fallo de setup antes de cerrarlo. La sesión API mantiene `yield`/`finally`. Ninguna fixture de navegador es `autouse`.
- **Selenium Manager:** Selenium resuelve ChromeDriver; no se utiliza webdriver-manager. La caché se mantiene dentro de `.venv/selenium-cache`.
- **Sin pausas fijas:** `WebDriverWait` espera estados visibles, elementos clickeables y transiciones. Se priorizan selectores `data-test`.
- **Datos separados:** se reutiliza el lector JSON. Los precios se comparan con `Decimal` para evitar errores de coma flotante.
- **Selección independiente:** markers `ui` y `api`; las pruebas locales no requieren Chrome. `--headless` habilita Chrome sin ventana; sin la opción se ejecuta visible.
- **Errores visibles:** no se reintentan tests automáticamente ni se desactiva la validación TLS.

## Configuración

| Configuración | Valor predeterminado |
|---|---|
| `UI_BASE_URL` | `https://www.saucedemo.com/` |
| `API_BASE_URL` | `https://jsonplaceholder.typicode.com/` |
| Espera UI | 10 segundos |
| Timeout HTTP | Conexión 5 segundos, lectura 15 segundos |

Las URLs admiten variables de entorno con los mismos nombres. Ejecutar los comandos desde la raíz usando `.venv/Scripts/python.exe`.

## Reportes y límites

Pytest genera `reports/report.html` mediante `--self-contained-html`; cada ejecución reemplaza el reporte predeterminado. Usar `--html=reports/nombre.html` para conservar varias ejecuciones. El logging nativo escribe en consola y `logs/test-run.log`, con fecha, hora, nivel, módulo y mensaje. Cada módulo usa `logging.getLogger(__name__)`, sin agregar handlers. Se registra inicio, fase fallida y resultado final del test, acciones UI, apertura/cierre de Chrome, HTTP y generación de capturas.

`pytest_runtest_makereport` captura fallos UI de setup/call solo si existe un driver. Guarda en `screenshots/` un PNG con nombre del test sanitizado, fecha, hora, microsegundos y sufijo UUID; la escritura exclusiva evita sobrescribir evidencia. Adjunta base64 mediante `pytest_html.extras.png`, sin enlaces externos al PNG. Errores de archivo, WebDriver o su transporte generan una advertencia sin reemplazar el fallo original; el finalizer sigue cerrando Chrome. No se captura en tests exitosos ni sin driver, antes de crearlo o después de cerrarlo.

Los logs HTTP incluyen método, ruta sin query/fragmento y estado; ante errores se registra la clase de excepción, no su texto. No se registran usuarios, contraseñas, headers, payloads ni respuestas completas. Los IDs de parametrización deben seguir siendo descriptivos y no contener secretos.

JSONPlaceholder simula escrituras: POST y DELETE se validan por su respuesta inmediata, sin asumir persistencia. El cliente devuelve `requests.Response`, incluso para 404, y deja propagar errores de conexión y timeout; no agrega retries ni assertions. Una única función interna concentra URL y timeout para las tres operaciones. Los sitios públicos y la descarga inicial del driver requieren conexión a Internet. El workflow opcional de GitHub Actions ejecuta la suite headless en Ubuntu 24.04 con Python 3.11.4 y conserva evidencias como artefactos. El repositorio está publicado y CI se ejecutó exitosamente; las ejecuciones y sus duraciones se detallan en el [README](../README.md#integración-continua), sin confundirlas con el tiempo local de Pytest.

## Estado validado

- Fase 1: Python 3.11.4, diez pruebas locales aprobadas, versiones fijadas y `pip check` correctos; HTTPS 200 de ambos sitios.
- Fase 2: ocho casos UI implementados en diez ejecuciones parametrizadas. Dos pasadas headless aprobadas; suite disponible completa: veinte pruebas aprobadas. Checkout ejecutado individualmente y login también en modo visible.
- El driver vive en `tests/ui/conftest.py`, no en una fixture global/autouse. Un fallo intencional local confirmó el cierre del servicio; el probe se retiró. La comparación con el commit base conservó stdout, stderr y salida de las selecciones unitarias/API con `--headless`, sin construir Chrome.
- Se deshabilitan los avisos del gestor de contraseñas de Chrome durante los tests: los probes iniciales no avanzaban desde el carrito y el flujo se completó con esas preferencias. No se desactiva TLS ni se fuerza la navegación con JavaScript.
- Fase 3: cinco casos API en seis ejecuciones (dos payloads POST). Dos pasadas API aprobadas; un POST individual también. La segunda pasada y el caso individual funcionaron bloqueando imports de Selenium, demostrando independencia del navegador. Al cierre de Fase 3 la suite alcanzó 32 pruebas aprobadas (16 unitarias, 10 UI y 6 API), sin modificar la UI verificada.
- Fase 4: probes locales de call/setup, errores de captura/escritura y fallo sin WebDriver conservaron los errores originales y cerraron cuatro navegadores. Dos PNG válidos quedaron incrustados; una copia del HTML los mostró en Chrome sin conexión mientras los originales no estaban disponibles. Los PNG se restauraron y los probes se retiraron. Tres checks unitarios adicionales cubren nombres/archivos y privacidad, sin cambiar las 32 pruebas anteriores. Regresión de Fase 4: 35 aprobadas en 52,29 s; logs de ejecución auditados sin credenciales ni handlers duplicados. El [README](../README.md) contiene la guía principal. La verificación independiente adicional de privacidad permanece incompleta por una restricción del entorno; no se declara aprobada.

La validación final de Fase 6 aprobó 35 ejecuciones en 53,37 s, sin cambios de código. Una instalación temporal limpia reprodujo los 29 paquetes fijados, aprobó 19 unitarias y coleccionó las 35 pruebas; PyYAML no es dependencia del framework. La revisión de fuentes no identificó defectos concretos; no sustituye el dictamen independiente de privacidad pendiente.

Los archivos locales de operación de herramientas, `.venv`, cachés y evidencias generadas quedan excluidos de Git. No contienen entregables académicos ni se eliminan para trabajar.
