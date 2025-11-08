import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("📈 WERKENDE TREND FOLLOWING STRATEGIE")
print("====================================")

class WorkingTrendFollower:
    def __init__(self):
        self.initial_capital = 1000
        self.trade_amount = 10
        self.leverage = 3
        self.stop_loss = 0.02
        self.take_profit = 0.04
        self.commission = 0.001
        
    def fetch_data(self, symbol='BTCUSDT', interval='15m'):
        """Haal data op met correcte kolom handling"""
        try:
            url = "https://api.binance.com/api/v3/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': 500  # Minder data voor stabiliteit
            }
            response = requests.get(url, params=params)
            data = response.json()
            
            # Gebruik alleen de eerste 6 kolommen die we nodig hebben
            df = pd.DataFrame(data)
            df = df.iloc[:, :6]  # Alleen open_time, open, high, low, close, volume
            df.columns = ['open_time', 'open', 'high', 'low', 'close', 'volume']
            
            # Converteer naar float
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            return df
            
        except Exception as e:
            print(f"❌ Fout bij ophalen data: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Bereken EMA voor trend detection"""
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()
        
        # Trend direction: EMA20 > EMA50 = uptrend
        df['trend_direction'] = np.where(df['ema_20'] > df['ema_50'], 'UP', 'DOWN')
        
        return df
    
    def trend_following_strategy(self, df, i):
        """
        Simpele trend following:
        - Koop wanneer EMA20 > EMA50 (uptrend)
        - Verkoop wanneer EMA20 < EMA50 (downtrend)
        """
        if i < 50:  # Genoeg data nodig voor EMA
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # Trend following logic
        if current['trend_direction'] == 'UP' and prev['trend_direction'] == 'UP':
            return "LONG"
        elif current['trend_direction'] == 'DOWN' and prev['trend_direction'] == 'DOWN':
            return "SHORT"
        
        return "HOLD"
    
    def run_backtest(self, symbol='BTCUSDT', days=30, interval='15m'):
        """Run complete backtest"""
        print(f"🎯 Trend Following Backtest voor {symbol} ({interval})")
        
        df = self.fetch_data(symbol, interval)
        if df is None:
            print("❌ Kon data niet ophalen")
            return None
        
        df = self.calculate_indicators(df)
        
        capital = self.initial_capital
        position = None
        entry_price = 0
        trades = []
        equity_curve = [capital]
        
        print(f"📊 Data points: {len(df)}")
        
        for i in range(len(df)):
            current_price = df.iloc[i]['close']
            current_time = df.iloc[i]['open_time']
            
            # Check voor stop-loss/take-profit
            if position == "LONG":
                if current_price <= entry_price * (1 - self.stop_loss):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl - (self.trade_amount * self.commission)
                    trades.append({
                        'position': 'LONG',
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'result': 'STOP_LOSS',
                        'time': current_time
                    })
                    position = None
                    print(f"   🔴 STOP LOSS: €{pnl:.2f}")
                    
                elif current_price >= entry_price * (1 + self.take_profit):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl - (self.trade_amount * self.commission)
                    trades.append({
                        'position': 'LONG', 
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl,
                        'result': 'TAKE_PROFIT',
                        'time': current_time
                    })
                    position = None
                    print(f"   🟢 TAKE PROFIT: €{pnl:.2f}")
            
            elif position == "SHORT":
                if current_price >= entry_price * (1 + self.stop_loss):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl - (self.trade_amount * self.commission)
                    trades.append({
                        'position': 'SHORT',
                        'entry_price': entry_price, 
                        'exit_price': current_price,
                        'pnl': pnl,
                        'result': 'STOP_LOSS',
                        'time': current_time
                    })
                    position = None
                    print(f"   🔴 STOP LOSS: €{pnl:.2f}")
                    
                elif current_price <= entry_price * (1 - self.take_profit):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl - (self.trade_amount * self.commission)
                    trades.append({
                        'position': 'SHORT',
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'pnl': pnl, 
                        'result': 'TAKE_PROFIT',
                        'time': current_time
                    })
                    position = None
                    print(f"   🟢 TAKE PROFIT: €{pnl:.2f}")
            
            # Nieuwe trades
            if position is None:
                signal = self.trend_following_strategy(df, i)
                if signal == "LONG":
                    position = "LONG"
                    entry_price = current_price
                    print(f"   📈 LONG entry: ${entry_price:.2f}")
                elif signal == "SHORT":
                    position = "SHORT"
                    entry_price = current_price
                    print(f"   📉 SHORT entry: ${entry_price:.2f}")
            
            equity_curve.append(capital)
        
        # Toon resultaten
        if trades:
            winning_trades = [t for t in trades if t['pnl'] > 0]
            losing_trades = [t for t in trades if t['pnl'] < 0]
            win_rate = len(winning_trades) / len(trades)
            total_profit = capital - self.initial_capital
            
            if losing_trades:
                profit_factor = abs(sum(t['pnl'] for t in winning_trades) / sum(t['pnl'] for t in losing_trades))
            else:
                profit_factor = 999
                
            print(f"\n📊 BACKTEST RESULTATEN:")
            print(f"   Totaal trades: {len(trades)}")
            print(f"   Win Rate: {win_rate:.1%}")
            print(f"   Totale winst: €{total_profit:.2f}")
            print(f"   ROI: {total_profit/self.initial_capital*100:.2f}%")
            print(f"   Profit Factor: {profit_factor:.2f}")
            print(f"   Win trades: {len(winning_trades)}")
            print(f"   Verlies trades: {len(losing_trades)}")
            
            # Toon trade statistieken
            if winning_trades:
                avg_win = sum(t['pnl'] for t in winning_trades) / len(winning_trades)
                max_win = max(t['pnl'] for t in winning_trades)
                print(f"   Gem. winst: €{avg_win:.2f}")
                print(f"   Max winst: €{max_win:.2f}")
            
            if losing_trades:
                avg_loss = sum(t['pnl'] for t in losing_trades) / len(losing_trades)
                max_loss = min(t['pnl'] for t in losing_trades)
                print(f"   Gem. verlies: €{avg_loss:.2f}")
                print(f"   Max verlies: €{max_loss:.2f}")
            
            return {
                'total_trades': len(trades),
                'win_rate': win_rate,
                'total_profit': total_profit,
                'profit_factor': profit_factor
            }
        else:
            print(f"❌ Geen trades uitgevoerd")
            return None

# RUN TREND FOLLOWING BACKTEST
print("🚀 START TREND FOLLOWING BACKTEST")
print("=================================")

tester = WorkingTrendFollower()
result = tester.run_backtest('BTCUSDT', 30, '15m')

if result:
    print(f"\n🎯 CONCLUSIE:")
    if result['win_rate'] > 0.5 and result['total_profit'] > 0:
        print("✅ TREND FOLLOWING IS WINSTGEVEND!")
        print(f"💡 Gebruik deze strategie voor live trading")
    else:
        print("❌ Strategie heeft optimalisatie nodig")
        
    # Projecteer naar maand
    daily_trades = result['total_trades'] / 30
    daily_profit = result['total_profit'] / 30
    monthly_profit = daily_profit * 30
    
    print(f"\n📈 PROJECTIE:")
    print(f"   Dagelijkse trades: {daily_trades:.1f}")
    print(f"   Dagelijkse winst: €{daily_profit:.2f}")
    print(f"   Maandelijkse winst: €{monthly_profit:.2f}")
else:
    print("❌ Backtest mislukt")
