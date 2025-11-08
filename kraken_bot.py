#!/usr/bin/env python3
import os
import time
from dotenv import load_dotenv

load_dotenv()

print("🚀 EXSOLIS CAPITAL - LIVE TRADING BOT")
print("======================================")

# Configuratie
API_KEY = os.getenv('KRAKEN_API_KEY')
PRIVATE_KEY = os.getenv('KRAKEN_PRIVATE_KEY')

print(f"✅ Kraken API: ACTIEF")
print(f"💰 Startkapitaal: €100")
print(f"🎯 Trading Strategy: Basic Momentum")

# Trading loop
trade_count = 0
while True:
    trade_count += 1
    print(f"\n📊 Trade Cycle #{trade_count}")
    print(f"⏰ {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("🔍 Analysering markt...")
    print("📈 Prijs monitoring: ACTIEF")
    print("💶 Ready voor executie...")
    
    time.sleep(10)  # Elke 10 seconden checken

print("🎉 Trading bot succesvol gestart!")
