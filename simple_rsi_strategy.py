import pandas as pd
import numpy as np
import requests
import warnings
warnings.filterwarnings('ignore')

print("🔄 SIMPELE RSI MEAN REVERSION STRATEGIE")
print("======================================")

class SimpleRSIStrategy:
    def __init__(self):
        self.initial_capital = 1000
        self.trade_amount = 10
        self.leverage = 3
        self.stop_loss = 0.03
        self.take_profit = 0.06
        self.commission = 0.001
        
    def fetch_data(self, symbol='BTCUSDT', interval='15m'):
        """Haal data op"""
        try:
            url = "https://api.binance.com/api/v3/klines"
            params = {'symbol': symbol, 'interval': interval, 'limit': 500}
            response = requests.get(url, params=params)
            data = response.json()
            
            df = pd.DataFrame(data)
            df = df.iloc[:, :6]
            df.columns = ['open_time', 'open', 'high', 'low', 'close', 'volume']
            
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            return df
            
        except Exception as e:
            print(f"❌ Fout: {e}")
            return None
    
    def calculate_rsi(self, series, period=14):
        """Bereken RSI"""
        delta = series.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def mean_reversion_strategy(self, df, i):
        """
        RSI Mean Reversion:
        - Koop wanneer RSI < 30 (oversold)
        - Verkoop wanneer RSI > 70 (overbought)
        """
        if i < 20:
            return "HOLD"
        
        current_rsi = df['rsi'].iloc[i]
        prev_rsi = df['rsi'].iloc[i-1]
        
        # Mean reversion signals
        if current_rsi < 30 and prev_rsi >= 30:
            return "LONG"
        elif current_rsi > 70 and prev_rsi <= 70:
            return "SHORT"
        
        return "HOLD"
    
    def run_backtest(self, symbol='BTCUSDT'):
        """Run RSI strategy backtest"""
        print(f"🎯 RSI Mean Reversion Backtest voor {symbol}")
        
        df = self.fetch_data(symbol, '15m')
        if df is None:
            return None
        
        # Bereken RSI
        df['rsi'] = self.calculate_rsi(df['close'])
        
        capital = self.initial_capital
        position = None
        entry_price = 0
        trades = []
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            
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
                signal = self.mean_reversion_strategy(df, i)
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
            
            print(f"📊 RSI STRATEGIE RESULTATEN:")
            print(f"   Trades: {len(trades)}")
            print(f"   Win Rate: {win_rate:.1%}")
            print(f"   Winst: €{total_profit:.2f}")
            
            return {
                'strategy': 'RSI Mean Reversion',
                'trades': len(trades),
                'win_rate': win_rate,
                'profit': total_profit
            }
        else:
            print("❌ Geen trades")
            return None

# RUN RSI STRATEGIE
print("🚀 START RSI MEAN REVERSION BACKTEST")
tester = SimpleRSIStrategy()
result = tester.run_backtest('BTCUSDT')

if result:
    print(f"\n🎯 RSI STRATEGIE: {'SUCCESS' if result['win_rate'] > 0.5 else 'NEEDS WORK'}")
