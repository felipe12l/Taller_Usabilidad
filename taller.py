import tkinter as tk
from tkinter import messagebox
import threading
import time

# Banco de preguntas
questions = [
    {"q": "¿Capital de Francia?", "options": [
        "París", "Madrid", "Roma"], "answer": 0},
    {"q": "2 + 2 = ?", "options": ["3", "4", "5"], "answer": 1},
    {"q": "Color del cielo?", "options": [
        "Azul", "Verde", "Rojo"], "answer": 0}
]


class TriviaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Trivia Cronometrada")
        self.current = 0
        self.score = 0
        self.timer = 10
        self.paused = False
        self.last_selection = None
        self.timer_thread = None
        self.stop_timer = False
        self.selected_idx = None  # Índice de opción seleccionado

        # Widgets
        self.question_label = tk.Label(root, text="", font=("Arial", 14))
        self.question_label.pack(pady=10)

        self.option_vars = []
        self.option_buttons = []

        for i in range(3):
            var = tk.StringVar()
            btn = tk.Button(root, text="", width=20,
                            command=lambda idx=i: self.select_option(idx))
            btn.pack(pady=5)
            self.option_vars.append(var)
            self.option_buttons.append(btn)

        self.timer_label = tk.Label(
            root, text="Tiempo: 10s", font=("Arial", 12))
        self.timer_label.pack(pady=10)

        self.progress_label = tk.Label(root, text="Pregunta 1 de 3")
        self.progress_label.pack(pady=5)

        # Controles
        self.pause_btn = tk.Button(
            root, text="Pausar", command=self.pause_resume)
        self.pause_btn.pack(side="left", padx=10, pady=10)

        self.undo_btn = tk.Button(root, text="Deshacer", command=self.undo)
        self.undo_btn.pack(side="left", padx=10, pady=10)

        self.retry_btn = tk.Button(root, text="Reintentar", command=self.retry)
        self.retry_btn.pack(side="left", padx=10, pady=10)

        self.confirm_btn = tk.Button(
            root, text="Confirmar", command=self.confirm_selection, state="disabled")
        self.confirm_btn.pack(pady=10)

        self.load_question()
        self.start_timer()

    def load_question(self):
        q = questions[self.current]
        self.question_label.config(text=q["q"])
        for idx, opt in enumerate(q["options"]):
            self.option_buttons[idx].config(text=opt, state="normal")
        self.progress_label.config(
            text=f"Pregunta {self.current+1} de {len(questions)}")
        self.timer = 30
        self.update_timer_label()
        self.stop_timer = False
        self.selected_idx = None
        # Desactivar botón de confirmar
        self.confirm_btn.config(state="disabled")

    def update_timer_label(self):
        self.timer_label.config(text=f"Tiempo: {self.timer}s")

    def start_timer(self):
        def countdown():
            while self.timer > 0 and not self.stop_timer:
                time.sleep(1)
                if not self.paused:
                    self.timer -= 1
                    self.update_timer_label()
            if self.timer == 0 and not self.stop_timer:
                messagebox.showinfo(
                    "Tiempo agotado", "Se acabó el tiempo para esta pregunta.")
                self.next_question()
        self.timer_thread = threading.Thread(target=countdown)
        self.timer_thread.start()

    def select_option(self, idx):
        self.selected_idx = idx
        self.confirm_btn.config(state="normal")
        # Opcional: resaltar el botón seleccionado

    def confirm_selection(self):
        if self.selected_idx is not None:
            self.last_selection = {
                "question": self.current, "selected": self.selected_idx}
            if self.selected_idx == questions[self.current]["answer"]:
                self.score += 1
            self.selected_idx = None
            self.confirm_btn.config(state="disabled")
            self.next_question()
        else:
            messagebox.showinfo(
                "Confirmar", "Selecciona una opción antes de confirmar.")

    def next_question(self):
        self.stop_timer = True
        time.sleep(0.1)  # Esperar a que termine el hilo
        self.current += 1
        if self.current < len(questions):
            self.load_question()
            self.start_timer()
        else:
            self.end_game()

    def undo(self):
        if self.last_selection and self.current > 0:
            self.stop_timer = True
            self.current = self.last_selection["question"]
            self.score -= 1  # revertir puntaje si estaba bien
            self.last_selection = None
            self.load_question()
            self.start_timer()
        else:
            messagebox.showinfo("Deshacer", "No hay acción para deshacer.")

    def pause_resume(self):
        self.paused = not self.paused
        self.pause_btn.config(text="Reanudar" if self.paused else "Pausar")

    def end_game(self):
        messagebox.showinfo("Juego terminado",
                            f"Puntaje final: {self.score}/{len(questions)}")

    def retry(self):
        self.current = 0
        self.score = 0
        self.last_selection = None
        self.paused = False
        self.load_question()
        self.start_timer()
        self.pause_btn.config(text="Pausar")


# Ejecutar la app
root = tk.Tk()
app = TriviaApp(root)
root.mainloop()
