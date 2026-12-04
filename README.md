# Framework de pruebas UI y API

## Descripción

Trabajo Final Integrador de QA Automation para automatizar una interfaz web y servicios REST con Python. El proyecto separa pruebas unitarias, UI y API, utiliza datos JSON externos y genera reportes HTML, screenshots de fallos UI y logs.

## Tecnologías utilizadas

| Tecnología | Versión o uso |
|---|---|
| Python | 3.11; ejecución local validada con 3.11.4 en Windows |
| Pytest | 9.2.0 |
| Selenium WebDriver | 4.54.0 |
| Requests | 2.34.2 |
| pytest-html | 4.2.0 |
| Git y GitHub | Control de versiones y repositorio público publicado |
| GitHub Actions | Workflow configurado y ejecutado exitosamente |

`requirements.txt` fija las cuatro dependencias directas y sus versiones transitivas. No se utiliza webdriver-manager.

## Sistemas bajo prueba

- UI: https://www.saucedemo.com/
- API: https://jsonplaceholder.typicode.com/

JSONPlaceholder **simula las escrituras**: los tests POST y DELETE validan la respuesta inmediata, sin intentar recuperar o comprobar la eliminación permanente del recurso.

## Estructura del proyecto

Archivos principales; se omiten inicializadores de paquetes y placeholders vacíos:

```text
.github/workflows/tests.yml
api/
  api_client.py
pages/
  base_page.py
  login_page.py
  inventory_page.py
  cart_page.py
  checkout_page.py
tests/
  unit/
    test_config.py
    test_data_loader.py
    test_api_client.py
    test_screenshot.py
    test_api_logging.py
  ui/
    conftest.py
    test_login.py
    test_inventory.py
    test_cart.py
    test_checkout.py
  api/
    conftest.py
    test_posts.py
data/
  users.json
  products.json
  checkout.json
  posts.json
utils/
  config.py
  data_loader.py
  screenshot.py
docs/
  ARCHITECTURE.md
  TEST_PLAN.md
conftest.py
pytest.ini
requirements.txt
.gitignore
README.md
```

`pages/` encapsula la UI; `api/` contiene el cliente HTTP; `tests/` contiene assertions y fixtures específicas. `data/` separa las entradas de prueba y `utils/` reúne configuración, lectura JSON y capturas. El `conftest.py` raíz define opciones, fixtures compartidas y hooks de reporte. `pytest.ini` configura descubrimiento, markers, HTML y logging; `requirements.txt` permite instalar versiones reproducibles.

## Requisitos previos

- Python 3.11, Google Chrome y Git instalados.
- Conexión a Internet para los sitios públicos, dependencias y descarga inicial del driver.
- Windows PowerShell para los comandos locales documentados.

Selenium Manager busca Chrome y gestiona ChromeDriver automáticamente. No es necesario descargar ni configurar manualmente un ejecutable de driver. La caché del proyecto se guarda dentro de `.venv/selenium-cache`.

## Instalación

Repositorio público: https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez

```powershell
git clone https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez.git
cd proyecto-final-automation-testing-lucas-gonzalez
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

Si ya se dispone de la copia local, comenzar desde su raíz y no volver a clonar ni recrear el entorno existente. Si PowerShell impide activar el entorno, no modificar su política: usar directamente `.\.venv\Scripts\python.exe` en lugar de `python` para instalar y ejecutar.

## Ejecución de pruebas

Ejecutar desde la raíz con `.venv` activado; `python` debe resolver al intérprete del entorno.

```powershell
# Suite completa; Chrome visible para los tests UI
python -m pytest

# Suite completa headless
python -m pytest --headless

# Solo unitarias, sin navegador ni red
python -m pytest tests/unit

# Solo UI, headless; omitir --headless para Chrome visible
python -m pytest -m ui --headless

# Solo API, sin necesitar inicializar Chrome
python -m pytest tests/api -m api

# Caso individual de checkout
python -m pytest tests/ui/test_checkout.py::test_ui_008_successful_checkout --headless

# Listar ejecuciones disponibles sin ejecutarlas
python -m pytest --collect-only -q

# Reporte HTML explícito
python -m pytest --headless --html=reports/report.html --self-contained-html
```

Los markers registrados son `ui` y `api`. La colección no equivale a una ejecución aprobada. Para consultar opciones o markers: `python -m pytest --help` y `python -m pytest --markers`.

## Casos de prueba

| ID | Grupo | Caso funcional |
|---|---|---|
| UI-001 | UI | Login exitoso |
| UI-002 | UI | Credenciales inválidas |
| UI-003 | UI | Usuario bloqueado |
| UI-004 | UI | Visualización del catálogo |
| UI-005 | UI | Ordenamiento por precio |
| UI-006 | UI | Agregar producto al carrito |
| UI-007 | UI | Eliminar producto del carrito |
| UI-008 | UI | Checkout exitoso |
| API-001 | API | GET listado de publicaciones |
| API-002 | API | GET publicación existente |
| API-003 | API | GET publicación inexistente, 404 |
| API-004 | API | POST publicación |
| API-005 | API | DELETE publicación |

Son **13 casos funcionales**, no 35: la parametrización produce 10 ejecuciones UI y 6 API. Se agregan 19 ejecuciones unitarias de infraestructura, para un total actual de **35**. Las unitarias validan configuración, JSON, cliente HTTP, nombres de capturas y privacidad del logging; no consultan los sitios públicos.

## Resultados de ejecución

Última ejecución completa local, en Windows con Python 3.11.4:

| Tipo de prueba | Ejecuciones | Aprobadas |
|---|---:|---:|
| Unitarias | 19 | 19 |
| UI | 10 | 10 |
| API | 6 | 6 |
| Total | 35 | 35 |

Duración local de Pytest: **53,37 segundos**. Una instalación temporal limpia desde `requirements.txt` también aprobó 19 unitarias y coleccionó las 35 pruebas, sin necesitar PyYAML ni herramientas de agentes. Estos resultados locales son distintos de las duraciones de los workflows de CI.

## Page Object Model

`BasePage` concentra explicit waits e interacciones compartidas. `LoginPage` maneja el formulario; `InventoryPage`, catálogo/ordenamiento/agregado; `CartPage`, contenido/eliminación/inicio de checkout; `CheckoutPage`, datos/resumen/finalización. Los selectores y acciones están en estas clases; las assertions permanecen en los tests.

Cada prueba UI crea y cierra su propio navegador. Las API utilizan una sesión HTTP por prueba y timeouts explícitos. No hay estado compartido entre casos, sleeps ni retries automáticos.

## Datos externos y parametrización

Los JSON se leen como UTF-8 con `utils/data_loader.py`. `users.json` contiene únicamente cuentas públicas de SauceDemo y combinaciones inválidas; `checkout.json`, datos ficticios. `products.json` define el catálogo y ordenamientos; `posts.json`, dos payloads POST.

`pytest.mark.parametrize` cubre usuario/contraseña inválidos, precio ascendente/descendente y los dos payloads de publicaciones. No usar cuentas personales ni datos sensibles como fixtures o IDs de parametrización.

## Reportes y evidencias

- **HTML:** `reports/report.html`, generado por defecto y autocontenido. Abrirlo localmente, por ejemplo con `Start-Process .\reports\report.html`. Incluye test, estado, duración, logs capturados y detalle del error.
- **Screenshots:** `screenshots/`, solo ante fallos UI de setup/call con driver disponible. Se capturan antes del cierre; nombres sanitizados con test, fecha/hora, microsegundos y UUID. Las imágenes base64 quedan incrustadas en el HTML, sin depender del PNG externo.
- **Logs:** consola y `logs/test-run.log`, con fecha/hora, nivel y mensaje. Se registran lifecycle, acciones UI y metadata HTTP, no contraseñas, payloads ni texto completo de excepciones.

Los directorios se crean cuando corresponden y sus archivos no se versionan. Cada ejecución reemplaza el reporte y log predeterminados; usar `--html=reports/otra-ejecucion.html` y `--log-file=logs/otra-ejecucion.log` para conservar otras evidencias. Un error de captura no reemplaza el fallo original del test.

## Limitaciones conocidas

- Los servicios públicos y sus datos pueden cambiar o no estar disponibles; ejecutar requiere Internet y Chrome para UI.
- Selenium Manager puede necesitar acceso a los servidores de descarga de ChromeDriver.
- JSONPlaceholder no ofrece persistencia real para POST/DELETE.
- No hay captura si el driver no llegó a crearse o ya fue cerrado; no se promete screenshot de un fallo ocurrido después de `quit`.
- Los resultados locales corresponden a Windows con Python 3.11.4; las ejecuciones de CI en Ubuntu se informan por separado.
- La verificación independiente adicional de privacidad quedó **incompleta por una restricción del entorno**. No se considera aprobada ni se interpreta el bloqueo como un defecto reproducido del framework.

## Integración continua

`.github/workflows/tests.yml` ejecuta automáticamente GitHub Actions ante push y pull request, con Ubuntu 24.04, Python 3.11.4 y Chrome headless. Instala dependencias en `.venv`, comprueba Chrome, ejecuta la suite, genera el reporte HTML y conserva HTML/logs/screenshots como artefactos cuando existen, incluso si falla un test. Se utilizan las acciones oficiales checkout, setup-python y upload-artifact, con permisos de lectura del contenido.

El 4 de diciembre de 2026 se verificaron las siguientes ejecuciones exitosas y la generación de un artefacto de ejecución:

| Rama | Commit | Resultado | Duración del workflow |
|---|---|---|---|
| `main` | `2547e83` | Exitoso | 58 s |
| `feature/reporting` | `2eaa542` | Exitoso | 55 s |

Estas duraciones corresponden a los workflows, no al tiempo local de Pytest. No se atribuyen resultados individuales de pruebas de CI que no se hayan comprobado directamente.

Consultar las ejecuciones en la pestaña [Actions](https://github.com/luc4s92/proyecto-final-automation-testing-lucas-gonzalez/actions). Abrir una ejecución y, en su resumen, descargar el artefacto disponible desde **Artifacts**; GitHub puede requerir iniciar sesión para descargarlo. Descomprimirlo para consultar los reportes y evidencias conservados.

## Mantenimiento y referencias

Actualizar datos/locators solo después de comprobar un cambio real del sitio; no debilitar assertions para ocultar fallos. Mantener las versiones fijadas y ejecutar las pruebas afectadas antes de proponer cambios.

Consultar [arquitectura](docs/ARCHITECTURE.md) y [plan y matriz de cumplimiento](docs/TEST_PLAN.md). Se utilizaron herramientas de asistencia de IA durante el desarrollo y la documentación; antes de entregar, verificar la declaración que exija el curso, sin atribuir autoría ni resultados no realizados.
