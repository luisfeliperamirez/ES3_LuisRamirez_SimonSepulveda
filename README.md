# Tienda de Cómics - Catálogo y Reservas

## Integrantes
- Luis-Felipe Ramírez
- Simón Sepúlveda

## Instalación y ejecución local

## Programas requeridos
- Python (3.15.0)
- Git (version 2.56.0.windows.4)

## 1. Clonar el repositorio desde CMD o la terminal de VSCode (si es que se encuentra instalado):
git clone https://github.com/luisfeliperamirez/ES3_LuisRamirez_SimonSepulveda.git

Si el repositorio ya se encontraba en su PC, asegurarse de tener la versión final con el siguiente comando:
git pull

cd ES3_LuisRamirez_SimonSepulveda

## 2. Crear y activar el entorno virtual:
python -m venv .venv
.venv\Scripts\activate

## 3. Instalar dependencias:
pip install -r requirements.txt

## 4. Configurar la variable de entorno (.env)
I - Busque el archivo llamado .env ejemplo
II - Copie ese archivo y péguelo en la misma dirección en la que se encontraba,
luego ingrese la clave secreta a dicho archivo copiado, sumado a rellenar el resto
de campos necesarios

///Archivo ".env ejemplo"

(

DEBUG=True
SECRET_KEY=secretkeycontrasenia <<<<
PORT=8000
DATABASE_URL=SQLite:///db.sqlite3

)

III - Finalmente, cámbiele el nombre a la copia (de ".env ejemplo" a simplemente ".env", es importante
que el nombre sea exactamente ".env" para que el archivo ".gitignore" no suba la contraseña al repositorio)

## 5. Ejecutar el servidor:
python manage.py runserver
