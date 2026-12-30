import os
from dotenv import load_dotenv
import pandas as pd
import numpy as np
from datetime import datetime, date
import calendar
import math

load_dotenv()
SHEET_ID = os.getenv("SHEET_ID")
sheet_url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

def read_googleSheet(url: str) -> tuple[pd.DataFrame, str]:
    df = pd.read_csv(url, engine="python")

    first_date = df.iloc[0, 0]
    #print(f"First Date in Sheet: {first_date}, Type: {type(first_date)}")

    return df, first_date

def get_today() -> tuple[str, int, int, int]:
    today = datetime.today()

    day = today.day
    month = today.month
    year = today.year
    today = date.today().strftime("%d/%m/%Y")

    return today, day, month, year

# Based on today's date using date, month, year get the rows of this month and year from 1st till the current day
def get_month_data(df: pd.DataFrame, month: int, year: int) -> pd.DataFrame:
    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12")

    dates = pd.to_datetime(df['Date'], format='%d/%m/%Y', errors='coerce')

    return df[
        (dates.dt.month == month) &
        (dates.dt.year == year)
    ].copy().reset_index(drop=True)

def battery(value: float) -> str:
    if math.isnan(value):
        return "    "

    value = max(0, min(1, value))
    filled = round(value * 4)

    return "▰" * filled + "▱" * (4 - filled)

def day_label(day: int, day_to_highlight: int) -> str:
    if day == 0:  # monthcalendar uses 0 for days outside the month
        return ""

    if day == day_to_highlight:
        return f"({day})"

    return str(day)

def print_calender(day_to_highlight: int, month: int, year: int, battery: str):
    month_to_print = calendar.monthcalendar(year, month)

    title = f"{calendar.month_name[month]} {year}"
    print(f"{title:^49}")
    print()

    # Print weekdays
    print("".join(f"{day:^7}" for day in ["M", "T", "W", "T", "F", "S", "S"]))
    print()
    
    for week in month_to_print:

        # Print calendar dates
        print("".join(f"{day_label(day, day_to_highlight):^7}" for day in week))

        battery_row = []

        for day in week:
            if day == 0:
                battery_row.append("")
            else:
                battery_row.append(battery[day - 1])

        print("".join(f"{day:^7}" for day in battery_row))

# One battery string per day of the month, blank from today onwards
def get_batteries(df: pd.DataFrame, current_date: str, month: int, year: int) -> list[str]:
    df_month = get_month_data(df, month, year)
    current_date_index = df_month.index[df_month['Date'] == current_date][0]

    df_month.iloc[current_date_index:, -1] = np.nan
    df_month.iloc[:current_date_index, -1] = (df_month.iloc[:current_date_index, -1].str.replace('%', '', regex=False).astype(float) / 100)

    return [battery(done) for done in df_month['Done'].tolist()]

def get_current_completion(df: pd.DataFrame, day: int, month: int, year: int) -> float:
    df_month = get_month_data(df, month, year)
    df_through_yesterday = df_month.iloc[:day - 1]  # today isn't finished yet
    current_habit_days_counted = len(df_through_yesterday)
    total_percentage = pd.to_numeric(
        df_through_yesterday['Done'].astype(str).str.replace('%', '', regex=False),
        errors='coerce'
    ).sum()
    completion_percentage = (total_percentage / current_habit_days_counted) if current_habit_days_counted > 0 else 0
    return completion_percentage

def main():
    df, _ = read_googleSheet(sheet_url)
    current_date, current_day, current_month, current_year = get_today()
    #current_date, current_day, current_month, current_year = "10/01/2027", 10, 1, 2027

    battery_month = get_batteries(df, current_date, current_month, current_year)
    completion_percentage = get_current_completion(df, current_day, current_month, current_year)

    print_calender(current_day, current_month, current_year, battery_month)
    print(f"Current Completion: {completion_percentage:.0f}%")

if __name__ == "__main__":
    main() 