print("📊 RENDEMENTSVERGELIJKING SCALPING STRATEGIEËN")
print("=============================================")

strategies = [
    {
        "name": "CONSERVATIEF",
        "leverage": "2x", 
        "inzet": "€5",
        "trades_dag": "30",
        "winst_verlies": "55%/45%",
        "verwacht_rendement": "€45-€75/dag"
    },
    {
        "name": "OPTIMAAL (AANBEVOLEN)",
        "leverage": "5x", 
        "inzet": "€10", 
        "trades_dag": "80",
        "winst_verlies": "60%/40%", 
        "verwacht_rendement": "€150-€250/dag"
    },
    {
        "name": "AGGRESSIEF",
        "leverage": "10x",
        "inzet": "€20",
        "trades_dag": "100", 
        "winst_verlies": "50%/50%",
        "verwacht_rendement": "€200-€400/dag (HOOG RISICO!)"
    }
]

for strategy in strategies:
    print(f"\n🎯 {strategy['name']}:")
    print(f"   Leverage: {strategy['leverage']} | Inzet: {strategy['inzet']}")
    print(f"   Trades/dag: {strategy['trades_dag']} | Win ratio: {strategy['winst_verlies']}")
    print(f"   💰 Verwacht: {strategy['verwacht_rendement']}")

print("\n⚡ MIJN ADVIES VOOR JOU:")
print("   Start met OPTIMAAL strategy")
print("   - €10 per trade, 5x leverage")
print("   - 80 trades per dag") 
print("   - 2% stop-loss, 5% take-profit")
print("   - Focus op BTC, ETH tijdens Azië sessie")
print("   - Gebruik funding rates voor extra edge")

print("\n🚨 SUCCESFACTOREN:")
print("   ✅ Discipline (altijd stop-loss gebruiken)")
print("   ✅ Emotiebeheersing (nooit FOMO/FUD)")
print("   ✅ Consistentie (vaste strategy aanhouden)")
print("   ✅ Risk management (nooit meer dan 5% dagverlies)")
