# -*- coding: utf-8 -*-
"""
ChatBot con interfaz ergonómica (redondeada), historial y tolerancia a errores ortográficos.
Requisitos: pip install customtkinter pillow

Coloca un GIF (avatar) en la ruta GIF_PATH para simular la foto de perfil de la IA.
"""

import re
import unicodedata
from difflib import get_close_matches
from pathlib import Path
from typing import List, Tuple, Optional

# UI
import customtkinter as ctk
from PIL import Image, ImageTk, ImageSequence

# ---------------------------- Configuración ----------------------------

APP_TITLE = "ChatBot IA — Interfaz Ergonómica"
THEME = "System"        # "System" | "Dark" | "Light"
ACCENT_COLOR = "#5B9BFF"  # color de acento para botones/resaltados
WIDTH, HEIGHT = 920, 680

# Ruta del GIF para el avatar de la IA (usa un .gif animado)
GIF_PATH = Path("avatar_ia.gif")  # cambia esta ruta a tu GIF

# ------------------------ Motor de NLU (simple) ------------------------

# Vocabulario base para corrección de palabras (español)
BASE_VOCAB = {
    # Saludos / ayuda
    "hola", "buenos", "dias", "días", "tardes", "noches", "ayuda", "gracias",
    # Identidad
    "quien", "quién", "eres", "tu", "tú",
    # Info IA
    "que", "qué", "es", "inteligencia", "artificial",
    # Operaciones
    "cuanto", "cuánto", "resultado", "suma", "resta",
    "multiplica", "multiplicacion", "multiplicación",
    "divide", "division", "división", "por", "mas", "más", "menos", "entre",
    "igual", "da",
    # Números (palabras comunes)
    "cero","uno","dos","tres","cuatro","cinco","seis","siete","ocho","nueve","diez",
    "once","doce","trece","catorce","quince","dieciseis","dieciséis","diecisiete",
    "dieciocho","diecinueve","veinte","treinta","cuarenta","cincuenta","sesenta",
    "setenta","ochenta","noventa","cien","mil",
}

NUM_WORDS = {
    "cero":0, "uno":1, "una":1, "un":1, "dos":2, "tres":3, "cuatro":4, "cinco":5,
    "seis":6, "siete":7, "ocho":8, "nueve":9, "diez":10, "once":11, "doce":12,
    "trece":13, "catorce":14, "quince":15, "dieciseis":16, "dieciséis":16,
    "diecisiete":17, "dieciocho":18, "diecinueve":19, "veinte":20,
    "treinta":30, "cuarenta":40, "cincuenta":50, "sesenta":60,
    "setenta":70, "ochenta":80, "noventa":90, "cien":100, "mil":1000
}

OP_SYNONYMS = {
    "+": {"+", "mas", "más", "suma"},
    "-": {"-", "menos", "resta"},
    "*": {"*", "por", "x", "multiplica", "multiplicacion", "multiplicación"},
    "/": {"/", "entre", "divide", "division", "división"}
}

INTENTS = {
    "greet": {"hola", "buenos dias", "buenas tardes", "buenas noches"},
    "who": {"quien eres", "quién eres", "quien eres tu", "quién eres tú"},
    "help": {"ayuda", "necesito ayuda", "como te uso", "¿ayuda?"},
    "what_is_ai": {"que es inteligencia artificial", "qué es inteligencia artificial"},
}

def strip_accents(text: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", text)
                   if unicodedata.category(ch) != "Mn")

def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = strip_accents(text)
    # quitar signos de puntuación fuera de operadores matemáticos
    text = re.sub(r"[^\w\s\+\-\*\/x]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def correct_token(token: str, vocab: set, cutoff: float = 0.78) -> str:
    if token in vocab:
        return token
    candidates = get_close_matches(token, vocab, n=1, cutoff=cutoff)
    return candidates[0] if candidates else token

def correct_sentence(tokens: List[str]) -> List[str]:
    return [correct_token(t, BASE_VOCAB) for t in tokens]

def words_to_number(tokens: List[str]) -> Optional[int]:
    """Convierte números en español simples a int (hasta miles de forma básica)."""
    if not tokens:
        return None
    total, current = 0, 0
    for t in tokens:
        if t not in NUM_WORDS:
            return None
        val = NUM_WORDS[t]
        if val == 1000:
            current = max(1, current) * 1000
            total += current
            current = 0
        else:
            # manejo básico de decenas + unidades (ej: veinte tres -> 23)
            if val >= 20 and val % 10 == 0:
                current += val
            else:
                current += val
    total += current
    return total

def parse_numbers_from_text(tokens: List[str]) -> List[float]:
    nums = []
    buffer_words = []
    for t in tokens:
        # números en dígitos
        if re.fullmatch(r"\d+(?:[.,]\d+)?", t):
            nums.append(float(t.replace(",", ".")))
            buffer_words = []
            continue
        # acumular palabras numéricas
        if t in NUM_WORDS:
            buffer_words.append(t)
        else:
            if buffer_words:
                val = words_to_number(buffer_words)
                if val is not None:
                    nums.append(float(val))
                buffer_words = []
    if buffer_words:
        val = words_to_number(buffer_words)
        if val is not None:
            nums.append(float(val))
    return nums

def detect_operator(tokens: List[str]) -> Optional[str]:
    for op, syns in OP_SYNONYMS.items():
        for t in tokens:
            if t in syns:
                return op
    # buscar símbolos directos
    for t in tokens:
        if t in {"+","-","*","/","x"}:
            return "*" if t == "x" else t
    return None

def is_math_question(text: str) -> bool:
    return any(kw in text for kw in ["cuanto", "resultado", "=", "+", "-", "*", "/", "x", "mas", "más", "menos", "por", "entre", "suma", "resta", "multiplica", "divide"])

def try_answer_math(user_text: str, tokens: List[str]) -> Optional[str]:
    # Extraer operator
    op = detect_operator(tokens)
    numbers = parse_numbers_from_text(tokens)
    # También intentar extraer de expresiones tipo "2+2", "10/5", etc.
    if not numbers or len(numbers) < 2 or op is None:
        expr_candidates = re.findall(r"(?:(?:\d+(?:[.,]\d+)?)|[+\-*/x])+", user_text.replace(" ", ""))
        for ec in expr_candidates:
            expr = ec.replace("x", "*").replace(",", ".")
            if re.search(r"\d[+\-*/]\d", expr):
                try:
                    res = eval(expr, {"__builtins__": {}}, {})
                    return f"El resultado es {res}"
                except Exception:
                    pass

    if op and len(numbers) >= 2:
        a, b = numbers[0], numbers[1]
        try:
            if op == "+": res = a + b
            elif op == "-": res = a - b
            elif op == "*": res = a * b
            elif op == "/":
                if b == 0:
                    return "No puedo dividir entre cero."
                res = a / b
            else:
                return None
            # Evitar .0 innecesario
            res = int(res) if isinstance(res, float) and res.is_integer() else res
            return f"El resultado es {res}"
        except Exception:
            return "Hubo un problema al calcular. ¿Puedes reformular?"
    return None

def match_intent(norm_text: str) -> Optional[str]:
    norm_text_spaced = re.sub(r"\s+", " ", norm_text)
    for intent, phrases in INTENTS.items():
        for p in phrases:
            # corrección leve con coincidencia difusa por tokens
            p_norm = normalize_text(p)
            if p_norm in norm_text_spaced:
                return intent
            # similitud por aproximación (simple)
            if get_close_matches(p_norm, [norm_text_spaced], n=1, cutoff=0.82):
                return intent
    return None

def nlu_reply(user_text: str) -> str:
    norm = normalize_text(user_text)
    tokens_raw = norm.split()
    tokens = correct_sentence(tokens_raw)

    # Intentos de matemáticas con tolerancia a errores
    if is_math_question(norm) or is_math_question(" ".join(tokens)):
        ans = try_answer_math(norm, tokens)
        if ans:
            return ans

    # Intents básicos
    intent = match_intent(" ".join(tokens))
    if intent == "greet":
        return "¡Hola! ¿En qué puedo ayudarte hoy?"
    if intent == "who":
        return "Soy un asistente conversacional que entiende preguntas con pequeños errores ortográficos y puede hacer cálculos simples."
    if intent == "help":
        return "Puedes preguntarme cosas como: \"¿cuánto es 12 por 7?\", \"¿quién eres?\" o \"¿qué es inteligencia artificial?\""
    if intent == "what_is_ai":
        return ("La inteligencia artificial es un campo de la informática que crea sistemas capaces de realizar tareas "
                "que normalmente requieren inteligencia humana, como razonar, aprender o entender lenguaje.")

    # Respuesta por defecto
    return "Te entiendo, aunque puede que haya errores ortográficos. ¿Podrías darme un poco más de detalle o un ejemplo?"

# --------------------------- Interfaz (UI) ------------------------------

class AnimatedGIF(ctk.CTkLabel):
    """Label animado para GIF usando PIL."""
    def __init__(self, master, gif_path: Path, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.frames = []
        self.delay = 80
        self._idx = 0
        self._running = False

        try:
            img = Image.open(gif_path)
            self.delay = img.info.get("duration", 80) or 80
            for frame in ImageSequence.Iterator(img):
                # recortar/cuadrar y suavizar
                frame = frame.convert("RGBA")
                size = (56, 56)
                frame = frame.resize(size, Image.LANCZOS)
                # crear máscara circular
                mask = Image.new("L", size, 0)
                from PIL import ImageDraw
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0,0,size[0],size[1]), fill=255)
                rounded = Image.new("RGBA", size)
                rounded.paste(frame, (0,0), mask)
                self.frames.append(ImageTk.PhotoImage(rounded))
            if self.frames:
                self.configure(image=self.frames[0])
                self._running = True
                self.after(self.delay, self._animate)
        except Exception:
            # Fallback: círculo estático
            circle = Image.new("RGBA", (56,56), (0,0,0,0))
            from PIL import ImageDraw
            d = ImageDraw.Draw(circle)
            d.ellipse((0,0,56,56), fill=(91,155,255,255))
            self.frames = [ImageTk.PhotoImage(circle)]
            self.configure(image=self.frames[0])

    def _animate(self):
        if not self._running or not self.frames:
            return
        self._idx = (self._idx + 1) % len(self.frames)
        self.configure(image=self.frames[self._idx])
        self.after(self.delay, self._animate)

class ChatBubble(ctk.CTkFrame):
    def __init__(self, master, text: str, is_user: bool = True):
        super().__init__(master, fg_color="transparent")
        bubble_color = "#1F6FEB" if is_user else "#2B2B2B"
        text_color = "#FFFFFF"
        anchor = "e" if is_user else "w"

        wrap = ctk.CTkFrame(self, corner_radius=18, fg_color=bubble_color)
        label = ctk.CTkLabel(
            wrap, text=text, justify="left", text_color=text_color,
            font=ctk.CTkFont(size=14), wraplength=520
        )
        label.pack(padx=12, pady=10)
        wrap.pack(anchor=anchor, padx=8, pady=6)

class ChatUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode(THEME)
        ctk.set_default_color_theme("blue")

        self.title(APP_TITLE)
        self.geometry(f"{WIDTH}x{HEIGHT}")
        self.minsize(780, 560)

        # Grid principal
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Sidebar (avatar + título)
        sidebar = ctk.CTkFrame(self, corner_radius=20, fg_color="#121212")
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(16,8), pady=16)
        sidebar.grid_rowconfigure(4, weight=1)

        # Avatar GIF
        avatar = AnimatedGIF(sidebar, GIF_PATH)
        avatar.grid(row=0, column=0, padx=16, pady=(16,8), sticky="n")

        title = ctk.CTkLabel(sidebar, text="IA Asistente", font=ctk.CTkFont(size=18, weight="bold"))
        title.grid(row=1, column=0, padx=16, pady=(0,4))

        subtitle = ctk.CTkLabel(sidebar, text="Entiende errores ortográficos\n e incluye historial.", font=ctk.CTkFont(size=12))
        subtitle.grid(row=2, column=0, padx=16, pady=(0,12))

        theme_switch = ctk.CTkSegmentedButton(sidebar, values=["System","Dark","Light"], command=self._set_theme)
        theme_switch.set(THEME)
        theme_switch.grid(row=3, column=0, padx=16, pady=8, sticky="ew")

        info = ctk.CTkTextbox(sidebar, height=160, corner_radius=16)
        info.insert("end", "Consejos:\n• Escribe: \"¿Cuánto es 12 por 7?\"\n• Pruébame con pequeños typos ;)\n• Cambia el tema arriba.\n")
        info.configure(state="disabled")
        info.grid(row=5, column=0, padx=16, pady=16, sticky="ew")

        # Área de chat
        ChatArea = ctk.CTkScrollableFrame(self, corner_radius=20)
        ChatArea.grid(row=0, column=1, sticky="nsew", padx=(8,16), pady=(16,8))
        ChatArea.grid_columnconfigure(0, weight=1)
        self.chat_container = ChatArea

        # Input
        input_bar = ctk.CTkFrame(self, corner_radius=20)
        input_bar.grid(row=1, column=1, sticky="ew", padx=(8,16), pady=(8,16))
        input_bar.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(input_bar, placeholder_text="Escribe tu mensaje...",
                                  height=48, corner_radius=24)
        self.entry.grid(row=0, column=0, padx=(12,8), pady=12, sticky="ew")
        self.entry.bind("<Return>", self._on_send)

        self.send_btn = ctk.CTkButton(
            input_bar, text="Enviar", height=48, corner_radius=24,
            fg_color=ACCENT_COLOR, hover_color="#3C7BE0",
            command=self._on_send
        )
        self.send_btn.grid(row=0, column=1, padx=(8,12), pady=12)

        # Historial en memoria
        self.history: List[Tuple[str, str]] = []
        self._bot_greeting()

    # ----------------------- Lógica de conversación -----------------------

    def _bot_greeting(self):
        self._add_message("¡Hola! Soy tu asistente. Puedo entender preguntas con pequeños errores ortográficos y hacer operaciones simples. ¿Qué necesitas?", is_user=False)

    def _on_send(self, event=None):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self._add_message(text, is_user=True)

        # Respuesta del bot (NLU + reglas simples)
        reply = nlu_reply(text)
        self._add_message(reply, is_user=False)

    def _add_message(self, text: str, is_user: bool):
        bubble = ChatBubble(self.chat_container, text, is_user=is_user)
        bubble.grid(column=0, sticky="w" if not is_user else "e")
        self.history.append(("user" if is_user else "bot", text))
        # autoscroll
        self.chat_container._parent_canvas.yview_moveto(1.0)

    # ----------------------------- UI utils ------------------------------

    def _set_theme(self, value: str):
        ctk.set_appearance_mode(value)

# ------------------------------ Main -----------------------------------

if __name__ == "__main__":
    app = ChatUI()
    app.mainloop()
