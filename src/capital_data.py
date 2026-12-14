"""Free US Treasury official CSV and user-supplied return data."""
import io
from urllib.request import urlopen
import pandas as pd

def treasury_yields(year):
    if not isinstance(year,int) or not 1990<=year<=2100:
        raise ValueError("Invalid year")
    url=f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{year}/all?type=daily_treasury_yield_curve&field_tdr_date_value={year}&page&_format=csv"
    with urlopen(url,timeout=20) as response:
        return parse_treasury(response.read())

def parse_treasury(raw):
    df=pd.read_csv(io.BytesIO(raw))
    out=pd.DataFrame({"date":pd.to_datetime(df["Date"],errors="raise"),"risk_free":pd.to_numeric(df["10 Yr"],errors="coerce")/100})
    return out.dropna().sort_values("date").reset_index(drop=True)

def parse_returns(raw):
    df=pd.read_csv(io.BytesIO(raw))
    df=df[["date","market","stock"]].copy()
    df["date"]=pd.to_datetime(df.date,errors="raise")
    if df.date.duplicated().any():
        raise ValueError("Duplicate return dates")
    for k in ["market","stock"]:
        df[k]=pd.to_numeric(df[k],errors="raise")
        if (df[k]<-1).any():
            raise ValueError("Simple returns cannot be below -100%")
    return df.sort_values("date")
