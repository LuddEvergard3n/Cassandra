import tkinter as tk
from ui.main_window import MainWindow
from ui.styles import apply_root_style


class CassandraApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cassandra")
        self.root.geometry("640x420")
        apply_root_style(self.root)
        self.main_window = MainWindow(self.root)

    def run(self):
        self.root.mainloop()
