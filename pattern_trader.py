import requests
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

print("🎯 SMART PATTERN TRADING BOT")
print("============================")
print("STRATEGIE: Volg marktsignalen & verkoop voor sell-off")
print("")

class PatternTrader:
    def __init__(self):
        self.assets = ['BTC/EUR', 'ETH/EUR', 'ADA/EUR', 'DOT/EUR', 'SOL/EUR']
        self.trade_size = 10
        self.leverage = 3
        self.stop_loss = 0.02
        self.take_profit = 0.04
        
        # Pattern detection parameters
        self.rsi_overbought = 70
        self.rsi_oversold = 30
        self.volume_spike_threshold = 2.0  # 2x gemiddelde volume
        
        # Trading history
        self.trades = []
        self.signals_detected = []
        
    def fetch_market_data(self, asset, hours=24):
        """Haal marktdata op voor pattern analysis"""
        try:
            # Voor Kraken-style symbol (BTC/EUR -> XBTEUR)
            kraken_symbol = asset.replace('/', '')
            if kraken_symbol == 'BTCEUR':
                kraken_symbol = 'XBTEUR'
            elif kraken_symbol == 'ETHEUR':
                kraken_symbol = 'XETHZEUR'
                
            url = f"https://api.kraken.com/0/public/OHLC?pair={kraken_symbol}&interval=15&since={int((datetime.now() - timedelta(hours=hours)).timestamp())}"
            response = requests.get(url)
            data = response.json()
            
            if 'result' in data and kraken_symbol in data['result']:
                ohlc_data = data['result'][kraken_symbol]
                df = pd.DataFrame(ohlc_data, columns=[
                    'timestamp', 'open', 'high', 'low', 'close', 'volume', 'count'
                ])
                
                # Convert to numeric
                for col in ['open', 'high', 'low', 'close', 'volume']:
                    df[col] = pd.to_numeric(df[col])
                    
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
                return df
            else:
                print(f"❌ Geen data voor {asset}")
                return None
                
        except Exception as e:
            print(f"❌ Fout bij ophalen data {asset}: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Bereken technische indicators voor pattern detection"""
        if df is None or len(df) < 20:
            return df
            
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Moving Averages
        df['ema_20'] = df['close'].ewm(span=20).mean()
        df['ema_50'] = df['close'].ewm(span=50).mean()
        
        # Volume analysis
        df['volume_ma'] = df['volume'].rolling(window=20).mean()
        df['volume_spike'] = df['volume'] / df['volume_ma']
        
        # Price momentum
        df['price_change'] = df['close'].pct_change(periods=4)  # 1 uur change (4*15min)
        
        return df
    
    def detect_sell_off_patterns(self, df, asset):
        """Detecteer gevaarlijke patronen die op sell-off wijzen"""
        if df is None or len(df) < 20:
            return []
            
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        signals = []
        
        # 1. RSI Overbought + Divergence
        if current['rsi'] > self.rsi_overbought and current['close'] < previous['close']:
            signals.append(f"🚨 RSI OVERBOUGHT + PRIJS DAALT - {asset}")
            
        # 2. Volume Spike met Price Drop
        if current['volume_spike'] > self.volume_spike_threshold and current['close'] < previous['close']:
            signals.append(f"📉 VOLUME SPIKE + VERKOOPDRUK - {asset}")
            
        # 3. EMA Death Cross (korte termijn onder lange termijn)
        if (current['ema_20'] < current['ema_50'] and 
            previous['ema_20'] >= previous['ema_50']):
            signals.append(f"💀 DEATH CROSS DETECTED - {asset}")
            
        # 4. Strong Downtrend Momentum
        if current['price_change'] < -0.03:  # -3% in 1 uur
            signals.append(f"🔻 STERKE DAALTREND - {asset} (-{abs(current['price_change']*100):.1f}%)")
            
        # 5. Upper Wick Pattern (verkoop aan top)
        current_candle_range = current['high'] - current['low']
        if current_candle_range > 0:
            upper_wick_ratio = (current['high'] - max(current['open'], current['close'])) / current_candle_range
            if upper_wick_ratio > 0.4:  # Lange upper wick
                signals.append(f"🕯️ LANGE UPPER WICK (verkoopdruk) - {asset}")
        
        return signals
    
    def detect_buy_patterns(self, df, asset):
        """Detecteer buy patronen"""
        if df is None or len(df) < 20:
            return []
            
        current = df.iloc[-1]
        previous = df.iloc[-2]
        
        signals = []
        
        # 1. RSI Oversold + Bounce
        if current['rsi'] < self.rsi_oversold and current['close'] > previous['close']:
            signals.append(f"💰 RSI OVERSOLD + BOUNCE - {asset}")
            
        # 2. Volume Spike met Price Rise
        if current['volume_spike'] > self.volume_spike_threshold and current['close'] > previous['close']:
            signals.append(f"📈 VOLUME SPIKE + KOOPDRUK - {asset}")
            
        # 3. EMA Golden Cross
        if (current['ema_20'] > current['ema_50'] and 
            previous['ema_20'] <= previous['ema_50']):
            signals.append(f"🌟 GOLDEN CROSS - {asset}")
            
        # 4. Strong Uptrend Momentum
        if current['price_change'] > 0.03:  # +3% in 1 uur
            signals.append(f"🚀 STERKE STIJGTREND - {asset} (+{current['price_change']*100:.1f}%)")
            
        # 5. Lower Wick Pattern (koop aan bodem)
        current_candle_range = current['high'] - current['low']
        if current_candle_range > 0:
            lower_wick_ratio = (min(current['open'], current['close']) - current['low']) / current_candle_range
            if lower_wick_ratio > 0.4:  # Lange lower wick
                signals.append(f"🕯️ LANGE LOWER WICK (koopdruk) - {asset}")
        
        return signals
    
    def analyze_market_sentiment(self):
        """Analyseer algemene marktsentiment"""
        try:
            # Bitcoin dominance (simplified)
            btc_data = self.fetch_market_data('BTC/EUR', hours=48)
            if btc_data is not None:
                btc_change_24h = (btc_data['close'].iloc[-1] - btc_data['close'].iloc[-96]) / btc_data['close'].iloc[-96] * 100
                
                if btc_change_24h < -5:
                    return "🔴 BEARISH MARKT - Wees voorzichtig!"
                elif btc_change_24h > 5:
                    return "🟢 BULLISH MARKT - Goede kansen!"
                else:
                    return "⚪ NEUTRAL MARKT - Selectieve kansen"
            return "⚪ MARKT SENTIMENT ONBEKEND"
        except:
            return "⚪ MARKT SENTIMENT ONBEKEND"
    
    def execute_trade_decision(self, asset, signal_type, signal_strength):
        """Neem trade beslissing gebaseerd op signalen"""
        # Simuleer trade execution
        direction = "BUY" if "BUY" in signal_type or "KOOP" in signal_type else "SELL"
        
        # Bereken confidence score
        confidence = min(signal_strength * 100, 95)
        
        trade = {
            'timestamp': datetime.now(),
            'asset': asset,
            'direction': direction,
            'signal': signal_type,
            'confidence': confidence,
            'size': self.trade_size,
            'leverage': self.leverage
        }
        
        self.trades.append(trade)
        
        print(f"   🎯 TRADE: {direction} {asset}")
        print(f"   📊 Signaal: {signal_type}")
        print(f"   💪 Confidence: {confidence:.1f}%")
        print(f"   💰 Size: €{self.trade_size} (${self.trade_size * self.leverage} exposure)")
        
        return trade
    
    def run_market_analysis(self):
        """Run complete marktanalyse"""
        print("🔍 MARKTANALYSE START")
        print("=" * 50)
        
        # Analyseer algemeen sentiment
        sentiment = self.analyze_market_sentiment()
        print(f"📊 {sentiment}")
        print("")
        
        all_signals = []
        
        for asset in self.assets:
            print(f"📈 Analyseren: {asset}")
            
            # Haal data op
            df = self.fetch_market_data(asset, hours=24)
            if df is None:
                continue
                
            # Bereken indicators
            df = self.calculate_indicators(df)
            
            # Detecteer patronen
            sell_signals = self.detect_sell_off_patterns(df, asset)
            buy_signals = self.detect_buy_patterns(df, asset)
            
            # Toon sterke signalen
            if sell_signals:
                print(f"   🔴 VERKOOP SIGNALEN:")
                for signal in sell_signals:
                    print(f"      {signal}")
                    all_signals.append(('SELL', asset, signal))
                    
            if buy_signals:
                print(f"   🟢 KOOP SIGNALEN:")
                for signal in buy_signals:
                    print(f"      {signal}")
                    all_signals.append(('BUY', asset, signal))
                    
            if not sell_signals and not buy_signals:
                print(f"   ⚪ Geen sterke signalen")
            
            print("")
        
        return all_signals
    
    def execute_best_trades(self, signals, max_trades=3):
        """Executeer de beste trades gebaseerd op signalen"""
        if not signals:
            print("❌ Geen goede trading opportunities gevonden")
            return
            
        print("🎯 EXECUTEER BESTE TRADES")
        print("=" * 50)
        
        # Rangschik signalen op sterkte
        ranked_signals = []
        for direction, asset, signal in signals:
            strength = 1.0
            
            # Verhoog sterkte voor bepaalde patronen
            if "RSI OVERBOUGHT" in signal or "DEATH CROSS" in signal:
                strength *= 1.5
            if "VOLUME SPIKE" in signal:
                strength *= 1.3
            if "STERKE" in signal:
                strength *= 1.4
                
            ranked_signals.append((strength, direction, asset, signal))
        
        # Sorteer op sterkte (hoog naar laag)
        ranked_signals.sort(reverse=True)
        
        # Executeer top trades
        executed = 0
        for strength, direction, asset, signal in ranked_signals:
            if executed >= max_trades:
                break
                
            print(f"\n🏆 TOP SIGNAL #{executed + 1}:")
            self.execute_trade_decision(asset, signal, strength)
            executed += 1
    
    def show_portfolio_advice(self):
        """Geef portfolio advies gebaseerd op analyse"""
        print("\n💼 PORTFOLIO ADVIES")
        print("=" * 50)
        
        # Count signal types
        buy_count = sum(1 for trade in self.trades if trade['direction'] == 'BUY')
        sell_count = sum(1 for trade in self.trades if trade['direction'] == 'SELL')
        
        if buy_count > sell_count:
            print("🎯 STRATEGIE: Risk-On")
            print("   - Focus op kwaliteit assets")
            print("   - Gebruik 3-5x leverage")
            print("   - Stop-loss: 2%, Take-profit: 6%")
        else:
            print("🎯 STRATEGIE: Risk-Off") 
            print("   - Wees defensief")
            print("   - Max 2x leverage")
            print("   - Stop-loss: 1%, Take-profit: 3%")
            print("   - Overweeg short posities")
        
        print(f"\n📊 TODAY'S FOCUS:")
        print(f"   Buy signals: {buy_count}")
        print(f"   Sell signals: {sell_count}")
        print(f"   Total trades: {len(self.trades)}")

# RUN DE BOT
if __name__ == "__main__":
    print("🎯 SMART PATTERN TRADING BOT")
    print("STRATEGIE: Patroonherkenning + Market timing")
    print("")
    
    bot = PatternTrader()
    
    # Run marktanalyse
    signals = bot.run_market_analysis()
    
    # Executeer beste trades
    bot.execute_best_trades(signals, max_trades=3)
    
    # Toon advies
    bot.show_portfolio_advice()
    
    print(f"\n⏰ VOLGENDE ANALYSE OVER 15 MINUTEN")
    print("💡 De bot herkent: RSI extremes, Volume spikes, Trend breaks")
    print("🎯 Doel: Kopen bij oversold, verkopen voor sell-off")
