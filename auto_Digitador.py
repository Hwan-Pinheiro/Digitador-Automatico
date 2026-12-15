"""
Auto Digitador - cola o texto, clica em Iniciar e ele digita onde o cursor estiver.

Instalação:
    pip install pynput

Uso:
    1. Cole o texto na caixa.
    2. Ajuste o atraso inicial e a velocidade.
    3. Clique em "Iniciar" e, dentro do atraso, clique no campo do site
       onde o texto deve ser digitado.
    4. Para parar a qualquer momento: botão "Parar" ou tecla ESC.
"""

import random
import threading
import time
import tkinter as tk
from tkinter import ttk

from pynput.keyboard import Controller, Key, Listener

teclado = Controller()


class AutoDigitador:
    def __init__(self, root):
        self.root = root
        self.parar_evento = threading.Event()
        self.digitando = False

        root.title("Auto Digitador")
        root.geometry("560x520")
        root.minsize(480, 460)

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Texto a ser digitado:").pack(anchor="w")

        caixa = ttk.Frame(frame)
        caixa.pack(fill="both", expand=True, pady=(4, 10))
        self.texto = tk.Text(caixa, wrap="word", height=12, undo=True)
        barra = ttk.Scrollbar(caixa, command=self.texto.yview)
        self.texto.configure(yscrollcommand=barra.set)
        self.texto.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        opcoes = ttk.Frame(frame)
        opcoes.pack(fill="x")

        ttk.Label(opcoes, text="Atraso inicial (s):").grid(
            row=0, column=0, sticky="w")
        self.atraso = tk.IntVar(value=5)
        ttk.Spinbox(opcoes, from_=1, to=60, textvariable=self.atraso, width=6).grid(
            row=0, column=1, padx=8, pady=2, sticky="w"
        )

        ttk.Label(opcoes, text="Velocidade (caracteres/s):").grid(row=1,
                                                                  column=0, sticky="w")
        self.velocidade = tk.DoubleVar(value=12)
        ttk.Spinbox(
            opcoes, from_=1, to=100, increment=1, textvariable=self.velocidade, width=6
        ).grid(row=1, column=1, padx=8, pady=2, sticky="w")

        self.variacao = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            opcoes, text="Variar o ritmo (mais natural)", variable=self.variacao
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=2)

        botoes = ttk.Frame(frame)
        botoes.pack(fill="x", pady=10)
        self.btn_iniciar = ttk.Button(
            botoes, text="Iniciar", command=self.iniciar)
        self.btn_iniciar.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.btn_parar = ttk.Button(
            botoes, text="Parar (ESC)", command=self.parar, state="disabled"
        )
        self.btn_parar.pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.status = ttk.Label(frame, text="Pronto.")
        self.status.pack(anchor="w")
        self.progresso = ttk.Progressbar(frame, mode="determinate")
        self.progresso.pack(fill="x", pady=(4, 0))

        # Atalho global: ESC interrompe mesmo com outra janela em foco
        Listener(on_press=self._tecla_global, daemon=True).start()

    # ---------- controle ----------
    def _tecla_global(self, tecla):
        if tecla == Key.esc and self.digitando:
            self.parar()

    def iniciar(self):
        conteudo = self.texto.get("1.0", "end-1c")
        if not conteudo.strip() or self.digitando:
            self.status.config(text="Cole algum texto primeiro.")
            return
        self.parar_evento.clear()
        self.digitando = True
        self.btn_iniciar.config(state="disabled")
        self.btn_parar.config(state="normal")
        threading.Thread(target=self._executar, args=(
            conteudo,), daemon=True).start()

    def parar(self):
        self.parar_evento.set()

    # ---------- execução (thread) ----------
    def _ui(self, fn):
        self.root.after(0, fn)

    def _executar(self, conteudo):
        # Contagem regressiva para você clicar no campo do site
        for restante in range(int(self.atraso.get()), 0, -1):
            if self.parar_evento.is_set():
                return self._finalizar("Cancelado.")
            self._ui(lambda r=restante: self.status.config(
                text=f"Clique no campo do site... começando em {r}s"))
            time.sleep(1)

        total = len(conteudo)
        self._ui(lambda: self.progresso.config(maximum=total, value=0))
        intervalo = 1.0 / max(float(self.velocidade.get()), 1)

        for i, caractere in enumerate(conteudo, start=1):
            if self.parar_evento.is_set():
                return self._finalizar(f"Interrompido em {i - 1}/{total} caracteres.")

            if caractere == "\n":
                teclado.press(Key.enter)
                teclado.release(Key.enter)
            else:
                teclado.type(caractere)  # funciona com acentos e ç

            espera = intervalo
            if self.variacao.get():
                espera *= random.uniform(0.6, 1.5)
            time.sleep(espera)

            if i % 5 == 0 or i == total:
                self._ui(lambda i=i: (
                    self.progresso.config(value=i),
                    self.status.config(text=f"Digitando... {i}/{total}"),
                ))

        self._finalizar("Concluído!")

    def _finalizar(self, mensagem):
        def atualizar():
            self.digitando = False
            self.btn_iniciar.config(state="normal")
            self.btn_parar.config(state="disabled")
            self.status.config(text=mensagem)
        self._ui(atualizar)


if __name__ == "__main__":
    root = tk.Tk()
    AutoDigitador(root)
    root.mainloop()
