import requests
import json
import sys
import re

# Configuration

# C'est l'adresse de la "maison" d'Ollama sur ton Mac. 
OLLAMA_URL = "http://host.docker.internal:11434/api/generate"

# C'est le fichier PHP que l'IA va lire.
SOURCE_FILE = "vulnerable.php"

# C'est la sortie.
CORRECTION_FILE = "correction.php"

# rapport en html tu peux en txt ou autre.
HTML_REPORT_FILE = "rapport_securite.html"


# j'utilise "phi3" parce qu'il est petit et rapide. (codellama, llama3, mistral si tu as un pc puissant)
MODEL = "phi3"

# 1. Lire le code source
try:
    with open(SOURCE_FILE, "r") as f:
        code_source = f.read()
except FileNotFoundError:
    print(f"❌ Erreur : {SOURCE_FILE} introuvable.")
    sys.exit(1)

# 2. Prompt optimisé que tu peux modifier 
prompt = f"""Tu es un expert en cybersécurité. Analyse ce code :
---
{code_source}
---
Instructions :
1. Donne le CODE PHP CORRIGÉ entre ```php ... ```.
2. Donne un RAPPORT HTML avec <style> (couleurs sombre/neon, moderne).
Réponds en français."""

payload = {"model": MODEL, "prompt": prompt, "stream": True}

print(f"🔍 Audit lancé sur {MODEL}... (Sois patient, l'IA analyse)")
print("-" * 30)

full_response = ""

try:
    # On donne 5s pour se connecter et 300s (5 min) pour lire les données
    with requests.post(OLLAMA_URL, json=payload, timeout=(5, 300), stream=True) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if line:
                chunk = json.loads(line)
                content = chunk.get("response", "")
                print(content, end="", flush=True)
                full_response += content

    # 3. Extraction et création des fichiers
    print("\n" + "-" * 30)
    
    # Extraction PHP
    php_match = re.search(r"```php(.*?)```", full_response, re.DOTALL)
    if php_match:
        with open(CORRECTION_FILE, "w", encoding="utf-8") as f:
            f.write(php_match.group(1).strip())
        print(f"✅ Code corrigé : {CORRECTION_FILE}")

    # Extraction HTML
    html_match = re.search(r"(<style>.*|<html>.*|<!DOCTYPE.*)", full_response, re.DOTALL | re.IGNORECASE)
    if html_match:
        with open(HTML_REPORT_FILE, "w", encoding="utf-8") as f:
            f.write(html_match.group(1).strip())
        print(f"✅ Rapport HTML : {HTML_REPORT_FILE}")

except requests.exceptions.ReadTimeout:
    print("\n\n⚠️ Timeout ! L'IA est trop lente. Essaie de fermer d'autres apps sur ton Mac.")
except Exception as e:
    print(f"\n\n❌ Erreur : {e}")