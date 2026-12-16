Se utilizó asistencia de inteligencia artificial (del tipo sugerencias de línea de código / Inline Suggestions), así como unas cuantos prompts (ambas herramientas de Copilot Chat en VSCode).

Los prompts se señalarán a continuación:

"En detalles.html, necesito que el botón Comprar (línea 58), dirija a comprar.html, cumpliendo la lógica que involucra views.py y urls.py para su inclusión."

r - Hecho: el botón Comprar en detalle.html ahora enlaza a la ruta nombrada catalogo:comprar. Añadí la vista que renderiza comprar.html en views.py y registré la ruta en urls.py.

Verificación: python manage.py test catalogo pasó correctamente.

Archivos que alteró: 
- test.py
- urls.py (catalogo)
- detalle.html
- views.py

---

"Al hacer click en comprar, me dirije a una página en blanco, no a "comprar.html""

r - La vista y la ruta ya servían comprar.html; la página aparecía en blanco porque su <main> estaba vacío. Ahora la plantilla muestra el título Comprar cómic, un mensaje y un enlace para volver al catálogo: comprar.html.

Verifiqué el cambio con python manage.py test catalogo; pasó correctamente. Actualiza la página en el navegador para ver el contenido.

Archivos que modificó:
comprar.html
test.py
//Ningún cambio relevante. La confusión se debió al utilizar la estructura de bs5 y los constantes errores que no me dejaban ver algo del formulario desechado antes de volver a la versión anterior del proyecto.

---

"una vez clickeado el botón "comprar" cuando se está en los detalles de un cómic, necesito que aquel botón de lleve a "compra.html" (esa parte ya está ok), lo que seguiría sería el presentarle al usuario un formulario, en donde se muestren los campos a rellenar, los cuales serían el nombre del cliente, su RUT, su correo y la cantidad de ejemplares."

r - Implementé el formulario en comprar.html con los campos nombre del cliente, RUT, correo y cantidad de ejemplares. El botón conserva el cómic seleccionado y abre su formulario correspondiente.

Al confirmar, se registra una reserva y se actualiza el stock; el formulario impide pedir más ejemplares de los disponibles. Las cuatro pruebas de catálogo pasaron con python manage.py test catalogo.

Archivos que modificó:
- forms.py
- views.py
- comprar.html
- detalle.html
- urls.py
- tests.py

---

"Gracias, necesito una validación del RUT, pues se pueden escribir letras (aparte de la K).

r - Agregué validación al campo RUT en `forms.py`: acepta números, separadores habituales y `K` solo como dígito verificador; normaliza `k` a `K` y rechaza otras letras. La validación también se aplica en el servidor, no solo en el navegador.

Verifiqué los casos con `python manage.py test catalogo`; las 6 pruebas pasaron.

Archivos que modificó:
- forms.py
- tests.py

___________________________________________________________

                             ES4

 - Se necesitó asistencia de la IA para el campo relacionado a la clave secreta, se utilizó la herramienta Copilot Chat, junto a los siguientes prompts:

prompt:

"Ayuda a terminar de configurar el archivo .env para el funcionamiento de la SECRET_KEY, los archivos a modificar son settings.py y .env, porfavor y.y"

r - "Dejé el trabajo sin cambios, porque cancelaste la confirmación necesaria para resolver la dependencia faltante. La SECRET_KEY ya existe en .env y no la mostré ni la reemplacé. La verificación no pudo continuar: falta django-environ, que tampoco aparece en requirements.txt.

Los cambios locales que ya estaban en settings.py y .gitignore se mantienen intactos."

prompt #2 - "Gracias, se me había olvidado instalar la dependencia que había importado. Ahora requirements.txt se encuentra actualizado y django-enviaron se encuentra instalado, para que no tengas obstáculos en la siguiente acción que mencionaste"

r - "Listo. En settings.py quité el DEBUG = True fijo, que anulaba lo definido en .env. Django ahora lee DEBUG y SECRET_KEY desde allí; comprobé que la clave se carga sin mostrarla y que cambiar DEBUG desde el entorno funciona.

No cambié .env: ya contiene una clave válida y está excluido de Git, así que preservé su valor. manage.py check pasó al proporcionarle temporalmente la configuración de base de datos y caché que faltan en .env; sin esos valores, el chequeo aún falla por CACHE_URL."

prompt #3 - para chequeo y posibles reajustes tras el comando collectstatic:

"Gracias, ahí arregló lo que faltaba.

Ahora el siguiente paso es preparar los archivos estáticos, por lo que lancé el comando: "python manage.py collectstatic", pero el sistema, pese a ejecutar el código, envió una WARNING:

"System check identified some issues:

WARNINGS:
?: (staticfiles.W004) The directory 'C:\Users\ola\ES3_LuisRamirez_SimonSepulveda\static' in the STATICFILES_DIRS setting does not exist.

175 static files copied to 'C:\Users\ola\ES3_LuisRamirez_SimonSepulveda\staticfiles'.
(.venv) PS C:\Users\ola\ES3_LuisRamirez_SimonSepulveda> "

se debería de ajustar algo para re-lanzar el comando, o es mejor mantenerlo tal cual?"

r - "Ajusté settings.py: quité STATICFILES_DIRS, que apuntaba a una carpeta static/ inexistente. Se conserva STATIC_ROOT, destino de collectstatic; los archivos de catalogo/static/ se siguen encontrando mediante Django.

Verifiqué con manage.py check y collectstatic --dry-run: no hay advertencias y los 175 archivos ya están recogidos. Puedes volver a ejecutar python manage.py collectstatic; debería indicar que están actualizados, sin copiarlos de nuevo."

prompt #4 - al mover los archivos, se modificaron las rutas de las imágenes, por lo que, para ahorrar, se le pidió a Copilot ajustar las nuevas rutas:

"Gracias.

Ya que moví los archivos que contenían las imágenes del proyecto, ahora no se ven en la página, debido a el cambio de las rutas/direcciones de dichos archivos. Puedes ayudarme a reajustar la dirección para que vuelvan a mostrarse sin problemas, pls?"

r - "Listo. Dejé las imágenes en las ubicaciones adecuadas para cada uso:

Actualicé base.html y inicio.html para cargar los iconos y gráficos desde catalogo/static/.
Cambié STATIC_URL a /static/ en settings.py, evitando rutas relativas que fallan en páginas internas.
Copié las 12 portadas a media/portadas/. Así, ImageField y futuras cargas desde Django Admin siguen usando MEDIA_ROOT.
Verifiqué que la página responde correctamente y que una portada devuelve HTTP 200. manage.py check también pasó. La suite de catalogo aún reporta fallos en registro y compra, ajenos a estos cambios de imágenes. Dejé las copias originales de las portadas en la carpeta estática para no borrar archivos tuyos."

Para la conexión a Render, se solicitó ayuda a Copilot

prompt #5 - "Gracias. Continuando con el siguiente paso, relacionado con añadir un host a la producción, voy a establecer el proyecto en Render, pero para eso necesito configurar el proyecto para así "conectar" el enlace de Render en settings.py, y el archivo .env igualmente (si es necesario modificarlo). Me ayudas con eso pls"

r - "Listo: configuré settings.py para que, al desplegar en Render, tome automáticamente RENDER_EXTERNAL_HOSTNAME y lo agregue a ALLOWED_HOSTS y CSRF_TRUSTED_ORIGINS. También configuré el proxy HTTPS y que la redirección segura se active cuando DEBUG es False.

No modifiqué .env: Render no carga ese archivo local; configura las variables en el panel del servicio. Como mínimo, establece allí SECRET_KEY (usa una clave segura distinta de la local), DEBUG=False y DATABASE_URL con la URL de una base de datos PostgreSQL de Render. Render proporciona RENDER_EXTERNAL_HOSTNAME automáticamente. Si agregas un dominio propio, añádelo a ALLOWED_HOSTS y su origen https://... a CSRF_TRUSTED_ORIGINS.

Validé tanto el escenario simulado de Render como que la configuración local siga funcionando; manage.py check pasó sin advertencias."

Archivos editados: settings.py

prompt #6 - "Gracias. En el formulario para la creación del host en Render, me piden lo siguiente: "Start Command -
Render runs this command to start your app with each deploy.", junto a un placeholder en el campo que dice: "gunicorn your_aplication.wsgi"
me ayudas a modificar el archivo wsgi.py si es necesario, y señalarme qué ingresar en ese campo para finalizar la creación del host en Render¿?"

r - "No fue necesario modificar wsgi.py: ya expone correctamente config.wsgi:application. Agregué Gunicorn a requirements.txt para que Render lo instale durante el despliegue.

En Start Command, ingresa:

python -m gunicorn config.wsgi:application

Comprobé que Django pasa sus verificaciones y que pip puede leer requirements.txt. Asegúrate de que el Build Command instale las dependencias, por ejemplo pip install -r requirements.txt."

prompt #7 - "Gracias, pero al intentar correr lanzar el deploy en Render, me sale este error:

django.core.exceptions.ImproperlyConfigured: Set the DATABASE_URL environment variable

Tal vez falte introducir DATABASE_URL en settings.py¿?"

r - "No falta añadir DATABASE_URL a settings.py: ya la lee con env.db(). El error significa que la variable no está configurada en el entorno del servicio de Render. No pongas la URL ni sus credenciales en el código.

Agregué psycopg[binary] a requirements.txt, que Django necesita para conectarse a PostgreSQL. Verifiqué que las dependencias se instalan y que Django reconoce una configuración PostgreSQL.

En Render:

Crea una base de datos PostgreSQL, si aún no tienes una.
En el servicio web, abre Environment y agrega DATABASE_URL con la Internal Database URL de esa base —sin comillas—. También puedes vincularla desde Render si te ofrece esa opción.
Guarda los cambios y vuelve a desplegar.
No hace falta modificar el .env local: Render no lo usa, y tu URL local puede seguir apuntando a SQLite."
