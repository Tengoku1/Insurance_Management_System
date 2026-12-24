#Database.py
import sqlite3
import pandas as pd
#Consts for clarity later
cols = ("First, M, Last, Address, " \
    "City, State, zip, Eff_Date, Exp_Date, " \
    "LOB, Six_months, Twelve_months, Policy_number, " \
    "Company, Comments")
col_lists = ", ".join(cols)
placeholder = ", ".join(["?"] * len(cols))

class data_base:
    def __init__(self, db_name="insurance_Data.db"):
        self.db_name = db_name
        self.create_table()
    #Creating the table using the ardiuous labeling system from before
    def create_table(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    First TEXT,
                    M TEXT,
                    Last TEXT,
                    Address TEXT,
                    City TEXT,
                    State TEXT,
                    zip TEXT,
                    Eff_Date TEXT,
                    Exp_Date TEXT,
                    LOB TEXT,
                    Six_months INTEGER,
                    Twelve_months INTEGER,
                    Policy_number TEXT,
                    Company TEXT,
                    Comments TEXT
                )
            """)
            conn.commit()
    #Helper function to reduce code load on eyes
    def connect_helper(self):
        return sqlite3.connect(self.db_name, timeout=5)
    #Get all function as a SQL helper for view_data
    def get_all_clients(self):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            cursor.execute(
                f'SELECT rowid, {col_lists} FROM clients ORDER BY First COLLATE NOCASE ASC'
            )
            return cursor.fetchall()
        finally:
            conn.close()
    def add_clients(self, client):
        conn = self.connect_helper()
        try:
            with conn:
                cursor = conn.execute(
                    f'INSERT INTO clients ({col_lists}) VALUES ({placeholder})',
                    client
                )
            return cursor.lastrowid()
        finally:
            cursor.close()

    def delete_rows(self, rowids):
        conn = self.connect_helper()
        try:
            with conn:
                conn.executemany('DELETE FROM clients WHERE rowid = ?', 
                [(int(r),) for r in rowids]
                )
        finally:
            conn.close()


    def update_cell(self, row_id, col_name, new_val):
        if col_name not in col_lists:
            return ValueError(f'Invalid column name: {col_name}')
        conn = self.connect_helper()
        try:
            with conn:
                conn.execute(f'UPDATE clients SET "{col_name}" = ? WHERE row_id = ?',
                            (new_val, int(row_id)))
        finally:
            conn.close()
    
    def import_xlsx(self, file_path):
        df = pd.read_excel(file_path).iloc[:, :15]
        conn = self.connect_helper()
        try:
            with conn:
                for row in df.itertuples(index=False):
                    vals = list(row)
                    conn.execute(f"INSERT INTO clients ({col_lists}) VALUES ({placeholder})", 
                                vals)
        finally:
            conn.close()

    #Export the xlsx file out to hard drive
    def export_xlsx(self, db_export="exported_clients_list.xlsx"):
        conn = self.connect_helper()
        try:
            with conn:
                query = "SELECT * FROM clients"
                df = pd.read_sql(query, conn)
                df.to_excel(db_export, index=False)
        finally:
            conn.close()   

    #Search client by name
    def search_name(self, first_n="", last_n=""):
            conn = self.connect_helper()
            try:
                with conn:
                    cursor = conn.cursor()
                    if (first_n != "" and last_n != ""):
                        query = (
                        "SELECT rowid, First, M, Last, Address, City, State, zip, Eff_Date,"
                        " Exp_Date, LOB, Six_months, Twelve_months, Policy_number, Company,"
                        " Comments FROM clients WHERE First LIKE ? AND Last LIKE ?"
                        )
                        cursor.execute(query, (f"%{first_n}%", f"%{last_n}%"))
                    
                    elif (first_n != ""):
                        query = (
                        "SELECT rowid, First, M, Last, Address, City, State, zip, Eff_Date,"
                        " Exp_Date, LOB, Six_months, Twelve_months, Policy_number, Company,"
                        " Comments FROM clients WHERE First LIKE ?"
                        )
                        cursor.execute(query, (f"%{first_n}%",))

                    elif(last_n != ""):
                        query = (
                        "SELECT rowid, First, M, Last, Address, City, State, zip, Eff_Date,"
                        " Exp_Date, LOB, Six_months, Twelve_months, Policy_number, Company,"
                        " Comments FROM clients WHERE Last LIKE ?"
                        )
                        cursor.execute(query, (f"%{last_n}%",))
                    else:
                        query = (
                        "SELECT rowid, First, M, Last, Address, City, State, zip, Eff_Date,"
                        " Exp_Date, LOB, Six_months, Twelve_months, Policy_number, Company,"
                        " Comments FROM clients"
                                        )
                        cursor.execute(query)
                    return cursor.fetchall()
            finally:
                conn.close()