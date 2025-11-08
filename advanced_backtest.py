import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from backtesting_engine import BacktestingEngine
import warnings
warnings.filterwarnings('ignore')

print("🔥 GEAKVANCEERDE BACKTESTING ANALYSE")
print("====================================")

class AdvancedBacktester:
    def __init__(self):
        self.engine = BacktestingEngine()
        self.results = {}
    
    def parameter_optimization(self, symbol='BTCUSDT'):
        """Optimaliseer trading parameters"""
        print("🎯 PARAMETER OPTIMALISATIE")
        print("Test verschillende instellingen...")
        
        best_result = None
        best_settings = None
        
        # Test verschillende leverage levels
        for leverage in [3, 5, 7, 10]:
            for stop_loss in [0.01, 0.02, 0.03]:
                for take_profit in [0.03, 0.05, 0.07]:
                    
                    self.engine.leverage = leverage
                    self.engine.stop_loss = stop_loss
                    self.engine.take_profit = take_profit
                    
                    result = self.engine.run_backtest(symbol, days=14)  # Kortere test voor snelheid
                    
                    if result is not None and len(self.engine.trades) > 10:
                        final_capital = self.engine.equity_curve[-1]
                        win_rate = len([t for t in self.engine.trades if t['pnl'] > 0]) / len(self.engine.trades)
                        
                        if best_result is None or final_capital > best_result:
                            best_result = final_capital
                            best_settings = {
                                'leverage': leverage,
                                'stop_loss': stop_loss,
                                'take_profit': take_profit,
                                'win_rate': win_rate,
                                'final_capital': final_capital
                            }
                        
                        print(f"⚡ Leverage: {leverage}x | SL: {stop_loss*100}% | TP: {take_profit*100}% | Win Rate: {win_rate:.1%} | Capital: €{final_capital:.2f}")
        
        print(f"\n🎉 BESTE INSTELLINGEN:")
        print(f"   Leverage: {best_settings['leverage']}x")
        print(f"   Stop Loss: {best_settings['stop_loss']*100}%")
        print(f"   Take Profit: {best_settings['take_profit']*100}%")
        print(f"   Verwachte Win Rate: {best_settings['win_rate']:.1%}")
        print(f"   Verwacht Eindkapitaal: €{best_settings['final_capital']:.2f}")
        
        return best_settings
    
    def monte_carlo_simulation(self, symbol='BTCUSDT', simulations=1000):
        """Monte Carlo simulatie voor risk analysis"""
        print(f"\n🎲 MONTE CARLO SIMULATIE ({simulations} runs)")
        
        # Eerst een normale backtest runnen voor trade data
        self.engine.run_backtest(symbol, days=30)
        trades = self.engine.trades
        
        if len(trades) < 10:
            print("❌ Niet genoeg trades voor Monte Carlo simulatie")
            return
        
        # Extract PnL distribution
        pnl_values = [trade['pnl'] for trade in trades]
        avg_pnl = np.mean(pnl_values)
        std_pnl = np.std(pnl_values)
        
        print(f"📊 Trade statistieken voor simulatie:")
        print(f"   Gemiddelde PnL per trade: €{avg_pnl:.2f}")
        print(f"   Standaard deviatie: €{std_pnl:.2f}")
        print(f"   Aantal trades per maand: {len(trades)}")
        
        # Monte Carlo simulatie
        final_capitals = []
        
        for sim in range(simulations):
            capital = self.engine.initial_capital
            monthly_trades = len(trades)  # Zelfde aantal trades als in backtest
            
            for _ in range(monthly_trades):
                # Random PnL gebaseerd op historische distributie
                random_pnl = np.random.normal(avg_pnl, std_pnl)
                capital += random_pnl
            
            final_capitals.append(capital)
        
        # Analyse resultaten
        final_capitals = np.array(final_capitals)
        
        print(f"\n📈 MONTECARLO RESULTATEN:")
        print(f"   Gemiddeld eindkapitaal: €{np.mean(final_capitals):.2f}")
        print(f"   Beste geval: €{np.max(final_capitals):.2f}")
        print(f"   Slechtste geval: €{np.min(final_capitals):.2f}")
        print(f"   Kans op verlies: {(final_capitals < self.engine.initial_capital).mean():.1%}")
        print(f"   Kans op >20% winst: {(final_capitals > self.engine.initial_capital * 1.2).mean():.1%}")
        
        # Plot distributie
        plt.figure(figsize=(12, 6))
        plt.hist(final_capitals, bins=50, alpha=0.7, edgecolor='black')
        plt.axvline(self.engine.initial_capital, color='red', linestyle='--', label='Start Kapitaal')
        plt.axvline(np.mean(final_capitals), color='green', linestyle='--', label='Gemiddeld')
        plt.xlabel('Eindkapitaal (€)')
        plt.ylabel('Frequentie')
        plt.title('Monte Carlo Simulatie - Eindkapitaal Distributie')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig('monte_carlo_results.png')
        print("📊 Monte Carlo plot opgeslagen als monte_carlo_results.png")
    
    def run_complete_analysis(self):
        """Run complete backtesting analyse"""
        print("🚀 START COMPLETE BACKTESTING ANALYSE")
        
        # 1. Parameter optimalisatie
        best_settings = self.parameter_optimization('BTCUSDT')
        
        # 2. Apply best settings
        self.engine.leverage = best_settings['leverage']
        self.engine.stop_loss = best_settings['stop_loss'] 
        self.engine.take_profit = best_settings['take_profit']
        
        # 3. Run extended backtest
        print(f"\n📊 EXTENDED BACKTEST MET OPTIMALE INSTELLINGEN")
        result = self.engine.run_backtest('BTCUSDT', days=60)
        
        # 4. Monte Carlo simulatie
        self.monte_carlo_simulation('BTCUSDT')
        
        print(f"\n🎯 BACKTESTING CONCLUSIE:")
        print(f"   Aanbevolen leverage: {best_settings['leverage']}x")
        print(f"   Stop Loss: {best_settings['stop_loss']*100}%")
        print(f"   Take Profit: {best_settings['take_profit']*100}%")
        print(f"   Verwachte maandelijkse winst: €{best_settings['final_capital'] - self.engine.initial_capital:.2f}")
        print(f"   Verwachte win rate: {best_settings['win_rate']:.1%}")

# RUN COMPLETE ANALYSE
if __name__ == "__main__":
    analyzer = AdvancedBacktester()
    analyzer.run_complete_analysis()
    
    print("\n✅ BACKTESTING VOLTOOID!")
    print("💡 Gebruik deze resultaten om je live trading strategy te optimaliseren")
