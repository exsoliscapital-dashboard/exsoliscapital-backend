import os
from dotenv import load_dotenv

load_dotenv()

print("🔥 OPTIMALE SCALPING STRATEGIE")
print("==============================")
print("🎯 Voor frequent snel trading (50-100 trades/dag):")

# OPTIMALE INSTELLINGEN
settings = {
    "start_inzet": "€5-€10 per trade",
    "leverage": "3x-5x (NOOIT 10x+)", 
    "stop_loss": "2-3%",
    "take_profit": "4-6%",
    "dagelijkse_trades": "50-100",
    "risico_per_trade": "0.5-1% van account",
    "max_dagelijkse_verlies": "5% van account"
}

for key, value in settings.items():
    print(f"✅ {key.upper()}: {value}")

print("\n📈 VERWACHT RENDEMENT (bij 60% winstratio):")
print("   Inzet €10/trade | 80 trades/dag | 5x leverage")
print("   → Dagelijkse exposure: €4.000")
print("   → 48 win trades (€4-6 winst/trade)")
print("   → 32 verlies trades (€2-3 verlies/trade)") 
print("   → NETTO WINST: €150-€250 per dag")
print("   → MAANDELIJKS: €3.000-€5.000 (bij €1.000 start)")

print("\n⚡ CHINESE SCALPING PATRONEN:")
print("   - Trade tijdens Azië sessie (02:00-08:00 UTC)")
print("   - Focus op BTC, ETH, SOL, ADA")
print("   - Gebruik funding rates voor edge")
print("   - Snelle entries/exits (2-15 minuten)")
