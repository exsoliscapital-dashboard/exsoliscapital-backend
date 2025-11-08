import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("🎯 REALISTISCHE SCALPING STRATEGIE")
print("=================================")

class RealisticScalper:
    def __init__(self):
        self.initial_capital = 1000
        self.trade_amount = 10
        self.leverage = 5
        self.stop_loss = 0.03    # 3% stop loss
        self.take_profit = 0.06  # 6% take profit
        self.commission = 0.001
        
    def fetch_data(self, symbol='BTCUSDT', interval='5m'):
        """Haal historische data op"""
        try:
            url = "https://api.binance.com/api/v3/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': 1000
            }
            response = requests.get(url, params=params)
            data = response.json()
            
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            return df
            
        except Exception as e:
            print(f"❌ Fout: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Bereken technische indicators"""
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        exp1 = df['close'].ewm(span=12).mean()
        exp2 = df['close'].ewm(span=26).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        # Volume
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        
        # Simple Moving Averages
        df['sma_20'] = df['close'].rolling(window=20).mean()
        df['sma_50'] = df['close'].rolling(window=50).mean()
        
        return df
    
    def realistic_strategy(self, df, i):
        """
        Realistische scalping strategy:
        - Meer signals
        - Minder strenge voorwaarden
        - Betere risk/reward
        """
        if i < 50:
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # REALISTISCHE VOORWAARDEN
        rsi_oversold = current['rsi'] < 35  # Was 25 → 35
        rsi_overbought = current['rsi'] > 65  # Was 75 → 65
        macd_bullish = current['macd'] > current['macd_signal'] and prev['macd'] <= prev['macd_signal']
        macd_bearish = current['macd'] < current['macd_signal'] and prev['macd'] >= prev['macd_signal']
        volume_spike = current['volume'] > current['volume_sma'] * 1.3  # Was 2.0 → 1.3
        price_above_sma = current['close'] > current['sma_20']
        price_below_sma = current['close'] < current['sma_20']
        bb_near_lower = current['low'] <= current['bb_lower'] * 1.02
        bb_near_upper = current['high'] >= current['bb_upper'] * 0.98
        
        # LONG signals (MEER FLEXIBEL)
        long_conditions = [
            (rsi_oversold and macd_bullish and volume_spike),
            (rsi_oversold and bb_near_lower and volume_spike),
            (macd_bullish and bb_near_lower and price_above_sma)
        ]
        
        # SHORT signals (MEER FLEXIBEL)
        short_conditions = [
            (rsi_overbought and macd_bearish and volume_spike),
            (rsi_overbought and bb_near_upper and volume_spike), 
            (macd_bearish and bb_near_upper and price_below_sma)
        ]
        
        # Eerste match wint
        if any(long_conditions):
            return "LONG"
        elif any(short_conditions):
            return "SHORT"
        
        return "HOLD"
    
    def run_realistic_backtest(self, symbol='BTCUSDT', days=30, interval='5m'):
        """Run backtest met realistische strategie"""
        print(f"🎯 Realistische backtest voor {symbol} ({interval})")
        
        df = self.fetch_data(symbol, interval)
        if df is None:
            return None
        
        df = self.calculate_indicators(df)
        
        capital = self.initial_capital
        position = None
        entry_price = 0
        entry_index = 0
        trades = []
        equity_curve = [capital]
        
        for i in range(len(df)):
            current_price = df.iloc[i]['close']
            current_time = df.iloc[i]['open_time']
            
            # Check stop-loss/take-profit
            if position == "LONG" and current_price <= entry_price * (1 - self.stop_loss):
                pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                trades.append({
                    'symbol': symbol,
                    'position': 'LONG', 
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'result': 'STOP_LOSS'
                })
                position = None
                
            elif position == "LONG" and current_price >= entry_price * (1 + self.take_profit):
                pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                trades.append({
                    'symbol': symbol,
                    'position': 'LONG',
                    'entry_price': entry_price,
                    'exit_price': current_price, 
                    'pnl': pnl,
                    'result': 'TAKE_PROFIT'
                })
                position = None
                
            elif position == "SHORT" and current_price >= entry_price * (1 + self.stop_loss):
                pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                trades.append({
                    'symbol': symbol,
                    'position': 'SHORT',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'result': 'STOP_LOSS'
                })
                position = None
                
            elif position == "SHORT" and current_price <= entry_price * (1 - self.take_profit):
                pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                trades.append({
                    'symbol': symbol,
                    'position': 'SHORT',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'result': 'TAKE_PROFIT'
                })
                position = None
            
            # Nieuwe trades
            if position is None:
                signal = self.realistic_strategy(df, i)
                if signal == "LONG":
                    position = "LONG"
                    entry_price = current_price
                    entry_index = i
                elif signal == "SHORT":
                    position = "SHORT"
                    entry_price = current_price
                    entry_index = i
            
            equity_curve.append(capital)
        
        # Toon resultaten
        if trades:
            winning_trades = [t for t in trades if t['pnl'] > 0]
            losing_trades = [t for t in trades if t['pnl'] < 0]
            win_rate = len(winning_trades) / len(trades)
            total_profit = capital - self.initial_capital
            profit_factor = abs(sum(t['pnl'] for t in winning_trades) / sum(t['pnl'] for t in losing_trades)) if losing_trades else 999
            
            print(f"📊 {symbol} RESULTATEN:")
            print(f"   Trades: {len(trades)} | Win Rate: {win_rate:.1%}")
            print(f"   Winst: €{total_profit:.2f} | ROI: {total_profit/self.initial_capital*100:.2f}%")
            print(f"   Profit Factor: {profit_factor:.2f}")
            print(f"   Win trades: {len(winning_trades)} | Verlies trades: {len(losing_trades)}")
            
            return {
                'symbol': symbol,
                'win_rate': win_rate,
                'total_profit': total_profit,
                'total_trades': len(trades),
                'profit_factor': profit_factor
            }
        else:
            print(f"❌ Geen trades voor {symbol}")
            return None

# RUN REALISTISCHE BACKTEST
print("🚀 REALISTISCHE SCALPING BACKTEST")
print("=================================")

pairs = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'SOLUSDT', 'DOTUSDT', 'LINKUSDT']
timeframes = ['5m', '15m']

results = []

for pair in pairs:
    for tf in timeframes:
        print(f"\n{'='*60}")
        tester = RealisticScalper()
        result = tester.run_realistic_backtest(pair, 30, tf)
        
        if result:
            results.append(result)

# SAMENVATTING
if results:
    print(f"\n📈 TOTALE RESULTATEN:")
    print("="*60)
    
    total_profit = sum(r['total_profit'] for r in results)
    avg_win_rate = np.mean([r['win_rate'] for r in results])
    avg_profit_factor = np.mean([r['profit_factor'] for r in results])
    total_trades = sum(r['total_trades'] for r in results)
    
    print(f"💰 Totale winst: €{total_profit:.2f}")
    print(f"📊 Gemiddelde win rate: {avg_win_rate:.1%}")
    print(f"🎯 Gemiddelde profit factor: {avg_profit_factor:.2f}")
    print(f"🔢 Totaal trades: {total_trades}")
    
    print(f"\n🎯 CONCLUSIE:")
    if avg_win_rate > 0.5 and avg_profit_factor > 1.5:
        print("✅ Strategie is WINSTGEVEND - klaar voor paper trading!")
    elif avg_win_rate > 0.45:
        print("🟡 Strategie is BIJNA winstgevend - kleine aanpassingen nodig")
    else:
        print("❌ Strategie heeft SIGNIFICANTE verbetering nodig")
    
    print(f"💡 Verwacht dagelijkse winst: €{total_profit:.2f}")
    print(f"💡 Verwacht maandelijkse winst: €{total_profit * 30:.2f}")
else:
    print("❌ Geen resultaten - strategie heeft fundamentele problemen")
