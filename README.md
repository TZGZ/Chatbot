# ChatBot Simple en Python

Este proyecto es un **chatbot básico con interfaz gráfica en Python**.\
El bot puede mantener un **historial de conversación**, responder a
preguntas sencillas y realizar **operaciones matemáticas simples**,
incluso si el usuario comete errores ortográficos pequeños.

------------------------------------------------------------------------

## Características

-   Interfaz gráfica construida con **Tkinter**.\
-   Área de chat con historial (usuario y bot).\
-   Corrección ortográfica básica con `difflib`.\
-   Respuestas predefinidas:
    -   **Saludos** → "¡Hola! ¿Cómo estás?"\
    -   **Identidad** → "Soy un chatbot sencillo en Python."\
    -   **Ayuda** → Explica cómo interactuar.\
    -   **Qué es la inteligencia artificial** → Definición breve.\
-   Resolución de operaciones matemáticas:
    -   Ejemplo:

            Tú: cuanto es 5 mas 3
            Bot: El resultado es 8

------------------------------------------------------------------------

## Archivos

-   `chatbot_simple.py` → Código principal del chatbot.\
-   `chatbot_simple.bat` → Script para instalar dependencias y ejecutar
    el bot en Windows.

------------------------------------------------------------------------

## Requisitos

-   **Python 3.9+** instalado en tu sistema.\
-   Librería `pillow` (se instalará automáticamente al usar el `.bat`).

------------------------------------------------------------------------

## Ejecución

1.  Clona o descarga este proyecto en tu PC.\

2.  Asegúrate de tener **Python** instalado y agregado al `PATH`.\

3.  Ejecuta el archivo **`chatbot_simple.bat`** con doble clic.

    El `.bat` hará lo siguiente automáticamente:

    -   Instalará las dependencias necesarias (`pillow`).\
    -   Abrirá la interfaz del chatbot.

------------------------------------------------------------------------

## Interfaz

-   Área superior: historial del chat.\
-   Campo de entrada: para escribir mensajes.\
-   Botón **Enviar** (o tecla *Enter*): para enviar tu mensaje.

------------------------------------------------------------------------

## Ejemplos de uso

    Tú: hola
    Bot: ¡Hola! ¿Cómo estás?

    Tú: quien eres
    Bot: Soy un chatbot sencillo en Python.

    Tú: cuanto es 10 por 5
    Bot: El resultado es 50

    Tú: que es inteligencia artificial
    Bot: La inteligencia artificial busca que las máquinas piensen y aprendan.

------------------------------------------------------------------------

## Notas

-   Este proyecto es educativo y muestra cómo crear un chatbot básico en
    Python.\
-   Puedes expandirlo agregando más respuestas, integrando APIs o
    mejorando la comprensión del lenguaje.
