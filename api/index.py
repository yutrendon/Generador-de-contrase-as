from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import random
import re

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

CONTRASENAS_COMUNES = {
    "123456",
    "password",
    "admin",
    "qwerty",
    "12345678",
    "abc123"
}

REEMPLAZOS = {
    "a": "@",
    "e": "3",
    "i": "1",
    "o": "0",
    "s": "$"
}


def transformar_palabra(texto):
    resultado = ""

    for letra in texto:
        resultado += REEMPLAZOS.get(
            letra.lower(),
            letra
        )

    return resultado


def generar_contrasenas(palabras):

    simbolos = "!@#$%&*?"
    resultado = []

    for _ in range(3):

        password = ""

        for palabra in palabras:
            password += transformar_palabra(
                palabra.capitalize()
            )

        password += random.choice(simbolos)
        password += str(random.randint(10, 99))

        while len(password) < 12:
            password += random.choice(
                "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                "abcdefghijklmnopqrstuvwxyz"
                "0123456789"
                "!@#$%&*?"
            )

        resultado.append(password)

    return resultado


def validar_contrasena(password):

    errores = []

    if len(password) < 12:
        errores.append("Debe tener al menos 12 caracteres")

    if not re.search(r"[A-Z]", password):
        errores.append("Debe contener una letra mayúscula")

    if not re.search(r"[a-z]", password):
        errores.append("Debe contener una letra minúscula")

    if not re.search(r"\d", password):
        errores.append("Debe contener un número")

    if not re.search(r"[!@#$%&*?]", password):
        errores.append("Debe contener un símbolo")

    if password.lower() in CONTRASENAS_COMUNES:
        errores.append("Es una contraseña demasiado común")

    return errores


def nivel_seguridad(password):

    puntos = 0

    if len(password) >= 12:
        puntos += 1

    if re.search(r"[A-Z]", password):
        puntos += 1

    if re.search(r"[a-z]", password):
        puntos += 1

    if re.search(r"\d", password):
        puntos += 1

    if re.search(r"[!@#$%&*?]", password):
        puntos += 1

    if puntos <= 2:
        return "Muy Débil"

    elif puntos == 3:
        return "Débil"

    elif puntos == 4:
        return "Media"

    return "Fuerte"


# --- RUTAS CORREGIDAS ABAJO ---

@app.get("/", response_class=HTMLResponse)
async def inicio(request: Request):
    # Se especifican los parámetros por nombre para evitar errores de versión
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.post("/generar", response_class=HTMLResponse)
async def generar(
    request: Request,
    palabras: str = Form(...)
):

    lista = palabras.split()

    if len(lista) > 3:
        lista = lista[:3]

    sugerencias = generar_contrasenas(lista)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "sugerencias": sugerencias
        }
    )


@app.post("/validar", response_class=HTMLResponse)
async def validar(
    request: Request,
    password: str = Form(...)
):

    errores = validar_contrasena(password)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "errores": errores,
            "nivel": nivel_seguridad(password),
            "password": password
        }
    )