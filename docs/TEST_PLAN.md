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

Fase 1 validada: diez pruebas locales aprobadas, dependencias compatibles con Python 3.11.4, conectividad HTTPS y smoke de Chrome correctos. Los casos funcionales y las verificaciones futuras no se consideran aprobados hasta ejecutarlos.

Registrar comandos, resultados y duración reales; diferenciar fallos externos de defectos del framework. La colección de tests no constituye ejecución ni demuestra cobertura. Las evidencias generadas permanecen locales, fuera del control de versiones.
