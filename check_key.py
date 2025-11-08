import os
from dotenv import load_dotenv

load_dotenv()

private_key = os.getenv('KRAKEN_PRIVATE_KEY')
print("Original key:", repr(private_key))  # Toont ook niet-printbare characters
print("Length:", len(private_key))
print("Ends with ==:", private_key.endswith('=='))

# Check voor extra spaties
stripped_key = private_key.strip()
print("Stripped key:", repr(stripped_key))
print("Stripped length:", len(stripped_key))

# Check of er nieuwe regels zijn
if '\n' in private_key:
    print("⚠️  Key bevat nieuwe regel!")
if ' ' in private_key:
    print("⚠️  Key bevat spaties!")
