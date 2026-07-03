#!/usr/bin/env python3
"""
SOC AI Assistant
=================
A simple terminal-based chatbot to help newbies learn Security Operations
Center (SOC) concepts: SIEM, IDS/IPS, incident response, common attacks,
tools, and more.

Works out of the box (no internet / no API key needed) using a built-in
knowledge base. If you export an ANTHROPIC_API_KEY environment variable
and have the `anthropic` package installed, it will also answer
open-ended questions that aren't in the knowledge base using Claude.

Run:
    python3 soc_assistant.py

Author: You (with a little help from Claude)
"""

import os
import sys
import random
import difflib
import textwrap

# ---------------------------------------------------------------------------
# Optional colour support (falls back gracefully if colorama isn't installed)
# ---------------------------------------------------------------------------
try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    C_TITLE = Fore.CYAN + Style.BRIGHT
    C_BOT = Fore.GREEN + Style.BRIGHT
    C_USER = Fore.YELLOW
    C_INFO = Fore.MAGENTA
    C_ERR = Fore.RED
    C_RESET = Style.RESET_ALL
except ImportError:
    C_TITLE = C_BOT = C_USER = C_INFO = C_ERR = C_RESET = ""

# ---------------------------------------------------------------------------
# Optional Claude API fallback (only used if key is set + package installed)
# ---------------------------------------------------------------------------
AI_ENABLED = False
try:
    import anthropic
    if os.environ.get("ANTHROPIC_API_KEY"):
        client = anthropic.Anthropic()
        AI_ENABLED = True
except ImportError:
    pass


def ask_claude(question: str) -> str:
    """Ask the real Claude API when the question isn't in our local KB."""
    if not AI_ENABLED:
        return (
            "I don't have that in my built-in knowledge base yet, and no "
            "ANTHROPIC_API_KEY is set, so I can't look it up online.\n"
            "Try `list` to see topics I know, or set ANTHROPIC_API_KEY to "
            "unlock live AI answers for anything else."
        )
    try:
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=500,
            system=(
                "You are a friendly SOC (Security Operations Center) mentor "
                "teaching a complete beginner. Keep answers under 150 words, "
                "use simple language, avoid jargon unless you define it, and "
                "give a real-world analogy when useful."
            ),
            messages=[{"role": "user", "content": question}],
        )
        return resp.content[0].text
    except Exception as e:
        return f"(AI lookup failed: {e})"


# ---------------------------------------------------------------------------
# Knowledge base: topic -> {keywords, answer}
# ---------------------------------------------------------------------------
KB = {
    "soc": {
        "keywords": ["soc", "security operations center", "what is a soc"],
        "answer": (
            "A SOC (Security Operations Center) is a team + tech stack that "
            "monitors an organization's systems 24/7 to detect, investigate, "
            "and respond to cyber threats. Think of it as the 'control room' "
            "watching security cameras (logs & alerts) for a building "
            "(the company network)."
        ),
    },
    "siem": {
        "keywords": ["siem", "security information and event management"],
        "answer": (
            "SIEM = Security Information and Event Management. It's a tool "
            "(e.g. Splunk, QRadar, Elastic/ELK, Wazuh) that collects logs "
            "from many sources (firewalls, servers, endpoints), correlates "
            "them, and raises alerts when something looks suspicious. It's "
            "the SOC analyst's main dashboard."
        ),
    },
    "ids_ips": {
        "keywords": ["ids", "ips", "intrusion detection", "intrusion prevention", "snort", "suricata"],
        "answer": (
            "IDS (Intrusion Detection System) watches network/host traffic "
            "and ALERTS on suspicious activity but doesn't block it.\n"
            "IPS (Intrusion Prevention System) does the same detection but "
            "can actively BLOCK the traffic in real time.\n"
            "Analogy: IDS is a security camera + alarm. IPS is a guard who "
            "also shuts the door. Common tools: Snort, Suricata, Zeek."
        ),
    },
    "firewall": {
        "keywords": ["firewall", "waf", "web application firewall"],
        "answer": (
            "A firewall filters network traffic based on rules (allow/deny "
            "by IP, port, protocol). It's the first gatekeeper between "
            "trusted and untrusted networks. A WAF (Web Application "
            "Firewall) specifically protects web apps from attacks like "
            "SQL injection and XSS."
        ),
    },
    "cia_triad": {
        "keywords": ["cia triad", "confidentiality integrity availability", "cia"],
        "answer": (
            "The CIA Triad is the foundation of information security:\n"
            "  - Confidentiality: only authorized people can see the data\n"
            "  - Integrity: data isn't tampered with / stays accurate\n"
            "  - Availability: systems & data are accessible when needed\n"
            "Every security control exists to protect one or more of these."
        ),
    },
    "incident_response": {
        "keywords": ["incident response", "ir lifecycle", "picerl", "ir process"],
        "answer": (
            "Incident Response (IR) lifecycle, commonly remembered as PICERL:\n"
            "  1. Preparation - tools, playbooks, training ready beforehand\n"
            "  2. Identification - detect that an incident happened\n"
            "  3. Containment - stop it from spreading\n"
            "  4. Eradication - remove the threat (malware, backdoor, etc.)\n"
            "  5. Recovery - restore systems to normal, safely\n"
            "  6. Lessons Learned - post-incident review, improve defenses"
        ),
    },
    "mitre_attack": {
        "keywords": ["mitre attack", "mitre att&ck", "attack framework", "ttp", "tactics techniques"],
        "answer": (
            "MITRE ATT&CK is a public knowledge base of real-world attacker "
            "Tactics, Techniques, and Procedures (TTPs) - basically a "
            "matrix of 'how attackers actually operate', from initial "
            "access to exfiltration. SOC analysts use it to map alerts to "
            "known attacker behavior and understand attacker intent."
        ),
    },
    "log_analysis": {
        "keywords": ["log analysis", "logs", "log file", "syslog"],
        "answer": (
            "Log analysis = reviewing system/network/app logs to find signs "
            "of malicious activity. Key log sources: firewall logs, "
            "authentication logs (failed logins!), DNS logs, endpoint logs, "
            "web server logs. Newbie tip: always check timestamps, source "
            "IP, destination, user account, and the action performed."
        ),
    },
    "phishing": {
        "keywords": ["phishing", "spear phishing", "smishing", "vishing"],
        "answer": (
            "Phishing is a social engineering attack where an attacker "
            "tricks a user (usually via email) into clicking a malicious "
            "link, opening a malicious attachment, or giving up credentials. "
            "Spear phishing = targeted at a specific person. Smishing = via "
            "SMS. Vishing = via voice call."
        ),
    },
    "malware": {
        "keywords": ["malware", "virus", "worm", "trojan", "rootkit", "spyware"],
        "answer": (
            "Malware = malicious software. Common types:\n"
            "  - Virus: attaches to files, spreads when the file runs\n"
            "  - Worm: self-replicates across networks without user action\n"
            "  - Trojan: disguised as legit software\n"
            "  - Rootkit: hides deep in the OS to maintain stealthy access\n"
            "  - Spyware: secretly collects user data"
        ),
    },
    "ransomware": {
        "keywords": ["ransomware", "encryption attack", "lockbit", "ransom"],
        "answer": (
            "Ransomware encrypts a victim's files and demands payment "
            "(usually crypto) for the decryption key. Many modern gangs also "
            "steal data first ('double extortion') and threaten to leak it. "
            "Best defenses: offline backups, patching, EDR, and user "
            "awareness training."
        ),
    },
    "ddos": {
        "keywords": ["ddos", "dos attack", "denial of service"],
        "answer": (
            "A DoS (Denial of Service) attack floods a system with traffic "
            "so real users can't use it. A DDoS (Distributed DoS) does this "
            "from many machines at once (often a botnet), making it much "
            "harder to block since traffic comes from many different IPs."
        ),
    },
    "sql_injection": {
        "keywords": ["sql injection", "sqli"],
        "answer": (
            "SQL Injection happens when an attacker inserts malicious SQL "
            "code into an input field that isn't properly sanitized, "
            "tricking the database into running unintended commands (e.g. "
            "dumping a whole users table). Fix: parameterized queries / "
            "prepared statements, input validation."
        ),
    },
    "xss": {
        "keywords": ["xss", "cross site scripting"],
        "answer": (
            "XSS (Cross-Site Scripting) is when an attacker injects "
            "malicious JavaScript into a web page that other users then "
            "load and execute in their browser - used to steal cookies, "
            "session tokens, or hijack accounts. Fix: output encoding, "
            "Content Security Policy (CSP), input sanitization."
        ),
    },
    "mitm": {
        "keywords": ["mitm", "man in the middle", "man-in-the-middle"],
        "answer": (
            "A Man-in-the-Middle (MITM) attack is when an attacker secretly "
            "intercepts (and sometimes alters) communication between two "
            "parties who think they're talking directly to each other, e.g. "
            "on an unsecured public Wi-Fi. HTTPS/TLS is the main defense."
        ),
    },
    "encryption_hashing": {
        "keywords": ["encryption vs hashing", "hashing", "encryption", "hash"],
        "answer": (
            "Encryption is reversible: data is scrambled and can be "
            "decrypted back with a key (protects confidentiality).\n"
            "Hashing is one-way: data is turned into a fixed-size digest "
            "that can't be reversed (used for integrity checks & storing "
            "passwords, e.g. SHA-256, bcrypt)."
        ),
    },
    "soc_tiers": {
        "keywords": ["soc tiers", "tier 1", "tier 2", "tier 3", "soc analyst levels"],
        "answer": (
            "SOC analysts are usually organized in tiers:\n"
            "  - Tier 1 (Triage): monitors alerts, does initial "
            "investigation, escalates real threats\n"
            "  - Tier 2 (Incident Responder): deep dives confirmed "
            "incidents, contains & eradicates threats\n"
            "  - Tier 3 (Threat Hunter/Expert): proactively hunts hidden "
            "threats, handles advanced attacks, tunes detection rules"
        ),
    },
    "alert_triage": {
        "keywords": ["alert triage", "triage steps", "how to triage an alert"],
        "answer": (
            "Basic alert triage checklist for a newbie analyst:\n"
            "  1. What triggered the alert? (rule/signature)\n"
            "  2. Who/what is involved? (user, host, IP)\n"
            "  3. Is this normal behavior for this asset/user?\n"
            "  4. Check related logs for context (before/after event)\n"
            "  5. Determine: true positive or false positive?\n"
            "  6. If true positive -> escalate per your playbook"
        ),
    },
    "false_true_positive": {
        "keywords": ["false positive", "true positive", "false negative"],
        "answer": (
            "True Positive: an alert that correctly identifies real "
            "malicious activity.\n"
            "False Positive: an alert triggered by normal/benign activity - "
            "a 'false alarm'.\n"
            "False Negative: a real attack that did NOT trigger any alert "
            "(the most dangerous one - it slipped through undetected)."
        ),
    },
    "common_ports": {
        "keywords": ["common ports", "well known ports", "port numbers"],
        "answer": (
            "Handy ports to memorize:\n"
            "  20/21 FTP | 22 SSH | 23 Telnet | 25 SMTP | 53 DNS\n"
            "  80 HTTP | 110 POP3 | 143 IMAP | 443 HTTPS\n"
            "  3389 RDP | 3306 MySQL | 445 SMB | 389 LDAP"
        ),
    },
    "osi_model": {
        "keywords": ["osi model", "osi layers", "7 layers"],
        "answer": (
            "The OSI model has 7 layers (top to bottom):\n"
            "  7 Application, 6 Presentation, 5 Session, 4 Transport,\n"
            "  3 Network, 2 Data Link, 1 Physical\n"
            "Mnemonic: 'All People Seem To Need Data Processing'. "
            "SOC analysts mostly live at layers 3 (IP), 4 (TCP/UDP), and 7 "
            "(application-level attacks)."
        ),
    },
    "threat_intel": {
        "keywords": ["threat intelligence", "threat intel", "ioc", "indicators of compromise"],
        "answer": (
            "Threat Intelligence is information about attackers, their "
            "tools, and tactics, used to improve defense. IOCs (Indicators "
            "of Compromise) are evidence of a breach: malicious IPs, file "
            "hashes, domains, or registry keys that SOC tools check against."
        ),
    },
    "vuln_exploit_risk": {
        "keywords": ["vulnerability", "exploit", "risk", "vuln vs exploit"],
        "answer": (
            "Vulnerability: a weakness in a system (e.g. unpatched "
            "software).\n"
            "Exploit: the actual code/method used to take advantage of that "
            "vulnerability.\n"
            "Risk: the potential impact if the vulnerability is exploited, "
            "usually = Likelihood x Impact."
        ),
    },
    "edr": {
        "keywords": ["edr", "endpoint detection and response", "xdr"],
        "answer": (
            "EDR (Endpoint Detection and Response) is software installed on "
            "endpoints (laptops/servers) that monitors process activity, "
            "detects suspicious behavior, and lets analysts investigate or "
            "isolate the machine remotely. XDR extends this across email, "
            "network, and cloud too. Examples: CrowdStrike, SentinelOne, "
            "Microsoft Defender for Endpoint."
        ),
    },
    "zero_day": {
        "keywords": ["zero day", "0day", "zero-day"],
        "answer": (
            "A zero-day is a vulnerability that's unknown to the vendor (so "
            "there's 'zero days' of patch availability). Zero-day exploits "
            "are especially dangerous because there's no official fix yet "
            "when attackers start using them."
        ),
    },
    "soc_tools": {
        "keywords": ["soc tools", "tools list", "what tools does a soc use"],
        "answer": (
            "Common SOC toolkit:\n"
            "  - SIEM: Splunk, QRadar, Elastic (ELK), Wazuh, Microsoft Sentinel\n"
            "  - IDS/IPS: Snort, Suricata, Zeek\n"
            "  - EDR: CrowdStrike, SentinelOne, Defender for Endpoint\n"
            "  - Packet analysis: Wireshark, tcpdump\n"
            "  - Threat intel: VirusTotal, MISP, AlienVault OTX\n"
            "  - Ticketing/SOAR: TheHive, Splunk SOAR, Cortex XSOAR"
        ),
    },
}

# Flatten keyword -> topic map once for faster fuzzy matching
_KEYWORD_TO_TOPIC = {}
for topic, data in KB.items():
    for kw in data["keywords"]:
        _KEYWORD_TO_TOPIC[kw] = topic

ALL_KEYWORDS = list(_KEYWORD_TO_TOPIC.keys())


def find_best_match(query: str):
    """Return the KB answer text for the closest matching topic, or None."""
    q = query.lower().strip()

    # 1) direct substring match against any keyword (most reliable)
    for kw, topic in _KEYWORD_TO_TOPIC.items():
        if kw in q:
            return KB[topic]["answer"]

    # 2) fuzzy match on individual words against the keyword list
    words = q.replace("?", "").split()
    for word in words:
        close = difflib.get_close_matches(word, ALL_KEYWORDS, n=1, cutoff=0.8)
        if close:
            return KB[_KEYWORD_TO_TOPIC[close[0]]]["answer"]

    # 3) fuzzy match the whole query against the keyword list
    close = difflib.get_close_matches(q, ALL_KEYWORDS, n=1, cutoff=0.5)
    if close:
        return KB[_KEYWORD_TO_TOPIC[close[0]]]["answer"]

    return None


# ---------------------------------------------------------------------------
# Quiz mode - fun way for newbies to test themselves
# ---------------------------------------------------------------------------
def quiz_mode():
    print(f"\n{C_INFO}--- Quiz Mode --- (type 'exit' to stop anytime){C_RESET}")
    topics = list(KB.keys())
    random.shuffle(topics)
    score = 0
    total = 0
    for topic in topics[:5]:
        total += 1
        kw = KB[topic]["keywords"][0]
        print(f"\n{C_BOT}Q{total}: What do you know about '{kw}'? "
              f"(press Enter to reveal the answer){C_RESET}")
        ans = input(f"{C_USER}Your answer > {C_RESET}")
        if ans.strip().lower() == "exit":
            break
        print(f"{C_INFO}Reference answer:{C_RESET}")
        print(textwrap.indent(KB[topic]["answer"], "  "))
        got_it = input(f"{C_USER}Did you get it right? (y/n) > {C_RESET}").strip().lower()
        if got_it == "y":
            score += 1
    print(f"\n{C_INFO}Quiz done! Score: {score}/{total}{C_RESET}\n")


# ---------------------------------------------------------------------------
# Main chat loop
# ---------------------------------------------------------------------------
BANNER = r"""
   _____  ____   _____   _____  _    _       _______
  / ____|/ __ \ / ____| |  __ \| |  | |   /\|__   __|
 | (___ | |  | | |      | |__) | |__| |  /  \  | |
  \___ \| |  | | |      |  ___/|  __  | / /\ \ | |
  ____) | |__| | |____  | |    | |  | |/ ____ \| |
 |_____/ \____/ \_____| |_|    |_|  |_/_/    \_\_|

        SOC AI Assistant - learn SOC basics, fast
"""

HELP_TEXT = f"""
{C_INFO}Commands:{C_RESET}
  help          - show this help message
  list          - list all topics I know about
  quiz          - quick 5-question self-test
  clear         - clear the screen
  exit / quit   - leave the assistant

{C_INFO}Otherwise, just ask me things like:{C_RESET}
  "what is a SIEM?"
  "explain the incident response lifecycle"
  "difference between IDS and IPS"
  "what tools do SOC analysts use?"
"""


def list_topics():
    print(f"\n{C_INFO}Topics I know about:{C_RESET}")
    for topic in KB:
        print(f"  - {KB[topic]['keywords'][0]}")
    print()


def main():
    os.system("clear" if os.name == "posix" else "cls")
    print(f"{C_TITLE}{BANNER}{C_RESET}")
    ai_status = "ENABLED (live Claude fallback)" if AI_ENABLED else "disabled (offline mode - built-in KB only)"
    print(f"{C_INFO}AI fallback: {ai_status}{C_RESET}")
    print(HELP_TEXT)

    while True:
        try:
            query = input(f"{C_USER}You > {C_RESET}").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{C_BOT}Stay safe out there. Goodbye!{C_RESET}")
            break

        if not query:
            continue

        cmd = query.lower()
        if cmd in ("exit", "quit"):
            print(f"{C_BOT}Stay safe out there. Goodbye!{C_RESET}")
            break
        elif cmd == "help":
            print(HELP_TEXT)
            continue
        elif cmd == "list":
            list_topics()
            continue
        elif cmd == "quiz":
            quiz_mode()
            continue
        elif cmd == "clear":
            os.system("clear" if os.name == "posix" else "cls")
            continue

        answer = find_best_match(query)
        if answer is None:
            print(f"{C_BOT}Bot >{C_RESET} Hmm, not in my local knowledge base. Checking AI...")
            answer = ask_claude(query)

        print(f"{C_BOT}Bot >{C_RESET} {answer}\n")


if __name__ == "__main__":
    main()

