"""Script CLI per autorizzare un account Google Calendar via OAuth2 e salvare il refresh token."""
import argparse, json, os
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

# Parsing degli argomenti da riga di comando (--credentials e --account)
p=argparse.ArgumentParser(); p.add_argument('--credentials',default='credentials.json'); p.add_argument('--account',default='personal'); args=p.parse_args()
if not args.account.isalnum(): p.error('account: solo lettere e numeri')

# Avvio del flusso OAuth2 locale in sola lettura per ottenere un refresh_token offline
flow=InstalledAppFlow.from_client_secrets_file(args.credentials,['https://www.googleapis.com/auth/calendar.readonly'])
creds=flow.run_local_server(port=0,access_type='offline',prompt='consent')
if not creds.refresh_token: raise RuntimeError('Refresh token mancante')

# Salvataggio protetto delle credenziali in accounts/<account>.json (permessi 0600)
path=Path('accounts')/(args.account+'.json'); path.parent.mkdir(mode=0o700,exist_ok=True)
fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as f: f.write(creds.to_json())
os.chmod(path,0o600)
print(path)
