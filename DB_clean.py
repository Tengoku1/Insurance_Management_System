#DB_clean.py 
import pandas as pd

class data_cleaning():
    @staticmethod
    def clean(df, cols):
        if df.shape[1] < len(cols):
            raise ValueError(f"Expected {len(cols)} columns, got {df.shape[1]}")
        #Makes sure up to the 15 columns, replaces past names with ones necessary to run program
        df = df.iloc[:, :len(cols)].copy()
        df.columns = cols
        #Removing White spaces and extras from strings
        for col in cols:
            t = df[col].astype("string").str.strip()
            is_blank = t.str.lower().isin(["", "<na>", "none", "nan"]).fillna(False)
            df[col] = t.mask(is_blank)
        #Drop empty rows
        df = df.dropna(how="all", subset=["First", "M", "Last"])
        #Standardize State to uppercase
        df["State"] = df["State"].str.upper()
        #Converting ZIP codes witout trailing 0s
        df["zip"] = df["zip"].str.replace(r'\.0$', '', regex=True)
        #Normalize Dates to Year-Month-Day structure
        for date_col in ("Eff_Date", "Exp_Date"):
            parsed = pd.to_datetime(df[date_col], errors="coerce")
            df[date_col] = parsed.dt.strftime("%Y-%m-%d").where(parsed.notna(), df[date_col])
        #Changes 6-month and 12-month to integers 
        for m in ("Six_months", "Twelve_months"):
            cleaned = df[m].str.replace(r"[$,\s]", "", regex=True)
            nums = pd.to_numeric(cleaned, errors="coerce")
            df[m] = nums.mask((nums == 0).fillna(False))
        #Last minute fixes
        df = df.drop_duplicates()
        return df.astype(object).where(pd.notna(df), None)
