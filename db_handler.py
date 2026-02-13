import sqlite3
import pandas as pd
from datetime import date, timedelta, datetime
import random

DB_NAME = "fitness_log.db"

class FitnessAnalyticsDB:
    def __init__(self):
        self.init_db()

    def init_db(self):
        """Initializes the database table."""
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS fitness_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                activity_type TEXT,
                duration INTEGER,
                calories INTEGER,
                notes TEXT
            )
        ''')
        conn.commit()
        conn.close()

    def add_workout(self, date_val, activity, duration, calories, notes):
        """Saves a workout entry."""
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('INSERT INTO fitness_data (date, activity_type, duration, calories, notes) VALUES (?,?,?,?,?)', 
                  (date_val, activity, duration, calories, notes))
        conn.commit()
        conn.close()

    def fetch_all_data(self):
        """Returns data as a Pandas DataFrame with datetime conversion."""
        conn = sqlite3.connect(DB_NAME)
        try:
            df = pd.read_sql_query("SELECT * FROM fitness_data", conn)
            df['date'] = pd.to_datetime(df['date'])
            df = df.sort_values(by='date', ascending=False)
        except Exception:
            # Return empty dataframe structure if table is empty/error
            df = pd.DataFrame(columns=['id', 'date', 'activity_type', 'duration', 'calories', 'notes'])
        conn.close()
        return df

    def delete_workout(self, row_id):
        """Deletes a row by ID."""
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM fitness_data WHERE id=?", (row_id,))
        conn.commit()
        conn.close()

    def calculate_streak(self, df):
        """Calculates consecutive days of logging."""
        if df.empty:
            return 0
        
        # unique dates sorted newest to oldest
        unique_dates = sorted(df['date'].dt.date.unique(), reverse=True)
        today = date.today()
        
        if not unique_dates:
            return 0

        # Check if the streak is active (activity today or yesterday)
        if unique_dates[0] < today - timedelta(days=1):
            return 0
        
        streak = 1
        for i in range(len(unique_dates) - 1):
            if unique_dates[i] - unique_dates[i+1] == timedelta(days=1):
                streak += 1
            else:
                break
        return streak

    def get_weekly_progress(self, df):
        """Calculates calories burned in the current week vs a target."""
        if df.empty:
            return 0, 0.0
        
        # Logic: Filter for current week (Mon-Sun)
        today = pd.Timestamp.now().normalize()
        start_week = today - pd.Timedelta(days=today.dayofweek)
        end_week = start_week + pd.Timedelta(days=6)
        
        mask = (df['date'] >= start_week) & (df['date'] <= end_week)
        weekly_cals = df.loc[mask, 'calories'].sum()
        
        target = 3000 # Hardcoded target
        progress = min(weekly_cals / target, 1.0)
        
        return weekly_cals, progress

    def get_activity_distribution(self, df):
        """Prepares data for donut charts."""
        if df.empty:
            return pd.DataFrame()
        return df.groupby('activity_type')['duration'].sum().reset_index()