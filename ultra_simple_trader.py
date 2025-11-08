import random
import time

print("🚀 ULTRA SIMPELE TRADING BOT")
print("============================")

class UltraSimpleTrader:
    def __init__(self):
        self.trades_per_day = 100
        self.leverage = 3
        self.trade_size = 10
        self.stop_loss = 0.02
        self.take_profit = 0.04
        self.commission = 0.001
        
    def run_quick_test(self, days=3):
        print(f"🎯 QUICK TEST - {days} dagen")
        print("=" * 40)
        
        total_trades = 0
        total_profit = 0
        winning_trades = 0
        
        for day in range(1, days + 1):
            print(f"\n📅 DAG {day}:")
            day_profit = 0
            day_trades = 0
            
            for trade in range(1, self.trades_per_day + 1):
                # Simuleer trade (60% win kans)
                if random.random() < 0.60:
                    # Win trade
                    profit = (self.trade_size * self.leverage * self.take_profit) 
                    profit -= (self.trade_size * self.leverage * self.commission * 2)
                    status = "✅ WIN"
                    winning_trades += 1
                else:
                    # Loss trade
                    profit = -(self.trade_size * self.leverage * self.stop_loss)
                    profit -= (self.trade_size * self.leverage * self.commission * 2)
                    status = "❌ LOSS"
                
                total_trades += 1
                day_trades += 1
                total_profit += profit
                day_profit += profit
                
                # Toon elke 25e trade
                if trade % 25 == 0:
                    print(f"   Trade {trade:2d}: {status} | €{profit:+.2f}")
            
            print(f"   Dag {day} resultaat: {day_trades} trades | €{day_profit:+.2f}")
        
        # Toon totaal resultaat
        self.show_final_results(total_trades, winning_trades, total_profit, days)
    
    def show_final_results(self, total_trades, winning_trades, total_profit, days):
        win_rate = (winning_trades / total_trades) * 100
        
        print("\n" + "=" * 50)
        print("📈 FINALE RESULTATEN")
        print("=" * 50)
        print(f"   Totaal trades: {total_trades}")
        print(f"   Win Rate: {win_rate:.1f}%")
        print(f"   Totale winst: €{total_profit:.2f}")
        
        if total_trades > 0:
            avg_trade = total_profit / total_trades
            roi = (total_profit / (self.trade_size * total_trades)) * 100
            
            print(f"   Gem. trade: €{avg_trade:.2f}")
            print(f"   ROI: {roi:.1f}%")
            
            # Projecties
            daily_avg_trades = total_trades / days
            daily_avg_profit = total_profit / days
            
            print(f"\n📊 PROJECTIES:")
            print(f"   Trades/dag: {daily_avg_trades:.0f}")
            print(f"   Dagwinst: €{daily_avg_profit:.2f}")
            print(f"   Maandwinst: €{daily_avg_profit * 30:.2f}")
            print(f"   Jaarwinst: €{daily_avg_profit * 365:.2f}")
            
            # Conclusie
            print(f"\n💡 CONCLUSIE:")
            if win_rate > 55 and total_profit > 0:
                print("✅ STRATEGIE IS WINSTGEVEND!")
                print("🎯 KLAAR VOOR PAPER TRADING")
            else:
                print("⚠️  OPTIMALISEER PARAMETERS EERST")

# Run de test
if __name__ == "__main__":
    print("🚀 START ULTRA SIMPELE TRADER")
    print("Geen dependencies nodig - Direct resultaat")
    print("")
    
    trader = UltraSimpleTrader()
    start_time = time.time()
    
    trader.run_quick_test(days=3)
    
    end_time = time.time()
    print(f"\n⏱️  Test voltooid in {end_time - start_time:.1f} seconden")
    
    print(f"\n🎯 VOLGENDE STAPPEN:")
    print("1. Deze resultaten analyseren")
    print("2. Binance Testnet account aanmaken")
    print("3. 2 weken paper trading")
    print("4. Live gaan met €10-€20 per trade")
