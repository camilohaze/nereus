import os, sys, json, requests, time

ALERTMGR = os.environ.get('ALERTMANAGER_URL','http://localhost:9093')

def silence(service, duration='2h', comment='auto-silence', author='nereus'):
    payload = {
      "matchers": [{"name":"service","value":service,"isRegex":False}],
      "startsAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
      "endsAt":   time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time()+3600*int(duration.rstrip('h')))),
      "createdBy": author,
      "comment": comment
    }
    r = requests.post(f"{ALERTMGR}/api/v2/silences", json=payload, timeout=10)
    r.raise_for_status()
    print(r.json())

if __name__=='__main__':
    if len(sys.argv)<2:
        print("usage: silence_cli.py <service> [duration_h]"); sys.exit(1)
    dur = sys.argv[2] if len(sys.argv)>2 else '2h'
    silence(sys.argv[1], dur)
