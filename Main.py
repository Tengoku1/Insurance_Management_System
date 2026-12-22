#main.py
import csv
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk, N,W,S,E, filedialog, messagebox
import DB
import pandas as pd
import ttkbootstrap as tb
from ttkbootstrap.constants import *

class UserInterface: 

    def __init__(self, root):
        #Initialize consts. 
        self.root = root 
        self.root.title("Insurance Database Manager")
        self.root.geometry("1440x900")
        self.search_var = tk.StringVar()
        self.db_manager = DB.data_base()


        style = tb.Style()
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        #Creating UI for program
        mainframe = tb.Frame(root, padding=15)
        mainframe.grid(column=0, row=0, sticky="ew") #Main Grid

        #Action Section of Program
        action_frame = tb.Frame(mainframe)
        action_frame.pack(fill="x", pady=(0, 12))
        #Buttons for Actions
        tb.Button(
            mainframe, text="Import Excel", command=self.import_xlsx, bootstyle="success"
        ).pack(side=tk.LEFT, padx=(0, 8))

        tb.Button(
            mainframe,
            text="Export Excel",
            command=self.db_manager.export_xlsx, bootstyle="info-outline"
        ).pack(side=tk.LEFT, padx=(0, 8))

        tb.Button(
            mainframe, text="View Database", command=self.view_data, bootstyle="primary",
        ).pack(side=tk.LEFT)
        #Filter frame for data
        filter_frame = tb.LabelFrame(mainframe, text=" Search and Filter ", padding=10, bootstyle="secondary")
        filter_frame.pack(fill="x")

        tb.Label(filter_frame, text="First Name: ").pack(padx=5, side=tk.LEFT)
        self.first_n = tk.StringVar()
        tb.Entry(filter_frame, textvariable=self.first_n, width=16).pack(padx=(0, 15), side=tk.LEFT)

        tb.Label(filter_frame, text="Last Name: ").pack(padx=5, side=tk.LEFT)
        self.last_n = tk.StringVar()
        tb.Entry(filter_frame, textvariable=self.last_n, width=16).pack(padx=(0, 15), side=tk.LEFT)

        tb.Button(
                    filter_frame, text="Filter and View Data", command=self.filter_data, bootstyle="primary"
                ).pack(side=tk.RIGHT, padx=5)

        tb.Button(
                    filter_frame, text="Clear Filter", command=self.view_data, bootstyle="secondary-outline"
                ).pack(side=tk.RIGHT, padx=5)
        
        tb.Button(
                    filter_frame, text="Delete Rows", command=self.delete_rows, bootstyle="danger"
                ).pack(side=tk.RIGHT, padx=5)
        
        #Table data and sizing
        col = ("First", "M", "Last", "Address", "City", "State", "zip", "Eff_Date", "Exp_Date", 
               "LOB", "Six_months", "Twelve_months", "Policy_number", "Company", "Comments")
        self.tree = tb.Treeview(root, columns=col, show="headings")
        
        self.tree.bind("<Double-1>", self.double_click_edit)
        self.tree.bind("<Delete>", self.delete_rows)
        self.tree.bind("<BackSpace>", self.delete_rows)
        
      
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

        col_customs = {
            "First": 50,
            "M": 35,  
            "Address": 180, 
            "City": 45, 
            "State": 35, 
            "zip": 45,
            "Eff_Date": 110, 
            "Exp_Date": 110, 
            "Policy_number": 110,
            "Company": 110, 
            "Comments": 200
        }
        for c in col:
            self.tree.heading(c, text=c.title())
            self.tree.column(column=c, width=col_customs.get(c, 80), stretch=False)

        self.root.grid_rowconfigure(4, weight=1)
        self.root.grid_columnconfigure(6, weight=1)
        self.tree.grid(column=0, row=4, sticky="nsew", padx=10, pady=10, columnspan=10)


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
        entry.place(x=x, y=y, width=width, height=height)
        entry.insert(0, cur_val)
        entry.select_range(0, tk.END)
        entry.focus()
        #Function seption; defines saving or not saving after double click to edit
        def save_or_nsave(event=None):
            new_val = entry.get()

            with sqlite3.connect(self.db_manager.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    f'UPDATE clients SET "{col_names}" = ? WHERE rowid = ?',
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
    #Functionallity to delete rows based on need
    def delete_rows(self, event = None):
        selected = self.tree.selection()
        if not selected:
            return
        if not messagebox.askyesno("Confirm Deletion", f'Delete {len(selected)} selected row(s)?'):
            return
        conn = sqlite3.connect(self.db_manager.db_name)
        cursor = conn.cursor()
        for row_id in selected:
            cursor.execute('DELETE FROM clients WHERE rowid = ?', (int(row_id),))
            self.tree.delete(row_id)
        conn.commit()
        conn.close()

if __name__ == "__main__":
  root = tb.Window("tokyo-night-dark")
  app = UserInterface(root)
  root.mainloop()