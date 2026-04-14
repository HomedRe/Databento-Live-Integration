import os
import databento as db
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv

# LOAD API KEY
load_dotenv()
API_KEY = os.getenv("DATABENTO_API_KEY")
# CHECK API KEY
if not API_KEY:
    raise ValueError("Missing API key")

# CONNECT LIVE FEED
client = db.Live(API_KEY)

# CME NASDAQ futures feed
stream = client.subscribe(
    dataset="GLBX.MDP3",     # CME market data feed
    schema="trades",
    symbols=["NQ"]
)

# STORAGE FOR CANDLES
df = pd.DataFrame(columns=["price", "size", "time"])

plt.ion()  # interactive mode ON
fig, ax = plt.subplots()

print("Streaming NQ futures...")

# REAL-TIME LOOP
for record in stream:

    # Append new trade
    df.loc[len(df)] = [record.price, record.size, record.ts_event]

    # Convert time
    temp = df.copy()
    temp["time"] = pd.to_datetime(temp["time"])

    # RESAMPLE INTO 5-MIN CANDLES
    ohlc = temp.set_index("time").resample("5min").agg({
        "price": ["first", "max", "min", "last"],
        "size": "sum"
    }).dropna()

    ohlc.columns = ["open", "high", "low", "close", "volume"]

    # PLOT UPDATE
    ax.clear()

    ax.plot(ohlc.index, ohlc["close"], label="NQ 5m Close")
    ax.set_title("NASDAQ Futures (NQ) - 5 Minute Live Chart")
    ax.set_xlabel("Time")
    ax.set_ylabel("Price")
    ax.legend()
    plt.xticks(rotation=45)

    plt.pause(0.01)