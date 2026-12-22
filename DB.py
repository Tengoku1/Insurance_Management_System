#Database.py
import sqlite3
import pandas as pd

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
    #Injexting xlsx file into data base
    def inject_xlsx(self, rows):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            vals = list(rows)
            placehold = ",".join(["?"] * len(vals))
            col = "First, M, Last, Address, City, State, zip, Eff_Date, Exp_Date, LOB, Six_months, Twelve_months, Policy_number, Company, Comments"
            query = (f"INSERT INTO clients ({col}) VALUES ({placehold})")
            cursor.execute(query, vals)
    #Export the xlsx file out to hard drive
    def export_xlsx(self, db_export="exported_clients_list.xlsx"):
        with sqlite3.connect(self.db_name) as conn:
            query = "SELECT * FROM clients"
            df = pd.read_sql(query, conn)
        df.to_excel(db_export, index=False)
    #Search client by name
    def search_name(self, first_n="", last_n=""):
        with sqlite3.connect(self.db_name) as conn:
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
        

