"""Read-only GitHub importer for an explicitly approved company account and repository."""
import os, json, re, base64, hashlib, hmac, time, secrets
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import quote, urlsplit, urlencode
from urllib.error import HTTPError, URLError

PROJECT = 'archiv-minions'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None
opener = build_opener(NoRedirect())

def get_json(url, token, github=False):
    headers = {'Authorization':'Bearer '+token, 'Accept':'application/json'}
    if github:
        headers.update({'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'ARCHIV-company-import'})
    if github and '/contents/' in url: headers['Accept']='application/vnd.github.object+json'
    with opener.open(Request(url, headers=headers), timeout=20) as r:
        raw = r.read(4_000_001)
        if len(raw)>4_000_000: raise ValueError('Source response too large.')
        return json.loads(raw)

# Explicitly selected documents and source files; never list hidden/credential-like paths.
BINARY_EXT={'pdf':'pdf','png':'image','jpg':'image','jpeg':'image'}
TEXT_EXT={'md','rst','txt','csv','py','js','ts','jsx','tsx','java','c','h','cpp','hpp','go','rs','sql','html','css','sh','rb','swift','kt','cs','php'}
def file_kind(path):
    if not isinstance(path,str) or len(path)>300 or not re.fullmatch(r'[\w./ ()-]+',path,re.ASCII): return ''
    parts=path.split('/')
    if any(not p or p.startswith('.') or p.lower() in {'node_modules','vendor','dist','build','secrets','credentials'} for p in parts): return ''
    if re.search(r'(^|[/_.-])(secret|secrets|credential|credentials|password|passwd|token|tokens|private[-_]?key|service[-_]?account)([/_.-]|$)',path,re.I): return ''
    ext=parts[-1].rsplit('.',1)[-1].lower()
    if ext in BINARY_EXT:return BINARY_EXT[ext]
    if ext in TEXT_EXT or parts[-1].lower() in {'readme','changelog','contributing','architecture','design'}:return 'text'
    return ''
def allowed_doc(path): return bool(file_kind(path))
def file_limit(path):return 2*1024*1024 if file_kind(path) in ('pdf','image') else 150000

def short(v,n): return str(v or '')[:n]
def issue_item(x, repo):
    n=int(x['number']); kind='pr' if 'pull_request' in x else 'issue'
    return {'kind':kind,'key':str(n),'title':short(x.get('title'),200),'state':x.get('state',''),'version':short(x.get('updated_at'),50),'url':f'https://github.com/{repo}/{"pull" if kind=="pr" else "issues"}/{n}'}

def with_id(item,repo):
    item['id']='github_'+hashlib.sha256((repo.lower()+'\n'+item['kind']+'\n'+item['key']).encode()).hexdigest(); item['repo']=repo
    return item

def dispatch(data, repo, token, fetch=get_json):
    base='https://api.github.com/repos/'+repo
    def gh(path): return fetch(base+path, token, True)
    action=data.get('action')
    if action=='scan':
        docs=dispatch({'action':'list','kind':'docs'},repo,token,fetch)
        issues=dispatch({'action':'list','kind':'issues','page':1},repo,token,fetch)
        return {'repo':repo,'items':docs['items'][:20]+issues['items'][:10]}
    if action=='list':
        kind=data.get('kind')
        if kind=='issues':
            page=data.get('page',1)
            if type(page) is not int or not 1<=page<=10: raise ValueError('Invalid page.')
            items=gh('/issues?'+urlencode({'state':'all','sort':'updated','direction':'desc','per_page':20,'page':page}))
            return {'repo':repo,'items':[with_id(issue_item(x,repo),repo) for x in items],'more':len(items)==20 and page<10}
        if kind=='docs':
            meta=gh(''); branch=meta['default_branch']; tree=gh('/git/trees/'+quote(branch,safe='')+'?recursive=1')
            candidates=[x for x in tree.get('tree',[]) if x.get('type')=='blob' and x.get('mode') in ('100644','100755') and allowed_doc(x.get('path')) and x.get('size',0)<=file_limit(x.get('path'))]
            return {'repo':repo,'items':[with_id({'kind':'doc','key':x['path'],'title':x['path'],'fileKind':file_kind(x['path']),'version':x.get('sha',''),'url':f'https://github.com/{repo}/blob/{quote(branch,safe="")}/{quote(x["path"])}'},repo) for x in candidates[:100]],'limited':bool(tree.get('truncated') or len(candidates)>100)}
        raise ValueError('Invalid source kind.')
    if action!='preview': raise ValueError('Invalid action.')
    kind,key=data.get('kind'),data.get('key')
    if kind=='doc' and allowed_doc(key):
        x=gh('/contents/'+quote(key,safe='/'))
        if x.get('type')!='file' or not 0<x.get('size',0)<=file_limit(key): raise ValueError('Unsupported or oversized document.')
        if x.get('encoding')!='base64':
            sha=x.get('sha','')
            if not re.fullmatch(r'[a-f0-9]{40}',sha):raise ValueError('Invalid blob.')
            blob=gh('/git/blobs/'+sha)
            if blob.get('encoding')!='base64':raise ValueError('Unsupported blob.')
            content=blob.get('content','')
        else:content=x.get('content','')
        raw=base64.b64decode(content)
        if not raw or len(raw)>file_limit(key):raise ValueError('Oversized file.')
        item={'kind':'doc','key':key,'title':key,'url':x.get('html_url',''),'version':x.get('sha',''),'fileKind':file_kind(key),'truncated':False}
        if item['fileKind']=='text':
            text=raw.decode('utf-8-sig',errors='replace')
            if '\0' in text:raise ValueError('Not a text file.')
            item.update(text=text[:60000],truncated=len(text)>60000)
        else:item.update(binary=base64.b64encode(raw).decode('ascii'))
    elif kind in ('issue','pr') and isinstance(key,str) and re.fullmatch(r'[1-9][0-9]{0,9}',key):
        x=gh('/issues/'+key); item=issue_item(x,repo)
        if item['kind']!=kind: raise ValueError('Source type changed. Refresh the list.')
        comments=gh('/issues/'+key+'/comments?per_page=20')
        body=short(x.get('body'),30000)
        lines=[f'{kind.upper()} #{key}: '+item['title'],'State: '+short(x.get('state'),30),'Updated: '+short(x.get('updated_at'),50),'Author: '+short((x.get('user') or {}).get('login'),100),body]
        for c in comments[:20]: lines.append('Comment by '+short((c.get('user') or {}).get('login'),100)+' ('+short(c.get('created_at'),50)+'):\n'+short(c.get('body'),4000))
        raw='\n\n'.join(lines); item.update(text=raw[:60000],truncated=len(raw)>60000 or len(x.get('body') or '')>30000 or x.get('comments',0)>len(comments) or any(len(c.get('body') or '')>4000 for c in comments))
    else: raise ValueError('Unsupported source.')
    item['id']='github_'+hashlib.sha256((repo.lower()+'\n'+kind+'\n'+key).encode()).hexdigest()
    item['repo']=repo
    return item

def pack(data, secret):
    body=base64.urlsafe_b64encode(json.dumps(data,separators=(',',':')).encode()).decode().rstrip('=')
    return body+'.'+hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest()

def unpack(value, secret, uid, kind):
    body,sig=value.split('.',1)
    if not hmac.compare_digest(sig,hmac.new(secret.encode(),body.encode(),hashlib.sha256).hexdigest()): raise ValueError('Invalid session.')
    data=json.loads(base64.urlsafe_b64decode(body+'='*(-len(body)%4)))
    if data.get('uid')!=uid or data.get('kind')!=kind or data.get('exp',0)<time.time(): raise ValueError('Session expired or invalid. Reconnect GitHub.')
    return data

def oauth_post(path,params):
    req=Request('https://github.com/login/oauth/'+path,data=urlencode(params).encode(),headers={'Accept':'application/json','Content-Type':'application/x-www-form-urlencoded'},method='POST')
    with opener.open(req,timeout=20) as r: return json.load(r)

def list_repositories(token,fetch=get_json):
    def gh(path): return fetch('https://api.github.com'+path,token,True)
    repos={}; limited=False
    for page in range(1,6):
        installs=gh('/user/installations?per_page=100&page='+str(page)).get('installations',[])
        for ins in installs:
            iid=int(ins['id'])
            if ins.get('suspended_at'): continue
            for rp in range(1,6):
                results=gh(f'/user/installations/{iid}/repositories?per_page=100&page={rp}').get('repositories',[])
                for repo in results:
                    name=repo.get('full_name','')
                    if re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',name) and all(x not in ('.','..') for x in name.split('/')):
                        repos[name.lower()]={'name':name,'private':bool(repo.get('private'))}
                if len(results)<100: break
                if rp==5: limited=True
            if len(repos)>=500: return list(repos.values())[:500],True
        if len(installs)<100: break
        if page==5: limited=True
    return sorted(repos.values(),key=lambda x:x['name'].lower()),limited

def company_uid(auth):
    # Firestore verifies the token and the approved verified Google email.
    cfg=get_json('https://firestore.googleapis.com/v1/projects/'+PROJECT+'/databases/(default)/documents/config/emailImport',auth)
    if not cfg.get('fields',{}).get('companyEmail',{}).get('stringValue'): raise ValueError('Company account not configured.')
    part=auth.split('.')[1]; claims=json.loads(base64.urlsafe_b64decode(part+'='*(-len(part)%4)))
    if claims.get('aud')!=PROJECT or not claims.get('sub'): raise ValueError('Invalid Firebase account.')
    return claims['sub']

class handler(BaseHTTPRequestHandler):
    def send_json(self,status,data):
        raw=json.dumps(data).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def error(self,status,message): self.send_json(status,{'error':{'message':message}})
    def do_POST(self):
        origin=self.headers.get('Origin',''); auth=self.headers.get('Authorization','')
        if not origin or urlsplit(origin).netloc.lower()!=self.headers.get('Host','').lower(): return self.error(403,'Use the ARCHIV website.')
        if not auth.startswith('Bearer ') or len(auth)>12000: return self.error(401,'Sign in first.')
        try: uid=company_uid(auth[7:])
        except (HTTPError,URLError,TimeoutError,ValueError,KeyError,IndexError,TypeError): return self.error(403,'Approved company account required or configuration unavailable.')
        client=os.environ.get('GITHUB_APP_CLIENT_ID','').strip(); secret=os.environ.get('GITHUB_APP_CLIENT_SECRET','').strip(); slug=os.environ.get('GITHUB_APP_SLUG','').strip(); callback=os.environ.get('GITHUB_APP_CALLBACK','https://archiv-online.vercel.app/github-callback.html').strip()
        if not client or not secret or not re.fullmatch(r'[a-zA-Z0-9-]+',slug): return self.error(503,'Configure GitHub App Client ID, Client Secret and Slug in Vercel.')
        if origin != callback.rsplit('/',1)[0] or not callback.startswith('https://'): return self.error(403,'Use the production URL registered in GitHub App settings.')
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=18000: raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(n)); action=data.get('action')
            if action=='start':
                challenge=data.get('challenge','')
                if not re.fullmatch(r'[A-Za-z0-9_-]{43}',challenge): raise ValueError('Invalid PKCE challenge.')
                state=pack({'uid':uid,'kind':'oauth','exp':time.time()+600,'nonce':secrets.token_urlsafe(18),'challenge':challenge},secret)
                self.send_json(200,{'state':state,'url':'https://github.com/login/oauth/authorize?'+urlencode({'client_id':client,'redirect_uri':callback,'state':state,'code_challenge':challenge,'code_challenge_method':'S256'}),'installUrl':'https://github.com/apps/'+slug+'/installations/new'});return
            if action=='exchange':
                flow=unpack(data.get('state',''),secret,uid,'oauth'); verifier=data.get('verifier','');code=data.get('code','')
                if not re.fullmatch(r'[A-Za-z0-9_-]{43,128}',verifier) or not isinstance(code,str) or not 1<=len(code)<=200: raise ValueError('Invalid OAuth exchange.')
                actual=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
                if actual!=flow['challenge']: raise ValueError('OAuth verification failed.')
                result=oauth_post('access_token',{'client_id':client,'client_secret':secret,'code':code,'redirect_uri':callback,'code_verifier':verifier})
                token=result.get('access_token','')
                if not token.startswith('ghu_'): raise ValueError('GitHub authorization failed. Try again.')
                session=pack({'uid':uid,'kind':'session','token':token,'exp':time.time()+min(28800,int(result.get('expires_in') or 28800))},secret)
                profile=get_json('https://api.github.com/user',token,True)
                self.send_json(200,{'session':session,'login':profile.get('login',''),'installUrl':'https://github.com/apps/'+slug+'/installations/new'});return
            try: token=unpack(data.get('session',''),secret,uid,'session')['token']
            except (ValueError,KeyError,TypeError,AttributeError): return self.error(401,'GitHub session expired or invalid. Reconnect GitHub.')
            repos,limited=list_repositories(token)
            if action=='repos': self.send_json(200,{'repos':repos,'limited':limited,'installUrl':'https://github.com/apps/'+slug+'/installations/new'});return
            repo=next((r['name'] for r in repos if r['name']==data.get('repo')),None)
            if not repo: return self.error(403,'Repository not authorized. Refresh installed repositories.')
            self.send_json(200,dispatch(data,repo,token))
        except HTTPError as e: self.error(e.code if e.code in (401,403,404,429) else 502,'GitHub request failed (HTTP '+str(e.code)+'). Reconnect or check permissions/rate limits.')
        except (URLError,TimeoutError): self.error(502,'GitHub connection failed.')
        except (ValueError,KeyError,TypeError,AttributeError,IndexError): self.error(400,'Invalid GitHub request, source or expired authorization. Reconnect and try again.')
