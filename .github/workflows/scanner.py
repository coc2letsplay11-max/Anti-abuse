import os
import re
import json
import sys

# Dateiendungen, die gescannt werden sollen
TARGET_EXTENSIONS = ('.js', '.ts', '.py', '.php', '.lua', '.json', '.html')

def load_rules(rule_file='rules.json'):
    with open(rule_file, 'r', encoding='utf-8') as f:
        return json.load(f)['rules']

def scan_file(filepath, rules):
    findings = []
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, start=1):
                for rule in rules:
                    if re.search(rule['pattern'], line):
                        findings.append({
                            'file': filepath,
                            'line': line_num,
                            'rule_id': rule['id'],
                            'severity': rule['severity'],
                            'description': rule['description'],
                            'snippet': line.strip()[:80]
                        })
    except Exception as e:
        print(f"Fehler beim Lesen von {filepath}: {e}")
    return findings

def scan_directory(directory, rules):
    all_findings = []
    for root, _, files in os.walk(directory):
        for file in files:
            if file.endswith(TARGET_EXTENSIONS):
                filepath = os.path.join(root, file)
                all_findings.extend(scan_file(filepath, rules))
    return all_findings

if __name__ == "__main__":
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "plugins"
    
    if not os.path.exists(target_dir):
        print(f"Ordner '{target_dir}' nicht gefunden.")
        sys.exit(1)

    rules = load_rules()
    results = scan_directory(target_dir, rules)

    if not results:
        print("✅ Keine unerwünschten Features gefunden.")
        sys.exit(0)

    print(f"⚠️ {len(results)} potenzielle Probleme gefunden:\n")
    critical_or_high = False

    for item in results:
        print(f"[{item['severity']}] {item['rule_id']} in {item['file']}:{item['line']}")
        print(f"   Beschreibung: {item['description']}")
        print(f"   Code: {item['snippet']}\n")
        if item['severity'] in ['HIGH', 'CRITICAL']:
            critical_or_high = True

    # Beendet mit Fehlercode 1, falls kritische Funde vorliegen (wichtig für GitHub Actions)
    if critical_or_high:
        sys.exit(1)
