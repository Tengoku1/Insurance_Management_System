#Database.py
import sqlite3
import pandas as pd
from datetime import date, datetime
from DB_clean import data_cleaning
#Consts for clarity later
cols = (
    "First", "M", "Last", "Address", "City", "State", "zip",
    "Eff_Date", "Exp_Date", "LOB", "Six_months", "Twelve_months",
    "Policy_number", "Company", "Comments"
)
col_lists = ", ".join(cols)
placeholder = ", ".join(["?"] * len(cols))

class data_base:
    def __init__(self, db_name="insurance_Data.db"):
        self.db_name = db_name
        self.create_table()
    #Creating the table using the ardiuous labeling system from before
    def create_table(self):
        conn = self.connect_helper()
        try:
            with conn:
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
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        remind_date TEXT NOT NULL,
                        title TEXT NOT NULL,
                        comments TEXT,
                        client_name TEXT,
                        done INTEGER DEFAULT 0
                    )
                """)
        finally:
            conn.close()
    #Helper function to reduce code load on eyes
    def connect_helper(self):
        return sqlite3.connect(self.db_name, timeout=10)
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
            return cursor.lastrowid
        finally:
            conn.close()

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
        if col_name not in cols:
            raise ValueError(f'Invalid column name: {col_name}')
        conn = self.connect_helper()
        try:
            with conn:
                conn.execute(f'UPDATE clients SET "{col_name}" = ? WHERE rowid = ?',
                            (new_val, int(row_id)))
        finally:
            conn.close()
    
    def import_xlsx(self, file_path):
        df = pd.read_excel(file_path, dtype=str).iloc[:, :15]
        clean_df = data_cleaning.clean(df, cols)
        conn = self.connect_helper()
        try:
            with conn:
                for row in clean_df.itertuples(index=False):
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
                query = (f"SELECT {col_lists} FROM clients")
                df = pd.read_sql(query, conn)
                df.to_excel(db_export, index=False)
        finally:
            conn.close()   

    #Search client by name
    def search_name(self, first_n="", last_n=""):
            conn = self.connect_helper()
            try:
                cursor = conn.cursor()
                if (first_n != "" and last_n != ""):
                    query = (
                    f"SELECT rowid, {col_lists} FROM clients WHERE First LIKE ? AND Last LIKE ?"
                    )
                    cursor.execute(query, (f"%{first_n}%", f"%{last_n}%"))
                
                elif (first_n != ""):
                    query = (
                    f"SELECT rowid, {col_lists} FROM clients WHERE First LIKE ?"
                    )
                    cursor.execute(query, (f"%{first_n}%",))

                elif(last_n != ""):
                    query = (
                    f"SELECT rowid, {col_lists} FROM clients WHERE Last LIKE ?"
                    )
                    cursor.execute(query, (f"%{last_n}%",))
                else:
                    query = (
                    f"SELECT rowid, {col_lists} FROM clients")
                    cursor.execute(query)
                return cursor.fetchall()
            finally:
                conn.close()

    def add_reminder(self, remind_date, title, comments, client_name=None):
        conn = self.connect_helper()
        try:
            with conn:
                cursor = conn.cursor()
                query = (
                        """
                        INSERT INTO reminders (remind_date, title, comments, client_name)
                        VALUES (?, ?, ?, ?)
                        """
                    )
                cursor.execute(query, (remind_date, title, comments, client_name))
        finally:
            conn.close()

    def get_reminder(self):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT DISTINCT remind_date FROM reminders WHERE done = 0"
            )
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_reminder_for_date(self, reminder_date):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            query = """
                SELECT id, remind_date, title, comments, client_name, done
                FROM reminders
                WHERE remind_date = ?
                ORDER BY done ASC, id ASC
            """
            cursor.execute(query, (reminder_date,))
            return cursor.fetchall()
        finally:
            conn.close()

    def set_reminder_done(self, reminder_id, done):
        conn = self.connect_helper()
        try:
            with conn:
                conn.execute(
                    "UPDATE reminders SET done = ? WHERE id = ?",
                    (done, int(reminder_id))
                )
        finally:
            conn.close()

    def delete_reminder(self, reminder_id):
        conn = self.connect_helper()
        try:
            with conn:
                conn.execute(
                    "DELETE FROM reminders WHERE id = ?",
                    (int(reminder_id),)
                )
        finally:
            conn.close()

    def get_due_reminders(self, today_date):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            query = """
                SELECT id, remind_date, title, comments, client_name
                FROM reminders
                WHERE remind_date <= ? AND done = 0
                ORDER BY remind_date ASC
            """
            cursor.execute(query, (today_date,))
            return cursor.fetchall()
        finally:
            conn.close()
            
    @staticmethod
    def _parse_date(val):
        if not val:
            return None
        text = str(val).strip().replace("T", " ").split(" ")[0]
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d", "%m/%d/%y"):
            try:
                return datetime.strptime(text, fmt).date()
            except ValueError:
                continue
        return None

    @staticmethod
    def _parse_money(val):
        if val is None:
            return 0.0
        if isinstance(val, (int, float)):
            return float(val) if val > 0 else 0.0
        cleaned = str(val).replace("$", "").replace(",", "").strip()
        if not cleaned:
            return 0.0
        try:
            num = float(cleaned)
            return num if num > 0 else 0.0
        except ValueError:
            return 0.0

    def get_annual_income_stats(self, as_of_date=None):
        if isinstance(as_of_date, datetime):
            today = as_of_date.date()
        elif isinstance(as_of_date, date):
            today = as_of_date
        elif isinstance(as_of_date, str):
            today = self._parse_date(as_of_date) or date.today()
        else:
            today = date.today()

        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT Eff_Date, Exp_Date, Six_months, Twelve_months FROM clients"
            )
            rows = cursor.fetchall()
        finally:
            conn.close()

        total_annual = 0.0
        twelve_total = 0.0
        six_annualized_total = 0.0
        active_count = 0
        twelve_count = 0
        six_count = 0
        skipped_dates = 0

        for eff_raw, exp_raw, six_raw, twelve_raw in rows:
            eff = self._parse_date(eff_raw)
            exp = self._parse_date(exp_raw)
            if not eff or not exp:
                skipped_dates += 1
                continue

            if eff <= today <= exp:
                active_count += 1
                twelve_val = self._parse_money(twelve_raw)
                six_val = self._parse_money(six_raw)

                if twelve_val > 0:
                    twelve_total += twelve_val
                    total_annual += twelve_val
                    twelve_count += 1
                elif six_val > 0:
                    annualized = six_val * 2
                    six_annualized_total += annualized
                    total_annual += annualized
                    six_count += 1

        return {
            "as_of": today.strftime("%Y-%m-%d"),
            "total_annual": total_annual,
            "twelve_total": twelve_total,
            "six_annualized_total": six_annualized_total,
            "active_count": active_count,
            "twelve_count": twelve_count,
            "six_count": six_count,
            "skipped_dates": skipped_dates,
        }

    def get_clients_with_reminders(self, open_only=False):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            having = (
                "HAVING SUM(CASE WHEN COALESCE(done, 0) = 0 THEN 1 ELSE 0 END) > 0"
                if open_only
                else ""
            )
            cursor.execute(f"""
                SELECT
                    TRIM(client_name) AS name,
                    COUNT(*) AS total_count,
                    SUM(CASE WHEN COALESCE(done, 0) = 0 THEN 1 ELSE 0 END) AS open_count
                FROM reminders
                WHERE client_name IS NOT NULL AND TRIM(client_name) != ''
                GROUP BY LOWER(TRIM(client_name))
                {having}
                ORDER BY LOWER(TRIM(client_name)) ASC
            """)
            return cursor.fetchall()
        finally:
            conn.close()

    def get_client_reminders(self, name_filter="", open_only=False):
        conn = self.connect_helper()
        try:
            cursor = conn.cursor()
            conditions = ["client_name IS NOT NULL", "TRIM(client_name) != ''"]
            params = []

            if name_filter.strip():
                conditions.append("TRIM(client_name) LIKE ?")
                params.append(f"%{name_filter.strip()}%")
            if open_only:
                conditions.append("COALESCE(done, 0) = 0")

            where_clause = " AND ".join(conditions)
            cursor.execute(f"""
                SELECT id, client_name, remind_date, title, comments, done
                FROM reminders
                WHERE {where_clause}
                ORDER BY COALESCE(done, 0) ASC, remind_date ASC, id ASC
            """, tuple(params))
            return cursor.fetchall()
        finally:
            conn.close()