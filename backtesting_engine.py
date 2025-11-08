import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

print("📊 EXSOLIS CAPITAL - BACKTESTING ENGINE")
print("=======================================")

class BacktestingEngine:
    def __init__(self):
        self.initial_capital = 1000  # €1000 start
        self.trade_amount = 10       # €10 per trade
        self.leverage = 5            # 5x leverage
        self.stop_loss = 0.02        # 2% stop loss
        self.take_profit = 0.05      # 5% take profit
        self.commission = 0.001      # 0.1% commission
        
        self.trades = []
        self.equity_curve = []
        
    def fetch_historical_data(self, symbol='BTCUSDT', days=30, interval='5m'):
        """Haal historische data op van Binance"""
        print(f"📥 Ophalen historische data voor {symbol} ({days} dagen, {interval})")
        
        try:
            # Binance API voor historische data
            url = f"https://api.binance.com/api/v3/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': 1000  # Max 1000 candles
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            # Converteer naar DataFrame
            df = pd.DataFrame(data, columns=[
                'open_time', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # Converteer types
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            
            df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
            df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
            
            print(f"✅ {len(df)} candles opgehaald voor {symbol}")
            return df
            
        except Exception as e:
            print(f"❌ Fout bij ophalen data: {e}")
            return None
    
    def calculate_technical_indicators(self, df):
        """Bereken technische indicators voor strategie"""
        print("📈 Berekenen technische indicators...")
        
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
        
        # Volume SMA
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        
        return df
    
    def chinese_scalping_strategy(self, df, i):
        """
        Chinese scalping strategy backtest rules:
        - RSI oversold/overbought
        - MACD crossover
        - Volume spikes
        - Bollinger Band breaks
        """
        if i < 50:  # Genoeg data nodig voor indicators
            return "HOLD"
        
        current = df.iloc[i]
        prev = df.iloc[i-1]
        
        # Strategy conditions
        rsi_oversold = current['rsi'] < 30
        rsi_overbought = current['rsi'] > 70
        macd_bullish = current['macd'] > current['macd_signal'] and prev['macd'] <= prev['macd_signal']
        macd_bearish = current['macd'] < current['macd_signal'] and prev['macd'] >= prev['macd_signal']
        volume_spike = current['volume'] > current['volume_sma'] * 1.5
        bb_break_lower = current['low'] < current['bb_lower']
        bb_break_upper = current['high'] > current['bb_upper']
        
        # LONG signals
        if (rsi_oversold and macd_bullish and volume_spike) or bb_break_lower:
            return "LONG"
        
        # SHORT signals  
        if (rsi_overbought and macd_bearish and volume_spike) or bb_break_upper:
            return "SHORT"
        
        return "HOLD"
    
    def run_backtest(self, symbol='BTCUSDT', days=30):
        """Run de complete backtest"""
        print(f"🚀 Start backtest voor {symbol} ({days} dagen)")
        
        # Haal historische data op
        df = self.fetch_historical_data(symbol, days)
        if df is None:
            return None
        
        # Bereken indicators
        df = self.calculate_technical_indicators(df)
        
        # Backtest loop
        capital = self.initial_capital
        position = None
        entry_price = 0
        entry_index = 0
        
        self.equity_curve = [capital]
        
        for i in range(len(df)):
            current_price = df.iloc[i]['close']
            current_time = df.iloc[i]['open_time']
            
            # Check voor stop-loss/take-profit
            if position == "LONG" and current_price <= entry_price * (1 - self.stop_loss):
                # Stop-loss hit
                pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                self.trades.append({
                    'entry_time': df.iloc[entry_index]['open_time'],
                    'exit_time': current_time,
                    'symbol': symbol,
                    'position': 'LONG',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'pnl_percent': (current_price - entry_price) / entry_price * 100,
                    'result': 'STOP_LOSS'
                })
                position = None
                
            elif position == "LONG" and current_price >= entry_price * (1 + self.take_profit):
                # Take-profit hit
                pnl = (current_price - entry_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                self.trades.append({
                    'entry_time': df.iloc[entry_index]['open_time'],
                    'exit_time': current_time,
                    'symbol': symbol,
                    'position': 'LONG',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'pnl_percent': (current_price - entry_price) / entry_price * 100,
                    'result': 'TAKE_PROFIT'
                })
                position = None
                
            elif position == "SHORT" and current_price >= entry_price * (1 + self.stop_loss):
                # Stop-loss hit (short)
                pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                self.trades.append({
                    'entry_time': df.iloc[entry_index]['open_time'],
                    'exit_time': current_time,
                    'symbol': symbol,
                    'position': 'SHORT',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'pnl_percent': (entry_price - current_price) / entry_price * 100,
                    'result': 'STOP_LOSS'
                })
                position = None
                
            elif position == "SHORT" and current_price <= entry_price * (1 - self.take_profit):
                # Take-profit hit (short)
                pnl = (entry_price - current_price) / entry_price * self.trade_amount * self.leverage
                capital += pnl - (self.trade_amount * self.commission)
                self.trades.append({
                    'entry_time': df.iloc[entry_index]['open_time'],
                    'exit_time': current_time,
                    'symbol': symbol,
                    'position': 'SHORT',
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'pnl': pnl,
                    'pnl_percent': (entry_price - current_price) / entry_price * 100,
                    'result': 'TAKE_PROFIT'
                })
                position = None
            
            # Als geen positie, check voor nieuwe signalen
            if position is None:
                signal = self.chinese_scalping_strategy(df, i)
                
                if signal == "LONG":
                    position = "LONG"
                    entry_price = current_price
                    entry_index = i
                    
                elif signal == "SHORT":
                    position = "SHORT" 
                    entry_price = current_price
                    entry_index = i
            
            # Update equity curve
            self.equity_curve.append(capital)
        
        return self.generate_report()
    
    def generate_report(self):
        """Genereer gedetailleerd backtest rapport"""
        if not self.trades:
            print("❌ Geen trades uitgevoerd tijdens backtest")
            return None
        
        trades_df = pd.DataFrame(self.trades)
        
        print("\n📊 BACKTEST RESULTATEN")
        print("====================")
        print(f"💰 Startkapitaal: €{self.initial_capital:,.2f}")
        print(f"💰 Eindkapitaal: €{self.equity_curve[-1]:,.2f}")
        print(f"📈 Totaal winst/verlies: €{self.equity_curve[-1] - self.initial_capital:,.2f}")
        print(f"📈 ROI: {(self.equity_curve[-1] / self.initial_capital - 1) * 100:.2f}%")
        
        print(f"\n📈 Trade Statistieken:")
        print(f"   Totaal trades: {len(self.trades)}")
        
        winning_trades = trades_df[trades_df['pnl'] > 0]
        losing_trades = trades_df[trades_df['pnl'] < 0]
        
        print(f"   Win trades: {len(winning_trades)} ({len(winning_trades)/len(self.trades)*100:.1f}%)")
        print(f"   Verlies trades: {len(losing_trades)} ({len(losing_trades)/len(self.trades)*100:.1f}%)")
        
        if len(winning_trades) > 0:
            avg_win = winning_trades['pnl'].mean()
            max_win = winning_trades['pnl'].max()
            print(f"   Gemiddelde winst: €{avg_win:.2f}")
            print(f"   Max winst: €{max_win:.2f}")
        
        if len(losing_trades) > 0:
            avg_loss = losing_trades['pnl'].mean()
            max_loss = losing_trades['pnl'].min()
            print(f"   Gemiddeld verlies: €{avg_loss:.2f}")
            print(f"   Max verlies: €{max_loss:.2f}")
        
        if len(losing_trades) > 0:
            profit_factor = abs(winning_trades['pnl'].sum() / losing_trades['pnl'].sum())
            print(f"   Profit Factor: {profit_factor:.2f}")
        
        # Toon laatste 10 trades
        print(f"\n📋 Laatste 10 trades:")
        recent_trades = trades_df.tail(10)
        for _, trade in recent_trades.iterrows():
            result_icon = "🟢" if trade['pnl'] > 0 else "🔴"
            print(f"   {result_icon} {trade['position']} | €{trade['pnl']:.2f} | {trade['result']}")
        
        return trades_df

# RUN BACKTEST
if __name__ == "__main__":
    engine = BacktestingEngine()
    
    # Test multiple pairs
    pairs = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
    
    for pair in pairs:
        print(f"\n{'='*50}")
        result = engine.run_backtest(symbol=pair, days=30)
        print(f"{'='*50}")
        
        if result is not None and len(engine.trades) > 0:
            # Plot equity curve
            plt.figure(figsize=(12, 6))
            plt.plot(engine.equity_curve)
            plt.title(f'Equity Curve - {pair}')
            plt.xlabel('Trades')
            plt.ylabel('Capital (€)')
            plt.grid(True)
            plt.savefig(f'equity_curve_{pair}.png')
            print(f"📈 Equity curve opgeslagen als equity_curve_{pair}.png")
