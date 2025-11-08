import requests
import time
import json
from datetime import datetime, timedelta

print("🎯 ULTRA LIGHT PATTERN TRADER")
print("=============================")
print("GEEN Pandas/NumPy nodig - Directe marktanalyse")
print("")

class UltraLightPatternTrader:
    def __init__(self):
        self.assets = ['BTC', 'ETH', 'ADA', 'DOT', 'SOL']
        self.trade_size = 10
        self.leverage = 3
        
    def get_simple_price(self, asset):
        """Haal simpele prijs data op zonder complexe libraries"""
        try:
            if asset == 'BTC':
                url = "https://api.kraken.com/0/public/Ticker?pair=XBTEUR"
            else:
                url = f"https://api.kraken.com/0/public/Ticker?pair={asset}EUR"
            
            response = requests.get(url, timeout=10)
            data = response.json()
            
            if 'result' in data:
                # Pak de eerste key in result (omdat Kraken keys zoals XXBTZEUR gebruikt)
                first_key = list(data['result'].keys())[0]
                ticker = data['result'][first_key]
                
                current_price = float(ticker['c'][0])
                high_24h = float(ticker['h'][1])  # High van laatste 24h
                low_24h = float(ticker['l'][1])   # Low van laatste 24h
                volume = float(ticker['v'][1])    # Volume van laatste 24h
                
                return {
                    'price': current_price,
                    'high_24h': high_24h,
                    'low_24h': low_24h,
                    'volume': volume
                }
            return None
        except Exception as e:
            print(f"❌ Fout bij {asset}: {e}")
            return None
    
    def calculate_simple_rsi(self, prices):
        """Bereken simpele RSI zonder pandas"""
        if len(prices) < 15:
            return 50  # Neutraal als niet genoeg data
            
        gains = []
        losses = []
        
        for i in range(1, 15):
            change = prices[-i] - prices[-i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains) / 14
        avg_loss = sum(losses) / 14 if sum(losses) > 0 else 1
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def detect_patterns_simple(self, asset_data, asset):
        """Detecteer patronen met simpele logica"""
        signals = []
        
        current_price = asset_data['price']
        high_24h = asset_data['high_24h']
        low_24h = asset_data['low_24h']
        
        # Bereken simpele metrics
        price_from_low = (current_price - low_24h) / low_24h * 100
        price_from_high = (high_24h - current_price) / high_24h * 100
        
        # 1. Near highs (mogelijke sell-off)
        if price_from_high < 2:  # Binnen 2% van 24h high
            signals.append(f"🚨 BIJ 24H HIGH - {asset}")
            
        # 2. Near lows (mogelijke bounce)
        if price_from_low < 2:  # Binnen 2% van 24h low
            signals.append(f"💰 BIJ 24H LOW - {asset}")
            
        # 3. Volume analysis (simplified)
        if asset_data['volume'] > 1000000:  # Hoog volume
            signals.append(f"📈 HOOG VOLUME - {asset}")
            
        # 4. Price momentum (simplified)
        if price_from_low > 10:  # 10%+ van low
            signals.append(f"🚀 STERKE STIJGING - {asset} (+{price_from_low:.1f}%)")
            
        if price_from_high > 10:  # 10%+ van high
            signals.append(f"🔻 STERKE DALING - {asset} (-{price_from_high:.1f}%)")
            
        return signals
    
    def get_market_sentiment(self):
        """Haal algemeen marktsentiment op"""
        try:
            # Gebruik een simpele API voor sentiment
            response = requests.get("https://api.coingecko.com/api/v3/global", timeout=10)
            data = response.json()
            
            market_cap_change = data['data']['market_cap_change_percentage_24h_usd']
            
            if market_cap_change > 3:
                return "🟢 BULLISH MARKT", market_cap_change
            elif market_cap_change < -3:
                return "🔴 BEARISH MARKT", market_cap_change
            else:
                return "⚪ NEUTRAL MARKT", market_cap_change
                
        except:
            return "⚪ SENTIMENT ONBEKEND", 0
    
    def execute_trade_signal(self, asset, signal, confidence):
        """Simuleer trade execution"""
        direction = "BUY" if any(x in signal for x in ["LOW", "BOUNCE", "STIJGING"]) else "SELL"
        
        print(f"   🎯 {direction} {asset}")
        print(f"   📊 {signal}")
        print(f"   💪 Confidence: {confidence}%")
        print(f"   💰 Size: €{self.trade_size} (${self.trade_size * self.leverage} exposure)")
        
        return {
            'time': datetime.now().strftime("%H:%M:%S"),
            'asset': asset,
            'direction': direction,
            'signal': signal,
            'confidence': confidence
        }
    
    def run_quick_analysis(self):
        """Run snelle marktanalyse"""
        print("🔍 SNELSTE MARKTANALYSE")
        print("=" * 40)
        
        # Haal marktsentiment op
        sentiment, change = self.get_market_sentiment()
        print(f"📊 {sentiment} ({change:+.1f}% 24h)")
        print("")
        
        all_trades = []
        
        for asset in self.assets:
            print(f"🔍 Analyseren: {asset}/EUR")
            
            # Haal simpele data op
            asset_data = self.get_simple_price(asset)
            if not asset_data:
                continue
                
            # Detecteer patronen
            signals = self.detect_patterns_simple(asset_data, asset)
            
            if signals:
                # Kies beste signaal
                best_signal = signals[0]
                confidence = min(80 + len(signals) * 5, 95)  # Meer signalen = hogere confidence
                
                # Executeer trade
                trade = self.execute_trade_signal(asset, best_signal, confidence)
                all_trades.append(trade)
                
                # Toon extra signalen
                for extra_signal in signals[1:]:
                    print(f"   💡 Ook: {extra_signal}")
            else:
                print(f"   ⚪ Geen sterke signalen (€{asset_data['price']:.2f})")
            
            print("")
            
            # Korte pauze tussen assets
            time.sleep(0.5)
        
        return all_trades
    
    def generate_trading_plan(self, trades):
        """Genereer trading plan gebaseerd op signalen"""
        print("💼 TRADING PLAN")
        print("=" * 40)
        
        buy_count = sum(1 for t in trades if t['direction'] == 'BUY')
        sell_count = sum(1 for t in trades if t['direction'] == 'SELL')
        
        if buy_count > sell_count:
            print("🎯 STRATEGIE: RISK-ON")
            print("   - Focus op koopsignalen")
            print("   - Gebruik 3-5x leverage")
            print("   - Stop-loss: 2%, Take-profit: 6%")
            print("   - Assets om te kopen:")
            for trade in trades:
                if trade['direction'] == 'BUY':
                    print(f"     ✅ {trade['asset']} (confidence: {trade['confidence']}%)")
                    
        elif sell_count > buy_count:
            print("🎯 STRATEGIE: RISK-OFF")
            print("   - Wees defensief")
            print("   - Overweeg short posities") 
            print("   - Max 2x leverage")
            print("   - Stop-loss: 1%, Take-profit: 3%")
            print("   - Assets om te verkopen:")
            for trade in trades:
                if trade['direction'] == 'SELL':
                    print(f"     🔴 {trade['asset']} (confidence: {trade['confidence']}%)")
        else:
            print("🎯 STRATEGIE: NEUTRAL")
            print("   - Selectieve trades")
            print("   - Max 3x leverage")
            print("   - Stop-loss: 1.5%, Take-profit: 4%")
        
        print(f"\n📊 OVERZICHT: {buy_count} BUY vs {sell_count} SELL signalen")
    
    def run_continuous_monitoring(self, interval_minutes=5):
        """Run continue monitoring"""
        print(f"🔄 CONTINUE MONITORING - Elke {interval_minutes} minuten")
        print("=" * 50)
        
        cycle = 0
        while True:
            cycle += 1
            print(f"\n🔄 CYCLE {cycle} - {datetime.now().strftime('%H:%M:%S')}")
            print("-" * 40)
            
            trades = self.run_quick_analysis()
            self.generate_trading_plan(trades)
            
            print(f"\n⏰ Volgende analyse over {interval_minutes} minuten...")
            time.sleep(interval_minutes * 60)

# MAIN EXECUTION
if __name__ == "__main__":
    print("🎯 ULTRA LIGHT PATTERN TRADER")
    print("GEEN Pandas/NumPy - Wel patroonherkenning")
    print("")
    
    trader = UltraLightPatternTrader()
    
    print("Kies modus:")
    print("1. ⚡ Eénmalige analyse")
    print("2. 🔄 Continue monitoring (5 min intervals)")
    
    try:
        choice = input("Keuze (1 of 2): ").strip()
        
        if choice == "2":
            print("\n🚀 START CONTINUE MONITORING")
            print("Stop met CTRL+C")
            trader.run_continuous_monitoring(interval_minutes=5)
        else:
            print("\n🚀 START EÉNMALIGE ANALYSE")
            trades = trader.run_quick_analysis()
            trader.generate_trading_plan(trades)
            
            print(f"\n💡 Tips:")
            print("- Verkoop voor sell-off bij 24h highs")
            print("- Koop bij 24h lows voor bounces") 
            print("- Houd volume in de gaten")
            print("- Gebruik altijd stop-loss!")
            
    except KeyboardInterrupt:
        print(f"\n🛑 Monitoring gestopt")
    except Exception as e:
        print(f"❌ Fout: {e}")
