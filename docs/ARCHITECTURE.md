# Arquitectura del framework

Framework académico de pruebas UI y API con Python 3.11, Pytest, Selenium, Requests y pytest-html. Se priorizan componentes pequeños, pruebas independientes y una ejecución reproducible.

## Componentes

| Ubicación | Responsabilidad |
|---|---|
| `pages/` | Page Objects: selectores, explicit waits e interacciones con SauceDemo. Las assertions pertenecen a los tests. |
| `api/` | `ApiClient`: GET, POST y DELETE mediante Requests; URL base y timeout `(5, 15)` reutilizados de configuración. |
| `tests/ui/` | Login, catálogo, ordenamiento, carrito y checkout. |
| `tests/api/` | Cinco casos JSONPlaceholder; fixture local con una sesión nueva por prueba y cierre en `finally`. |
| `tests/unit/` | Diez pruebas originales de configuración/JSON y seis del cliente HTTP, sin navegador ni red. |
| `data/` | Entradas externas JSON: usuarios públicos de demostración, productos y datos ficticios de checkout. |
| `utils/config.py` | Rutas desde la raíz, URLs configurables y timeouts. |
| `utils/data_loader.py` | Lectura UTF-8 de JSON; informa archivo ausente o contenido inválido sin ocultar la causa. |
| `conftest.py` | Opciones y lectura de datos compartidas; las fixtures de navegador y cliente viven en `tests/ui/` y `tests/api/`. |
| `pytest.ini` | Descubrimiento, markers, logging nativo y reporte HTML autocontenido. |
| `requirements.txt` | Cuatro dependencias directas y versiones transitivas fijadas. |

## Decisiones técnicas

- **POM simple:** `BasePage`, `LoginPage`, `InventoryPage`, `CartPage`, `CheckoutPage`. No se agregan capas de servicios ni un ejecutor propio.
- **Sin estado compartido:** cada test UI obtiene una sesión nueva; el cierre se realiza con `yield` y `finally`. Ninguna fixture de navegador es `autouse`.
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

Pytest genera `reports/report.html` mediante `--self-contained-html`; cada ejecución reemplaza el reporte predeterminado. Usar `--html=reports/nombre.html` para conservar varias ejecuciones. El logging base escribe en `logs/test-run.log`.

La captura automática ante fallos, las imágenes incrustadas y el logging completo de acciones se incorporarán en Fase 4. La captura deberá ocurrir antes de cerrar el driver; un fallo previo a crear el navegador no puede tener screenshot.

JSONPlaceholder simula escrituras: POST y DELETE se validan por su respuesta inmediata, sin asumir persistencia. El cliente devuelve `requests.Response`, incluso para 404, y deja propagar errores de conexión y timeout; no agrega retries ni assertions. Una única función interna concentra URL y timeout para las tres operaciones. Los sitios públicos y la descarga inicial del driver requieren conexión a Internet. CI es opcional y se posterga hasta completar lo obligatorio.

## Estado validado

- Fase 1: Python 3.11.4, diez pruebas locales aprobadas, versiones fijadas y `pip check` correctos; HTTPS 200 de ambos sitios.
- Fase 2: ocho casos UI implementados en diez ejecuciones parametrizadas. Dos pasadas headless aprobadas; suite disponible completa: veinte pruebas aprobadas. Checkout ejecutado individualmente y login también en modo visible.
- El driver vive en `tests/ui/conftest.py`, no en una fixture global/autouse. Un fallo intencional local confirmó el cierre del servicio; el probe se retiró. La comparación con el commit base conservó stdout, stderr y salida de las selecciones unitarias/API con `--headless`, sin construir Chrome.
- Se deshabilitan los avisos del gestor de contraseñas de Chrome durante los tests: los probes iniciales no avanzaban desde el carrito y el flujo se completó con esas preferencias. No se desactiva TLS ni se fuerza la navegación con JavaScript.
- Fase 3: cinco casos API en seis ejecuciones (dos payloads POST). Dos pasadas API aprobadas; un POST individual también. La segunda pasada y el caso individual funcionaron bloqueando imports de Selenium, demostrando independencia del navegador. La suite completa actual tiene 32 pruebas aprobadas (16 unitarias, 10 UI y 6 API), sin modificar la UI verificada.
- Un probe con fallo intencional confirmó el cierre de la sesión HTTP; fue retirado. Screenshots automáticos y logging completo siguen pendientes de Fase 4.

Los archivos locales de operación de herramientas, `.venv`, cachés y evidencias generadas quedan excluidos de Git. No contienen entregables académicos ni se eliminan para trabajar.
