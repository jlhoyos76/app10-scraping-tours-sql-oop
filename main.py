import requests
import selectorlib
import time
import mysql.connector
import smtplib
from email.message import EmailMessage



URL = "https://programmer100.pythonanywhere.com/tours/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'}


class Event:
    # Las funciones se han incluido en una clase.
    # Ahora se les llama métodos
    def scrape(self, url):
        """ Scrape: "Extraer información de páginas web de forma automática" la página fuente de la URL"""
        response = requests.get(url, headers=HEADERS)
        source = response.text
        return source


    def extract(self, source):
        # Para extraer la información de un H1 determinado
        extractor = selectorlib.Extractor.from_yaml_file("extract.yaml")
        value = extractor.extract(source)["tours"]
        return value


class Email:
    def send(self, message):
        # 1. Configuración de credenciales y servidor
        EMAIL_ADDRESS = "jlhoyos76@gmail.com"
        EMAIL_PASSWORD = "nmsh ugbf uyrc rlwd"  # Contraseña de aplicaciones
        SMTP_SERVER = "smtp.gmail.com"
        SMTP_PORT = 465

        # 2. Crear el contenido del mensaje
        msg = EmailMessage()
        msg['Subject'] = "Prueba de envío desde Python"
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = "jlhoyosgarcia@hotmail.com"
        msg.set_content(message)

        # 3. Enviar el correo
        try:
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                smtp.send_message(msg)
            print("¡Correo enviado con éxito!")
        except Exception as e:
            print(f"Error al enviar el correo: {e}")


class Database:
    def __init__(self, database_name):
        # Conectamos con la base de datos. El cursor siempre cuando se use
        self.conexion = mysql.connector.connect(
            host="localhost",  # O la IP de tu servidor
            user="root",  # Por ejemplo, "root"
            password="toor",  # La contraseña de tu base de datos
            database=database_name,  # El nombre de la base de datos a conectar
            port=3306  # Puerto por defecto de MySQL
        )

    def store(self, extracted):
        row = extracted.split(",") # separamos por las comas
        row = [item.strip() for item in row] # quitamos espacios y lo metemos en row

        cursor = self.conexion.cursor()
        query = "INSERT INTO events (band, city, date) VALUES (%s, %s, %s)"
        cursor.execute(query, row)
        self.conexion.commit()

    def read(self, extracted):
        var_row = extracted.split(",") # separamos por las comas
        var_row = [item.strip() for item in var_row] # quitamos espacios y lo metemos en row
        print(var_row)

        band, city, date = var_row

        cursor = self.conexion.cursor()
        query = "select * from events where band=%s and city=%s and date=%s"
        cursor.execute(query, (band, city, date))
        rows = cursor.fetchall()
        return rows




if __name__ == "__main__":
    # Para que el programa se ejecute continuamente debemos ponerlo dentro de un while y poner un tiempo antes de
    # ejecutar de nuevo. Se puede utilizar PythonAnywhere
    while True:
        #creamos una instancia de Event()
        event = Event()

        scraped = event.scrape(URL)
        extracted = event.extract(scraped)
        print(extracted)

        if extracted != "No upcoming tours":
            database = Database(database_name="data")
            row = database.read(extracted)
            if not row:
                database.store(extracted)
                #instanciamos email
                email = Email()
                email.send(message="Nuevo evento")
        time.sleep(2)