#main.py
import csv
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk, N,W,S,E, filedialog
import DB
import pandas as pd

class UserInterface: 

    def __init__(self, root):
        self.root = root
        self.root.title("Insurance Database Manager")
        self.root.geometry("800x600")
        self.db_manager = DB.data_base()

        mainframe = ttk.Frame(root, padding=(3, 3, 12, 12))
        mainframe.grid(column=0, row=0, sticky=(N, W, E, S))

        # Place buttons side-by-side in the same row with some horizontal spacing (padx)
        ttk.Button(
            mainframe, text="Import Excel", command=self.import_xlsx
        ).grid(column=0, row=0, padx=5, pady=5, sticky=tk.W)

        ttk.Button(
            mainframe,
            text="Export Excel",
            command=self.db_manager.export_xlsx,
        ).grid(column=1, row=0, padx=5, pady=5, sticky=tk.W)

        self.root.mainloop()

    def import_xlsx(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")])
        if file_path:
            df_insurance = pd.read_excel(file_path)
            df_insurance = df_insurance.iloc[:, :15]
            for row in df_insurance.itertuples(index=False):
                self.db_manager.inject_xlsx(row)

        

if __name__ == "__main__":
  root = tk.Tk()
  app = UserInterface(root)
  root.mainloop()