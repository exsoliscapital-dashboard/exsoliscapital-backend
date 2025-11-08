import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("📈 TREND FOLLOWING STRATEGIE")
print("============================")

class TrendFollower:
    def __init__(self):
        self.initial_capital = 1000
        self.trade_amount = 10
        self.leverage = 3
        self.stop_loss = 0.02
        self.take_profit = 0.04
        self.commission = 0.001
        
    def fetch_data(self, symbol='BTCUSDT', interval='15m'):
        try:
            url = "https://api.binance.com/api/v3/klines"
            params = {'symbol': symbol, 'interval': interval, 'limit': 1000}
            response = requests.get(url, params=params)
            data = response.json()
            
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades', 'ignore'
            ])
            
            for col in ['open', 'high', 'low', 'close']:
                df[col] = df[col].astype(float)
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            return df
            
        except Exception as e:
            print(f"❌ Fout: {e}")
            return None
    
    def calculate_trend_indicators(self, df):
        """EMA voor trend detection"""
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()
        
        # Trend direction
        df['trend'] = np.where(df['ema_20'] > df['ema_50'], 'UP', 'DOWN')
        
        return df
    
    def trend_following_strategy(self, df, i):
        """Eenvoudige trend following"""
        if i < 50:
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # Trend following logic
        if current['trend'] == 'UP' and prev['trend'] == 'UP':
            return "LONG"
        elif current['trend'] == 'DOWN' and prev['trend'] == 'DOWN':
            return "SHORT"
        
        return "HOLD"
    
    def run_trend_backtest(self, symbol='BTCUSDT', days=30):
        print(f"🎯 Trend following backtest voor {symbol}")
        
        df = self.fetch_data(symbol, '15m')
        if df is None:
            return None
        
        df = self.calculate_trend_indicators(df)
        
        capital = self.initial_capital
        position = None
        entry_price = 0
        trades = []
        
        for i in range(len(df)):
            current_price = df.iloc[i]['close']
            
            # Exit logic
            if position == "LONG":
                if current_price <= entry_price * (1 - self.stop_loss):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'STOP_LOSS'})
                    position = None
                elif current_price >= entry_price * (1 + self.take_profit):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'TAKE_PROFIT'})
                    position = None
            
            elif position == "SHORT":
                if current_price >= entry_price * (1 + self.stop_loss):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'STOP_LOSS'})
                    position = None
                elif current_price <= entry_price * (1 - self.take_profit):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'TAKE_PROFIT'})
                    position = None
            
            # Entry logic
            if position is None:
                signal = self.trend_following_strategy(df, i)
                if signal == "LONG":
                    position = "LONG"
                    entry_price = current_price
                elif signal == "SHORT":
                    position = "SHORT" 
                    entry_price = current_price
        
        # Results
        if trades:
            winning_trades = [t for t in trades if t['pnl'] > 0]
            win_rate = len(winning_trades) / len(trades)
            total_profit = capital - self.initial_capital
            
            print(f"📊 RESULTATEN:")
            print(f"   Trades: {len(trades)}")
            print(f"   Win Rate: {win_rate:.1%}")
            print(f"   Winst: €{total_profit:.2f}")
            
            return {
                'trades': len(trades),
                'win_rate': win_rate,
                'profit': total_profit
            }
        else:
            print("❌ Geen trades")
            return None

# RUN TREND FOLLOWING
print("🚀 START TREND FOLLOWING BACKTEST")
tester = TrendFollower()
result = tester.run_trend_backtest()

if result and result['win_rate'] > 0.5:
    print("✅ Trend following werkt!")
else:
    print("❌ Probeer een andere strategie")
