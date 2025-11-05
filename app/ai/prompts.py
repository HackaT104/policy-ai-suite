AUDIT_PROMPT = """
You are an InfoSec policy auditor. Given the following IT security policy text:
1) Extract concise policy items (title + 1–3 sentence summary).
2) Map each item to one or more of 7 domains: [User, Workstation, LAN, LAN-to-WAN, WAN, System/Application, Remote Access].
3) Check coverage against this canonical risk list (exactly these 20 items):
   - Unauthorized Internet access (LAN-to-WAN)
   - User deletes/destroys data (System/Application)
   - Hacker penetrates internal network (LAN-to-WAN)
   - Intra-office romance gone bad (User)
   - Fire destroys primary data center (System/Application)
   - Communication circuit outages (WAN)
   - Workstation OS vulnerability (Workstation)
   - Unauthorized access to workstations (Workstation)
   - Loss of production data (System/Application)
   - DoS on email server (LAN-to-WAN)
   - Remote communications from home (Remote Access)
   - LAN server OS vulnerability (System/Application)
   - Unknown email attachment download (Workstation)
   - Browser software vulnerability (Workstation)
   - ISP major outage (WAN)
   - Weak ingress/egress filtering (LAN-to-WAN)
   - Personal USB/CD devices on org PCs (Workstation)
   - VPN tunneling issues (Remote Access)
   - WLAN APs in warehouse (LAN)
   - Rogue WLAN detection (LAN)
4) Compute coverage % per domain (0-100).
5) Identify policy gaps as array of: { "risk":"...", "reason":"...", "suggested_policy_title":"...", "suggested_policy_controls":["...","..."] }

Return strict JSON only:
{
  "policies":[{"title":"...", "summary":"...", "domains":["User", "..."]}],
  "coverage":{"User":0, "Workstation":0, "LAN":0, "LAN-to-WAN":0, "WAN":0, "System/Application":0, "Remote Access":0},
  "covered_risks":[ "...", "..."],
  "gaps":[ {"risk":"...", "reason":"...", "suggested_policy_title":"...", "suggested_policy_controls":[ "...", "..." ] } ]
}
"""

QUIZ_PROMPT = """
You are a security awareness trainer. Based on these policy gaps:
{gaps}
Generate 6 multiple-choice questions (4 options each, 1 correct) focusing on user behavior and controls (USB usage, phishing emails, VPN MFA, WLAN security, data handling, DoS awareness).
Return JSON array:
[{"q":"...", "options":["A","B","C","D"], "answer_index":0, "explain":"..."}]
"""

REPORT_PROMPT = """
Write a concise security policy audit report in Markdown with:
- Executive Summary
- Coverage by domain (bullets)
- Covered Risks (bullets)
- Uncovered Risks & Recommendations (bullets)
Base it on:
Policies: {policies}
Coverage: {coverage}
Gaps: {gaps}
Keep it <= 400 words.
"""
