import pandas as pd
from backtesting_engine import BacktestingEngine
from improved_strategy import ImprovedBacktester

print("🌐 MULTI-PAIR BACKTEST ANALYSIS")
print("===============================")

def multi_pair_backtest():
    pairs = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'SOLUSDT']
    results = []
    
    for pair in pairs:
        print(f"\n{'='*50}")
        print(f"TESTING: {pair}")
        print(f"{'='*50}")
        
        # Test originele strategie
        original = BacktestingEngine()
        original.trade_amount = 10
        original.leverage = 5
        original.stop_loss = 0.02
        original.take_profit = 0.05
        orig_result = original.run_backtest(pair, 30)
        
        # Test verbeterde strategie
        improved = ImprovedBacktester()
        imp_result = improved.run_improved_backtest(pair, 30)
        
        if orig_result is not None and imp_result is not None:
            orig_trades = len(original.trades)
            imp_trades = len(improved.trades)
            orig_win_rate = len([t for t in original.trades if t['pnl'] > 0]) / orig_trades if orig_trades > 0 else 0
            imp_win_rate = len([t for t in improved.trades if t['pnl'] > 0]) / imp_trades if imp_trades > 0 else 0
            orig_profit = original.equity_curve[-1] - original.initial_capital
            imp_profit = improved.equity_curve[-1] - improved.initial_capital
            
            results.append({
                'pair': pair,
                'original_win_rate': orig_win_rate,
                'improved_win_rate': imp_win_rate,
                'original_profit': orig_profit,
                'improved_profit': imp_profit,
                'original_trades': orig_trades,
                'improved_trades': imp_trades
            })
    
    # Toon samenvatting
    print(f"\n📊 MULTI-PAIR RESULTATEN SAMENVATTING")
    print("="*60)
    for result in results:
        print(f"\n🎯 {result['pair']}:")
        print(f"   Win Rate: {result['original_win_rate']:.1%} → {result['improved_win_rate']:.1%}")
        print(f"   Winst: €{result['original_profit']:.2f} → €{result['improved_profit']:.2f}")
        print(f"   Trades: {result['original_trades']} → {result['improved_trades']}")
        
        improvement = result['improved_profit'] - result['original_profit']
        if improvement > 0:
            print(f"   💰 Verbetering: +€{improvement:.2f}")
        else:
            print(f"   🔻 Verslechtering: €{improvement:.2f}")

multi_pair_backtest()
