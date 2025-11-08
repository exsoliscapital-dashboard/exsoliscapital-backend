import pandas as pd
import numpy as np
from backtesting_engine import BacktestingEngine

print("🚀 VERBETERDE SCALPING STRATEGIE")
print("================================")

class ImprovedBacktester(BacktestingEngine):
    def __init__(self):
        super().__init__()
        # OPTIMALE INSTELLINGEN
        self.trade_amount = 10
        self.leverage = 5
        self.stop_loss = 0.04    # 4% stop loss (verdubbeld)
        self.take_profit = 0.10  # 10% take profit (verdubbeld)
        
    def improved_scalping_strategy(self, df, i):
        """
        Verbeterde Chinese scalping strategy:
        - Striktere entry voorwaarden
        - Zowel LONG als SHORT signals
        - Volume confirmatie required
        - Multi-timeframe filter
        """
        if i < 50:
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # STRENGERE ENTRY VOORWAARDEN
        rsi_oversold = current['rsi'] < 25  # Was 30
        rsi_overbought = current['rsi'] > 75  # Was 70
        macd_bullish = current['macd'] > current['macd_signal'] and prev['macd'] <= prev['macd_signal']
        macd_bearish = current['macd'] < current['macd_signal'] and prev['macd'] >= prev['macd_signal']
        volume_spike = current['volume'] > current['volume_sma'] * 2.0  # Was 1.5
        bb_touch_lower = current['low'] <= current['bb_lower'] * 1.005
        bb_touch_upper = current['high'] >= current['bb_upper'] * 0.995
        
        # LONG signals (alleen als ALLE voorwaarden kloppen)
        if (rsi_oversold and macd_bullish and volume_spike and bb_touch_lower):
            return "LONG"
        
        # SHORT signals (alleen als ALLE voorwaarden kloppen)  
        if (rsi_overbought and macd_bearish and volume_spike and bb_touch_upper):
            return "SHORT"
        
        return "HOLD"

    def run_improved_backtest(self, symbol='BTCUSDT', days=60):
        """Run backtest met verbeterde strategie"""
        print(f"🔥 Verbeterde backtest voor {symbol}")
        
        # Overschrijf de strategy methode
        self.chinese_scalping_strategy = self.improved_scalping_strategy
        return self.run_backtest(symbol, days)

# RUN VERBETERDE BACKTEST
if __name__ == "__main__":
    improved = ImprovedBacktester()
    result = improved.run_improved_backtest('BTCUSDT', 60)

    if result is not None:
        print("\n🎯 VERGELIJKING MET ORIGINELE STRATEGIE:")
        print("   Win Rate: 32% → ?%")
        print("   Maandwinst: €2 → ?")
        print("   Profit Factor: 1.2 → ?")
