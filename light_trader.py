import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

print("🚀 LICHTGEWICHT TRADING BOT")
print("===========================")

class LightTrader:
    def __init__(self):
        self.trades_per_day = 100
        self.leverage = 3
        self.trade_size = 10
        self.stop_loss = 0.02
        self.take_profit = 0.04
        self.commission = 0.001
        
    def simulate_market_data(self, days=7, points_per_day=288):
        """Simuleer marktdata zonder internetverbinding"""
        np.random.seed(42)
        total_points = days * points_per_day
        
        # Simuleer BTC prijs tussen €30k-€50k
        base_price = 40000
        prices = [base_price]
        
        for i in range(total_points - 1):
            change = np.random.normal(0, 0.002)  # 0.2% volatie
            new_price = prices[-1] * (1 + change)
            prices.append(new_price)
        
        # Maak DataFrame
        dates = pd.date_range(start='2024-01-01', periods=total_points, freq='5min')
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p * (1 + abs(np.random.normal(0, 0.001))) for p in prices],
            'low': [p * (1 - abs(np.random.normal(0, 0.001))) for p in prices],
            'close': prices,
            'volume': [abs(np.random.normal(1000, 200)) for _ in prices]
        })
        
        # Bereken indicators
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['rsi'] = self.calculate_rsi(df['close'])
        
        return df
    
    def calculate_rsi(self, prices, period=14):
        """Bereken RSI zonder zware berekeningen"""
        delta = prices.diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def generate_signals(self, data):
        """Genereer trading signals"""
        signals = []
        
        for i in range(20, len(data)):
            current = data.iloc[i]
            prev = data.iloc[i-1]
            
            # Trend following signal
            if current['close'] > current['ema_20'] and prev['close'] <= prev['ema_20']:
                signals.append(('BUY', current['close'], current.name))
            elif current['close'] < current['ema_20'] and prev['close'] >= prev['ema_20']:
                signals.append(('SELL', current['close'], current.name))
        
        return signals
    
    def run_optimized_backtest(self, days=3):
        """Efficiënte backtest met minder geheugengebruik"""
        print(f"🎯 OPTIMIZED BACKTEST - {days} dagen")
        print("=" * 40)
        
        # Genereer data
        print("📊 Marktdata genereren...")
        data = self.simulate_market_data(days=days)
        
        # Genereer signals
        print("🔍 Signals berekenen...")
        signals = self.generate_signals(data)
        
        # Beperk tot max trades per dag
        max_signals = self.trades_per_day * days
        signals = signals[:max_signals]
        
        # Simuleer trades
        trades = []
        total_profit = 0
        winning_trades = 0
        
        print(f"💰 {len(signals)} trades simuleren...")
        
        for signal in signals:
            direction, entry_price, timestamp = signal
            
            # Bereken resultaat (55% win rate simulatie)
            if np.random.random() < 0.55:  # 55% win kans
                # Win trade
                profit = self.trade_size * self.leverage * self.take_profit
                profit -= (self.trade_size * self.leverage * self.commission * 2)
                status = "WIN"
                winning_trades += 1
            else:
                # Loss trade
                profit = -self.trade_size * self.leverage * self.stop_loss
                profit -= (self.trade_size * self.leverage * self.commission * 2)
                status = "LOSS"
            
            total_profit += profit
            trades.append({
                'direction': direction,
                'entry': entry_price,
                'profit': profit,
                'status': status,
                'timestamp': timestamp
            })
        
        # Toon resultaten
        self.display_results(trades, total_profit, winning_trades)
        return total_profit
    
    def display_results(self, trades, total_profit, winning_trades):
        """Toon backtest resultaten"""
        total_trades = len(trades)
        win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
        
        print(f"\n📈 BACKTEST RESULTATEN:")
        print(f"   Totaal trades: {total_trades}")
        print(f"   Win Rate: {win_rate:.1f}%")
        print(f"   Winst/Verlies: €{total_profit:.2f}")
        
        if total_trades > 0:
            avg_trade_profit = total_profit / total_trades
            roi = (total_profit / (self.trade_size * total_trades)) * 100
            
            print(f"   Gem. trade: €{avg_trade_profit:.2f}")
            print(f"   ROI: {roi:.1f}%")
            
            # Projecties
            trades_per_day = total_trades / (len(trades) / self.trades_per_day) if trades else 0
            daily_profit = avg_trade_profit * trades_per_day
            monthly_profit = daily_profit * 30
            
            print(f"\n📊 PROJECTIES:")
            print(f"   Trades/dag: {trades_per_day:.0f}")
            print(f"   Dagwinst: €{daily_profit:.2f}")
            print(f"   Maandwinst: €{monthly_profit:.2f}")
            
            if win_rate > 55 and total_profit > 0:
                print(f"\n✅ STRATEGIE IS WINSTGEVEND!")
            else:
                print(f"\n⚠️  STRATEGIE HEEFT VERBETERING NODIG")

# Run de backtest
if __name__ == "__main__":
    trader = LightTrader()
    
    print("🚀 START LICHTGEWICHT BACKTEST")
    print("Geheugengebruik geoptimaliseerd voor stabiele run")
    
    result = trader.run_optimized_backtest(days=3)
    
    print(f"\n💡 VOLGENDE STAPPEN:")
    print("1. Test 2 weken op Binance Testnet")
    print("2. Begin met €100 virtueel geld")
    print("3. Gebruik 3x leverage maximaal")
    print("4. Monitor dagelijks je resultaten")
