"""ARCHIV's hosted inference proxy, adapted from archiv_local.py."""
import json
import base64
from urllib.parse import urlencode, quote
import os
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit

UPSTREAM = 'https://api.prod.adaptionlabs.ai/api/v1/responses'
MODEL = 'gemma-4-26b-a4b-it'
REASONING_MODEL = 'gemma-4-31b-it'
MAX_BODY = 256_000
FIREBASE_WEB_API_KEY = 'AIzaSyAtmkCC2d7ms-vno4OHue_K9NwZDGP0pvM'
FIREBASE_PROJECT = "archiv-minions"

class handler(BaseHTTPRequestHandler):
    def send_body(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(data)

    def error_json(self, status, message):
        self.send_body(status, json.dumps({'error': {'message': message}}).encode())

    def do_GET(self):
        self.send_body(200, json.dumps({'service': 'ARCHIV AI proxy', 'configured': bool(os.environ.get('ADAPTION_API_KEY', '').strip())}).encode())

    def verify_firebase_user(self):
        auth = self.headers.get('Authorization', '')
        if not auth.startswith('Bearer ') or len(auth) > 12000:
            return 401, 'Sign in with Firebase first.'
        token = auth[7:]
        # Google validates the token; decoded claims alone are never trusted.
        try:
            part = token.split('.')[1]
            claims = json.loads(base64.urlsafe_b64decode(part + '=' * (-len(part) % 4)))
            if claims.get('aud') != FIREBASE_PROJECT or claims.get('iss') != 'https://securetoken.google.com/' + FIREBASE_PROJECT or claims.get('firebase', {}).get('sign_in_provider') != 'google.com':
                return 401, 'Invalid Firebase sign-in.'
        except (ValueError, IndexError, TypeError, AttributeError):
            return 401, 'Invalid Firebase sign-in.'
        lookup = Request('https://identitytoolkit.googleapis.com/v1/accounts:lookup?' + urlencode({'key': FIREBASE_WEB_API_KEY}), data=json.dumps({'idToken':token}).encode(), headers={'Content-Type':'application/json'}, method='POST')
        try:
            with urlopen(lookup, timeout=10) as response:
                users = json.load(response).get('users', [])
            if len(users) != 1 or users[0].get('localId') != claims.get('sub') or not claims.get('sub') or users[0].get('disabled'):
                return 401, 'Invalid Firebase account.'
        except HTTPError as exc:
            return (401, 'Firebase session expired or invalid.') if exc.code in (400,401,403) else (503,'Firebase verification unavailable.')
        except (URLError, TimeoutError, ValueError, TypeError):
            return 503, 'Firebase verification unavailable.'
        # The same Firebase token must be allowed to read an active role record.
        # Firestore validates the ID token and rules; no service-account bypass.
        email = users[0].get('email', '')
        if not email or not users[0].get('emailVerified') or email != claims.get('email'):
            return 403, 'A verified Google email is required.'
        base = 'https://firestore.googleapis.com/v1/projects/' + FIREBASE_PROJECT + '/databases/(default)/documents/'
        def read_doc(path):
            req = Request(base + path, headers={'Authorization': 'Bearer ' + token, 'Accept':'application/json'})
            try:
                with urlopen(req, timeout=10) as response:
                    return json.load(response).get('fields', {})
            except HTTPError as exc:
                if exc.code in (403,404): return {}
                raise
        try:
            root = read_doc('config/teamAdmin')
            if root.get('email', {}).get('stringValue') == email:
                return 200, ''
            member = read_doc('accessMembers/' + quote(email, safe=''))
            if member.get('email', {}).get('stringValue') == email and member.get('role', {}).get('stringValue') in ('admin','editor','viewer'):
                return 200, ''
            return 403, 'ARCHIV access has not been approved or was revoked.'
        except (HTTPError, URLError, TimeoutError, ValueError, TypeError, AttributeError):
            return 503, 'Access verification unavailable.'

    def do_POST(self):
        # Browser cross-site requests are rejected; Firebase token verification follows.
        origin = self.headers.get('Origin', '')
        if not origin or urlsplit(origin).netloc.lower() != self.headers.get('Host', '').lower():
            return self.error_json(403, 'Use the ARCHIV website on this same host.')
        status, message = self.verify_firebase_user()
        if status != 200:
            return self.error_json(status, message)
        key = os.environ.get('ADAPTION_API_KEY', '').strip()
        if not key:
            return self.error_json(503, 'Configure ADAPTION_API_KEY in Vercel and redeploy.')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_BODY:
                return self.error_json(413, 'Invalid or excessive request size.')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or not isinstance(data.get('input'), list) or not data['input']:
                return self.error_json(400, 'Expected a nonempty input array.')
            payload = {k: data[k] for k in ('input', 'instructions') if k in data}
            deep = data.get('mode') == 'reasoning'
            model = os.environ.get('ADAPTION_REASONING_MODEL', REASONING_MODEL).strip() if deep else MODEL
            payload.update(model=model, max_output_tokens=max(1, min(1600 if deep else 500, int(data.get('max_output_tokens', 500)))), store=False, agentic_memory=False, self_improvement=False)
        except (ValueError, TypeError, OverflowError):
            return self.error_json(400, 'Invalid request JSON.')
        request = Request(UPSTREAM, data=json.dumps(payload).encode(), headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}, method='POST')
        try:
            with urlopen(request, timeout=100) as response:
                self.send_body(response.status, response.read())
        except HTTPError as exc:
            self.send_body(exc.code, exc.read())
        except (URLError, TimeoutError):
            self.error_json(502, 'Could not connect to Adaption.')
