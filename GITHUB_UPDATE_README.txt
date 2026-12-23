TADABBUR AI — SAFE GITHUB UPDATE

1. Extract this ZIP.
2. Copy ALL contents inside the Tadabbur-AI-v2 folder into your existing C:\Tadabbur Ai repository folder. Choose Replace/Overwrite. Do NOT delete the existing .git folder.
3. Keep your real API key only in the existing .env file. Do not paste it into ai_client.py or .env.example.
4. Open PowerShell in C:\Tadabbur Ai and run:

   Set-ExecutionPolicy -Scope Process Bypass
   .\UPDATE_GITHUB.ps1

5. Review the staged file list. If correct, type PUSH when prompted. The script removes the accidental tatus file, scans tracked files for Groq key patterns, amends the rejected local commit, sets the correct repository URL, and pushes.

SECURITY
- The previous push was rejected; the rejected commit is local. The script amends that commit so the detected secret is not retained in the commit being pushed.
- If your real API key was pasted into .env.example or ai_client.py, revoke it in Groq and create a new key. Store the replacement only in local .env and Streamlit Cloud App Settings > Secrets.
- Never use GitHub's secret-scanning bypass link.
