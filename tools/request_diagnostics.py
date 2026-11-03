"""Bounded local evidence for actual failed WCL responses, never cached failures."""
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import threading
from urllib.parse import parse_qs, urlsplit
import uuid

MAX_BYTES=5*1024*1024
BACKUPS=3
_active=ContextVar('wcl_request_diagnostics',default=None)
_lock=threading.RLock()
_skip_codes={'RATE_LIMITED','THROTTLED','TOO_MANY_REQUESTS','NOT_FOUND','CHARACTER_NOT_FOUND'}
_secret_keys=r'access[_-]?token|refresh[_-]?token|client[_-]?secret|secret(?:[_-]?token)?|authorization|password|cookie|code_verifier'


@contextmanager
def request_scope(path=None,version='',stage='profile'):
    token=_active.set(dict(path=Path(path),version=str(version)[:64],stage=stage,last=None) if path else None)
    try:
        yield
    finally:
        _active.reset(token)


def _redactor(headers,body):
    secrets=[]
    for key,value in headers.items():
        if key.casefold() in {'authorization','cookie'} and isinstance(value,str):
            secrets.extend((value,value.split(' ',1)[-1]))
    try:
        form=parse_qs(body.decode('utf-8'))
        for key in ('client_secret','access_token','refresh_token','code','code_verifier'):
            secrets.extend(form.get(key,[]))
    except (AttributeError,UnicodeError,ValueError):pass
    def redact(value,limit=8192):
        text=str(value)
        for secret in sorted(set(secrets),key=len,reverse=True):
            if secret:text=text.replace(secret,'<REDACTED>')
        text=re.sub(r'(?i)\b(?:Bearer|Basic)\s+[A-Za-z0-9+/_.=~-]+','<REDACTED>',text)
        text=re.sub(r'(?i)(["\']?(?:'+_secret_keys+r')["\']?\s*[:=]\s*)(?:"[^"]*"|\'[^\']*\'|[^\s,;}]+)',r'\1<REDACTED>',text)
        return text[:limit]
    return redact


def _shape(value,redact,depth=0):
    if depth>=5:return type(value).__name__
    if isinstance(value,dict):
        # Field names and types suffice for malformed successful responses.
        return {redact(key,80):_shape(child,redact,depth+1) for key,child in list(value.items())[:40]}
    if isinstance(value,list):return dict(type='list',length=len(value),sample=[_shape(x,redact,depth+1) for x in value[:2]])
    return type(value).__name__


def _preview(value,redact,budget=None,depth=0):
    budget=budget if budget is not None else [131072]
    if depth>=10 or budget[0]<=0:return '<TRUNCATED>'
    if isinstance(value,dict):
        result={}
        for key,child in list(value.items())[:64]:
            if budget[0]<=0:break
            safe_key=redact(key,128)
            budget[0]-=len(safe_key)
            if re.fullmatch(_secret_keys+'|token|headers|cookies',str(key),re.I):
                result[safe_key]='<REDACTED>'
            elif str(key).casefold() in {'exception','stacktrace','stack'}:
                result[safe_key]='<OMITTED>'
            else:result[safe_key]=_preview(child,redact,budget,depth+1)
        return result
    if isinstance(value,list):return [_preview(x,redact,budget,depth+1) for x in value[:32] if budget[0]>0]
    if isinstance(value,str):
        text=redact(value,min(32768,max(0,budget[0])))
        budget[0]-=len(text)
        return text
    if value is None or type(value) in (int,bool):return value
    if type(value) is float:return value if math.isfinite(value) else '<NONFINITE>'
    return type(value).__name__


def _errors(data,redact):
    rows=data.get('errors') if isinstance(data,dict) else None
    if not rows:return []
    if not isinstance(rows,list):return [dict(category='invalid_graphql_errors_shape')]
    result=[]
    for row in rows[:32]:
        if not isinstance(row,dict):
            result.append(dict(category='invalid_graphql_error_shape'));continue
        ext=row.get('extensions')
        code=ext.get('code') if isinstance(ext,dict) else None
        path=row.get('path')
        message=row.get('message')
        lower=message.casefold().strip().rstrip('.') if isinstance(message,str) else ''
        local=(isinstance(path,list) and len(path)>=2 and path[0]=='characterData'
               and isinstance(path[1],str) and (path[1]=='character' or re.fullmatch(r'c[0-9]+',path[1])))
        if isinstance(code,str) and (code in _skip_codes or code=='FORBIDDEN' and local):continue
        if not code and (lower=='character not found' or re.fullmatch(r'(?:rate limit (?:exceeded|reached)|too many requests|(?:api )?quota (?:exceeded|exhausted)|(?:wcl )?api budget is low)',lower)):continue
        if local and ('rankings hidden' in lower or 'permission to see this character' in lower):continue
        item=dict(category='graphql')
        if isinstance(code,str):item['code']=redact(code,128)
        if isinstance(message,str):item['message']=redact(message)
        if isinstance(path,list):item['path']=[redact(x,128) if isinstance(x,str) else x for x in path[:12] if isinstance(x,(str,int)) and not isinstance(x,bool)]
        locations=row.get('locations')
        if isinstance(locations,list):
            item['locations']=[{k:v for k,v in x.items() if k in {'line','column'} and type(v) is int} for x in locations[:8] if isinstance(x,dict)]
        result.append(item)
    return result


def _append(trace,event):
    if trace['logged']:return
    trace['logged']=True
    try:
        path=trace['path']
        preview=json.dumps(_preview(trace['data'],trace['redact']),ensure_ascii=False,allow_nan=False)
        event['response']['body_preview']=preview[:65536]
        event['response']['body_preview_limited']=True
        line=json.dumps(event,ensure_ascii=False,allow_nan=False)+'\n'
        encoded=line.encode('utf-8')
        with _lock:
            path.parent.mkdir(parents=True,exist_ok=True)
            if path.exists() and path.stat().st_size+len(encoded)>MAX_BYTES:
                oldest=path.with_name(path.name+'.'+str(BACKUPS))
                oldest.unlink(missing_ok=True)
                for i in range(BACKUPS-1,0,-1):
                    previous=path.with_name(path.name+'.'+str(i))
                    if previous.exists():previous.replace(path.with_name(path.name+'.'+str(i+1)))
                path.replace(path.with_name(path.name+'.1'))
            with path.open('ab') as stream:stream.write(encoded)
    except (OSError,ValueError,TypeError):
        pass  # Diagnostics must never replace the request's result.


def note_response(url,body,headers,data,status=200,response_headers=None,seconds=0,*,malformed_json=False,parse_error=None,simulated=False):
    scope=_active.get()
    if scope is None:return
    try:
        endpoint=urlsplit(url)
        if endpoint.hostname not in {'www.warcraftlogs.com','warcraftlogs.com'} or endpoint.path not in {'/api/v2/client','/api/v2/user','/oauth/token'}:return
        redact=_redactor(headers,body)
        request=dict(endpoint=endpoint.path)
        if endpoint.path.startswith('/api/'):
            try:
                payload=json.loads(body)
                query=payload.get('query')
                if isinstance(query,str):
                    request['query']=redact(query,32768)
                    request['query_sha256']=hashlib.sha256(query.encode('utf-8')).hexdigest()
                variables=payload.get('variables')
                allowed={'id','name','slug','region','zone','spec','verifyRealm','includeHealing'}
                if isinstance(variables,dict):request['variables']={key:redact(value,256) if isinstance(value,str) else value for key,value in variables.items() if key in allowed and (value is None or type(value) in (str,int,float,bool))}
            except (ValueError,TypeError,AttributeError):pass
        event=dict(format=1,id=uuid.uuid4().hex,time_utc=datetime.now(timezone.utc).isoformat(),
                   companion_version=scope['version'],stage=scope['stage'],request=request,
                   response=dict(http_status=status,seconds=round(max(0,seconds),3),shape=_shape(data,redact)))
        response_headers=response_headers or {}
        for name in ('Content-Type','X-Request-ID','X-Correlation-ID','CF-Ray'):
            value=response_headers.get(name)
            if isinstance(value,str):event['response'][name.lower()]=redact(value,256)
        quota=(data.get('data') or {}).get('rateLimitData') if isinstance(data,dict) and isinstance(data.get('data'),dict) else None
        if isinstance(quota,dict):
            event['response']['quota']={key:value for key,value in quota.items() if key in {'limitPerHour','pointsSpentThisHour','pointsResetIn'} and type(value) in (int,float) and math.isfinite(value)}
        if simulated:event['simulated']=True
        trace=dict(path=scope['path'],event=event,redact=redact,data=data,logged=False)
        scope['last']=trace
        errors=_errors(data,redact)
        if status in {408,429,504}:return
        if malformed_json:
            errors=[dict(category='invalid_json')]
            if parse_error is not None:
                errors[0]['exception_type']=type(parse_error).__name__
                for key in ('msg','lineno','colno','pos'):
                    value=getattr(parse_error,key,None)
                    if type(value) is int:errors[0][key]=value
                    elif isinstance(value,str):errors[0][key]=redact(value,256)
                if endpoint.path.startswith('/api/'):
                    sample=getattr(parse_error,'doc',None)
                    if isinstance(sample,str):errors[0]['body_start']=redact(sample,2048)
        elif status>=400 and not errors:
            # Do not turn an explicitly noncritical GraphQL response into an HTTP event.
            if isinstance(data,dict) and data.get('errors'):return
            errors=[dict(category='http_error')]
        if errors:
            event['errors']=errors
            auth_codes={'UNAUTHENTICATED','INVALID_TOKEN','FORBIDDEN'}
            event['level']='warning' if status in {401,403} or all(row.get('code') in auth_codes for row in errors) else 'error'
            _append(trace,event)
    except (ValueError,TypeError,AttributeError,OverflowError):
        pass


def invalid_response(data,error):
    """Called only while validating a freshly returned WCL payload."""
    scope=_active.get()
    trace=scope and scope['last']
    if not trace or trace['logged'] or trace['data'] is not data:return
    event=trace['event']
    event['level']='error'
    event['errors']=[dict(category='invalid_response_shape',exception_type=type(error).__name__,message=trace['redact'](error))]
    _append(trace,event)


def export_recent(path,max_bytes=1024*1024,max_entries=20):
    """Copy complete recent records, newest files first; never accept a UI path."""
    path=Path(path)
    selected=[]
    size=0
    record_limit=max(0,max_bytes-128)  # Reserve room for the export header.
    if not record_limit:return None
    with _lock:
        for index in range(BACKUPS+1):
            source=path if index==0 else path.with_name(path.name+'.'+str(index))
            try:
                with source.open('rb') as stream:
                    stream.seek(0,2)
                    length=stream.tell()
                    start=max(0,length-max_bytes)
                    stream.seek(start)
                    data=stream.read(max_bytes)
            except FileNotFoundError:continue
            lines=data.splitlines()
            if start:lines=lines[1:]  # The first line may start mid-record.
            for line in reversed(lines):
                try:
                    record=json.loads(line)
                except (ValueError,UnicodeError):continue
                if not isinstance(record,dict) or record.get('format')!=1 or not record.get('errors'):continue
                if size+len(line)+1>record_limit:return _export_text(selected)
                selected.append(line.decode('utf-8'))
                size+=len(line)+1
                if len(selected)>=max_entries:return _export_text(selected)
    return _export_text(selected)


def _export_text(records):
    if not records:return None
    return '# MPlusLogs WCL request diagnostics: latest '+str(len(records))+' records\n'+'\n'.join(reversed(records))+'\n'
