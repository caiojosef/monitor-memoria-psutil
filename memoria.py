import psutil
import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk

ARQUIVO = "memoria.json"
GB = 1024 ** 3


def coletar_dados():
    memory = psutil.virtual_memory()

    total = round(memory.total / GB, 2)
    disponivel = round(memory.available / GB, 2)
    usado = round(memory.used / GB, 2)
    percentual = memory.percent

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_gb": total,
        "disponivel_gb": disponivel,
        "usado_gb": usado,
        "percentual": percentual
    }


def carregar_historico():
    if not os.path.exists(ARQUIVO):
        return []
    try:
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []


def salvar_historico(historico):
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(historico, f, ensure_ascii=False, indent=2)


class MonitorMemoriaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Monitor de Memória (psutil + Tkinter)")
        self.root.geometry("800x600")
        self.root.resizable(False, False)

        # carrega histórico ANTES de montar a interface
        self.historico = carregar_historico()

        # ----- VARIÁVEIS VISUAIS -----
        self.var_total = tk.StringVar(value="–")
        self.var_disp = tk.StringVar(value="–")
        self.var_usado = tk.StringVar(value="–")
        self.var_percent = tk.StringVar(value="–")
        self.var_timestamp = tk.StringVar(value="Última medição: –")
        self.var_barra = tk.DoubleVar(value=0.0)

        self._montar_interface()

        # se tiver algo no histórico, mostra a última medição
        if self.historico:
            self._atualizar_interface(self.historico[-1])

    def _montar_interface(self):
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Monitor de Consumo de Memória",
                  font=("Segoe UI", 12, "bold")).pack(pady=(0, 8))

        ttk.Label(frame, text="Dados coletados com psutil e salvos em memoria.json",
                  font=("Segoe UI", 9)).pack(pady=(0, 10))

        grid = ttk.Frame(frame)
        grid.pack(fill="x", pady=4)

        ttk.Label(grid, text="Memória total (GB):").grid(row=0, column=0, sticky="w")
        ttk.Label(grid, textvariable=self.var_total).grid(row=0, column=1, sticky="e")

        ttk.Label(grid, text="Disponível (GB):").grid(row=1, column=0, sticky="w")
        ttk.Label(grid, textvariable=self.var_disp).grid(row=1, column=1, sticky="e")

        ttk.Label(grid, text="Usada (GB):").grid(row=2, column=0, sticky="w")
        ttk.Label(grid, textvariable=self.var_usado).grid(row=2, column=1, sticky="e")

        ttk.Label(grid, text="Uso de memória (%):").grid(row=3, column=0, sticky="w")
        ttk.Label(grid, textvariable=self.var_percent).grid(row=3, column=1, sticky="e")

        # Barra de progresso
        ttk.Label(frame, text="Barra de uso de memória:").pack(anchor="w", pady=(12, 2))
        barra = ttk.Progressbar(
            frame,
            variable=self.var_barra,
            maximum=100,
            length=360
        )
        barra.pack(pady=(0, 4))

        ttk.Label(frame, textvariable=self.var_timestamp,
                  font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 8))

        # Botão "Verificar agora"
        btn = ttk.Button(frame, text="Verificar agora", command=self.verificar_agora)
        btn.pack(pady=8)

        ttk.Label(frame, text="Últimas medições:").pack(anchor="w", pady=(10, 2))
        self.lista = tk.Listbox(frame, height=5)
        self.lista.pack(fill="both", expand=True)

        # agora já existe self.historico, então pode montar a lista
        self._atualizar_lista()

    def _atualizar_interface(self, medicao):
        self.var_total.set(f"{medicao['total_gb']} GB")
        self.var_disp.set(f"{medicao['disponivel_gb']} GB")
        self.var_usado.set(f"{medicao['usado_gb']} GB")
        self.var_percent.set(f"{medicao['percentual']} %")
        self.var_barra.set(medicao["percentual"])
        self.var_timestamp.set(f"Última medição: {medicao['timestamp']}")

    def _atualizar_lista(self):
        self.lista.delete(0, tk.END)
        if not self.historico:
            return
        for item in reversed(self.historico[-10:]):
            linha = (f"{item['timestamp']}  |  "
                     f"{item['percentual']}%  "
                     f"({item['usado_gb']} / {item['total_gb']} GB)")
            self.lista.insert(tk.END, linha)

    def verificar_agora(self):
        medicao = coletar_dados()
        self.historico.append(medicao)
        salvar_historico(self.historico)
        self._atualizar_interface(medicao)
        self._atualizar_lista()


if __name__ == "__main__":
    root = tk.Tk()
    app = MonitorMemoriaApp(root)
    root.mainloop()
