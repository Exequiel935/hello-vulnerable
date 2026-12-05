from flask import Flask, request
import hashlib

app = Flask(__name__)

ADMIN_PASSWORD = "admin123"
app.config["SECRET_KEY"] = "clave-super-secreta"


def saludo(nombre):
    return f"<h1>Hola {nombre}</h1>"


@app.route("/")
def home():
    return '<h1>App vulnerable DevSecOps</h1><a href="/hello?name=Mundo">Ir a /hello</a> <a href="/hash?v=test">Ir a /hash</a>'


@app.route("/hello")
def hello():
    name = request.args.get("name", "Mundo")
    return saludo(name)


@app.route("/hash")
def hash_value():
    value = request.args.get("v", "")
    return hashlib.md5(value.encode()).hexdigest()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
