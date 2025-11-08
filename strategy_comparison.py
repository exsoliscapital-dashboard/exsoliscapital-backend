import pandas as pd
import numpy as np
import requests
import warnings
warnings.filterwarnings('ignore')

print("📊 STRATEGIE VERGELIJKING")
print("=========================")

class StrategyComparator:
    def __init__(self):
        self.initial_capital = 1000
        self.trade_amount = 10
        self.leverage = 3
        
    def fetch_data(self, symbol='BTCUSDT', interval='15m'):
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
    
    def calculate_indicators(self, df):
        # EMA voor trend following
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()
        df['trend_direction'] = np.where(df['ema_20'] > df['ema_50'], 'UP', 'DOWN')
        
        # RSI voor mean reversion
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        return df
    
    def trend_following_strategy(self, df, i):
        if i < 50:
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        if current['trend_direction'] == 'UP' and prev['trend_direction'] == 'UP':
            return "LONG"
        elif current['trend_direction'] == 'DOWN' and prev['trend_direction'] == 'DOWN':
            return "SHORT"
        
        return "HOLD"
    
    def mean_reversion_strategy(self, df, i):
        if i < 20:
            return "HOLD"
        
        current_rsi = df['rsi'].iloc[i]
        prev_rsi = df['rsi'].iloc[i-1]
        
        if current_rsi < 30 and prev_rsi >= 30:
            return "LONG"
        elif current_rsi > 70 and prev_rsi <= 70:
            return "SHORT"
        
        return "HOLD"
    
    def run_strategy_backtest(self, df, strategy_func, strategy_name, stop_loss, take_profit):
        capital = self.initial_capital
        position = None
        entry_price = 0
        trades = []
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            
            # Exit logic
            if position == "LONG":
                if current_price <= entry_price * (1 - stop_loss):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'STOP_LOSS'})
                    position = None
                elif current_price >= entry_price * (1 + take_profit):
                    pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'TAKE_PROFIT'})
                    position = None
            
            elif position == "SHORT":
                if current_price >= entry_price * (1 + stop_loss):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'STOP_LOSS'})
                    position = None
                elif current_price <= entry_price * (1 - take_profit):
                    pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                    capital += pnl
                    trades.append({'pnl': pnl, 'result': 'TAKE_PROFIT'})
                    position = None
            
            # Entry logic
            if position is None:
                signal = strategy_func(df, i)
                if signal == "LONG":
                    position = "LONG"
                    entry_price = current_price
                elif signal == "SHORT":
                    position = "SHORT"
                    entry_price = current_price
        
        if trades:
            winning_trades = [t for t in trades if t['pnl'] > 0]
            win_rate = len(winning_trades) / len(trades)
            total_profit = capital - self.initial_capital
            
            return {
                'strategy': strategy_name,
                'trades': len(trades),
                'win_rate': win_rate,
                'profit': total_profit
            }
        else:
            return None
    
    def compare_strategies(self, symbol='BTCUSDT'):
        print(f"🔍 Strategieën vergelijken voor {symbol}")
        
        df = self.fetch_data(symbol, '15m')
        if df is None:
            return
        
        df = self.calculate_indicators(df)
        
        strategies = [
            {
                'name': 'TREND FOLLOWING',
                'func': self.trend_following_strategy,
                'stop_loss': 0.02,
                'take_profit': 0.04
            },
            {
                'name': 'MEAN REVERSION', 
                'func': self.mean_reversion_strategy,
                'stop_loss': 0.03,
                'take_profit': 0.06
            }
        ]
        
        results = []
        
        for strategy in strategies:
            print(f"\n📊 Testen {strategy['name']}...")
            result = self.run_strategy_backtest(
                df, 
                strategy['func'], 
                strategy['name'],
                strategy['stop_loss'],
                strategy['take_profit']
            )
            
            if result:
                results.append(result)
                print(f"   Trades: {result['trades']}")
                print(f"   Win Rate: {result['win_rate']:.1%}")
                print(f"   Winst: €{result['profit']:.2f}")
        
        # Toon beste strategie
        if results:
            best_strategy = max(results, key=lambda x: x['profit'])
            print(f"\n🎯 BESTE STRATEGIE: {best_strategy['strategy']}")
            print(f"💰 Winst: €{best_strategy['profit']:.2f}")
            print(f"📊 Win Rate: {best_strategy['win_rate']:.1%}")
            
            # Projectie
            daily_profit = best_strategy['profit'] / 30
            monthly_profit = daily_profit * 30
            print(f"📈 VERWACHTE DAGWINSTM: €{daily_profit:.2f}")
            print(f"📈 VERWACHTE MAANDWINSTM: €{monthly_profit:.2f}")

# RUN VERGELIJKING
print("🚀 START STRATEGIE VERGELIJKING")
comparator = StrategyComparator()
comparator.compare_strategies('BTCUSDT')

print(f"\n💡 CONCLUSIE:")
print("   Gebruik de winnende strategie voor paper trading")
print("   Test 2 weken met virtueel geld")
print("   Ga dan live met €10 per trade")
