import pandas as pd
import numpy as np
import requests
from realistic_scalper import RealisticScalper
import warnings
warnings.filterwarnings('ignore')

print("⚡ 1-MINUUT SCALPING TEST")
print("========================")

class FastScalper(RealisticScalper):
    def __init__(self):
        super().__init__()
        self.trade_amount = 5  # Kleinere inzet voor 1m trading
        self.leverage = 3      # Minder leverage voor 1m
        self.stop_loss = 0.015 # 1.5% stop loss
        self.take_profit = 0.03 # 3% take profit
    
    def fast_scalping_strategy(self, df, i):
        """Ultra korte termijn scalping voor 1m data"""
        if i < 20:
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # SIMPELE 1M STRATEGIE
        rsi_low = current['rsi'] < 40
        rsi_high = current['rsi'] > 60
        volume_ok = current['volume'] > current['volume_sma'] * 1.2
        macd_up = current['macd'] > current['macd_signal']
        macd_down = current['macd'] < current['macd_signal']
        
        # Eenvoudige voorwaarden
        if rsi_low and macd_up and volume_ok:
            return "LONG"
        elif rsi_high and macd_down and volume_ok:
            return "SHORT"
        
        return "HOLD"

# TEST 1-MINUUT SCALPING
print("🎯 Testen 1-minuut scalping op BTC...")

fast_tester = FastScalper()
fast_tester.realistic_strategy = fast_tester.fast_scalping_strategy

result = fast_tester.run_realistic_backtest('BTCUSDT', 7, '1m')  # 7 dagen 1m data

if result:
    print(f"\n📊 1-MINUUT RESULTATEN:")
    print(f"   Trades: {result['total_trades']}")
    print(f"   Win Rate: {result['win_rate']:.1%}")
    print(f"   Winst: €{result['total_profit']:.2f}")
    
    # Projecteer naar maand
    daily_trades = result['total_trades'] / 7
    daily_profit = result['total_profit'] / 7
    monthly_profit = daily_profit * 30
    
    print(f"\n📈 PROJECTIE NAAR MAAND:")
    print(f"   Dagelijkse trades: {daily_trades:.0f}")
    print(f"   Dagelijkse winst: €{daily_profit:.2f}")
    print(f"   Maandelijkse winst: €{monthly_profit:.2f}")
    
    if result['win_rate'] > 0.5:
        print("✅ 1-minuut scalping lijkt WINSTGEVEND!")
    else:
        print("❌ 1-minuut scalping heeft meer work nodig")
else:
    print("❌ Geen trades in 1-minuut test")
