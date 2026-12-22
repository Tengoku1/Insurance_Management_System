#main.py
import csv
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk, N,W,S,E, filedialog
import DB
import pandas as pd

class UserInterface: 

    def __init__(self, root):
        #Initialize consts. 
        self.root = root 
        self.root.title("Insurance Database Manager")
        self.root.geometry("1280x720")
        self.search_var = tk.StringVar()
        self.db_manager = DB.data_base()
        col = ("First", "M", "Last", "Address", "City", "State", "zip", "Eff_Date", "Exp_Date", 
               "LOB", "Six_months", "Twelve_months", "Policy_number", "Company", "Comments")
        self.tree = ttk.Treeview(root, columns=col, show="headings")

        self.tree.bind("<Double-1>", self.double_click_edit)
        #Creating UI for program
        mainframe = ttk.Frame(root, padding=(3, 3, 12, 12))
        mainframe.grid(column=0, row=0, sticky=(N, W, E, S)) #Main Grid

        ttk.Button(
            mainframe, text="Import Excel", command=self.import_xlsx
        ).grid(column=0, row=0, padx=5, pady=5, sticky=tk.W)

        ttk.Button(
            mainframe,
            text="Export Excel",
            command=self.db_manager.export_xlsx,
        ).grid(column=1, row=0, padx=5, pady=5, sticky=tk.W)

        ttk.Button(
            mainframe, text="View Database", command=self.view_data
        ).grid(column=2, row=0, padx=5, pady=5, sticky=tk.W)

        #Filtering Section of Program
        filtering_frame = ttk.Frame(mainframe, padding=5)
        filtering_frame.grid(column=0, row=3, columnspan=3, sticky=tk.W)

        ttk.Label(filtering_frame, text="First Name: ").pack(padx=3, side=tk.LEFT)
        self.first_n = tk.StringVar()
        ttk.Entry(filtering_frame, textvariable=self.first_n, width=12).pack(padx=3, side=tk.LEFT)

        ttk.Label(filtering_frame, text="Last Name: ").pack(padx=3, side=tk.LEFT)
        self.last_n = tk.StringVar()
        ttk.Entry(filtering_frame, textvariable=self.last_n, width=12).pack(padx=3, side=tk.LEFT)

        ttk.Button(
                    filtering_frame, text="Filter and View Data", command=self.filter_data
                ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
                    filtering_frame, text="Clear Filter", command=self.view_data
                ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
                            filtering_frame, text="Clear Filter", command=self.view_data
                        ).pack(side=tk.LEFT, padx=2)
        
        self.root.mainloop()

    #Imports the excel file, only excel no csv or any other type
    def import_xlsx(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")])
        if file_path:
            df_insurance = pd.read_excel(file_path)
            df_insurance = df_insurance.iloc[:, :15]
            for row in df_insurance.itertuples(index=False):
                self.db_manager.inject_xlsx(row)

    #View the database after being imput through the import_xlsx function
    def view_data(self):
        self.search_var.set("")
        for i in self.tree.get_children():
            self.tree.delete(i)

        col = ("First", "M", "Last", "Address", "City", "State", "zip", "Eff_Date", "Exp_Date", 
               "LOB", "Six_months", "Twelve_months", "Policy_number", "Company", "Comments")

        for c in col:
            self.tree.heading(c, text=c.title())
            self.tree.column(column=c,width=80)

        self.tree.grid(column=0, row=4, sticky="nsew")

        with sqlite3.connect(self.db_manager.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT rowid, First, M, Last, Address, City, State, zip, " 
            "Eff_Date, Exp_Date, LOB, Six_months, Twelve_months, Policy_number, " 
            "Company, Comments FROM clients")
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, iid=row[0], values=row[1:])

    #Filters the search by the first name and last name, or first or last. Priority is first and last, then checks first if no last name detected. vice versa. 
    def filter_data(self):
        first_val = self.first_n.get().strip()
        last_val = self.last_n.get().strip()

        for item in self.tree.get_children():
            self.tree.delete(item)

        results = self.db_manager.search_name(first_val, last_val)
        for row in results:
            self.tree.insert("", tk.END, values=row)
    #Double click function in data base editing
    def double_click_edit(self, event):        
        row_id = self.tree.identify_row(event.y)
        col_id = self.tree.identify_column(event.x)        
        if not row_id or not col_id or col_id == "#0":
            return
        #Dynamic access col vars 
        col_index = int(col_id.replace("#","")) - 1
        col_names = self.tree["column"][col_index]
        bbox = self.tree.bbox(row_id, col_id)
        if not bbox:
            return 
        x, y, width, height = bbox
        cur_val = self.tree.item(row_id, "values")[col_index]
        entry = tk.Entry(self.tree)
        entry.place(x=x, y=y, width=width, heght=height)
        entry.insert(0, cur_val)
        entry.select_range(0, tk.END)
        entry.focus()
        #Function seption; defines saving or not saving after double click to edit
        def save_or_nsave(event=None):
            new_val = entry.get()

            with sqlite3.connect(self.db_manager.db_name):
                cursor = conn.cursor()
                cursor.execute(
                    f'UPDATE clients SET "{col_names}" = ? WHERE row_id = ?',
                    (new_val, int(row_id))
                )
            vals = list(self.tree.item(row_id, "values"))
            vals[col_index] = new_val
            self.tree.item(row_id, values=vals)
            entry.destroy()
        #binding inputs to function
        entry.bind("<Return>", save_or_nsave)
        entry.bind("<Escape>", lambda e: entry.destroy())
        entry.bind("<FocusOut>", lambda e: entry.destroy())


if __name__ == "__main__":
  root = tk.Tk()
  app = UserInterface(root)
  root.mainloop()