"""Optional loopback Watchdog transport; no automatic telemetry."""
import json
from http.client import HTTPConnection, HTTPException
from urllib.parse import urlsplit
import uuid
import datetime
import hashlib
import socket
import threading
import time

DEFAULT_WATCHDOG_URL = 'http://127.0.0.1:7700'
WATCHDOG_TIMEOUT_SECONDS = 5

def loopback_url(value):
    p=urlsplit(value)
    if p.scheme!='http' or p.hostname not in ('127.0.0.1','::1') or p.username is not None or p.password is not None or p.query or p.fragment:
        raise ValueError('Use literal loopback HTTP without credentials, query or fragment')
    host = '[::1]' if p.hostname == '::1' else p.hostname
    port = p.port
    return f'http://{host}' + (f':{port}' if port not in (None, 80) else '')

def read_response(base, path, body, headers):
    deadline = time.monotonic() + WATCHDOG_TIMEOUT_SECONDS
    origin = urlsplit(base)
    connection = HTTPConnection(origin.hostname, origin.port, timeout=WATCHDOG_TIMEOUT_SECONDS)
    timer = None
    expired = threading.Event()
    try:
        connection.connect()
        sock = connection.sock
        def expire():
            expired.set()
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError('Watchdog request timed out')
        timer = threading.Timer(remaining, expire)
        timer.daemon = True
        timer.start()
        connection.request('POST' if body is not None else 'GET', path, body=body, headers=headers)
        with connection.getresponse() as response:
            if 300 <= response.status < 400:
                raise ValueError('Watchdog redirects are forbidden')
            if response.status >= 400:
                raise ValueError(f'Watchdog returned HTTP {response.status}')
            raw = response.read(65537)
            if expired.is_set() or time.monotonic() >= deadline:
                raise TimeoutError('Watchdog request timed out')
            if len(raw) > 65536:
                raise ValueError('Watchdog response exceeds limit')
            return {'status': response.status, 'body': json.loads(raw)}
    except (OSError, HTTPException) as error:
        if expired.is_set() or isinstance(error, TimeoutError):
            raise TimeoutError('Watchdog request timed out') from error
        raise
    finally:
        if timer:
            timer.cancel()
        connection.close()

def watchdog(data,record=False,token='',*,credential_url=DEFAULT_WATCHDOG_URL):
    base=loopback_url(data.get('url', credential_url)); body=None
    if token and base != loopback_url(credential_url):
        raise PermissionError('Watchdog destination differs from the operator-configured origin')
    if record:
        rid=str(uuid.uuid4()); now=datetime.datetime.now(datetime.timezone.utc).isoformat()
        body={'schema_version':'watchdog.telemetry.v2','batch_id':'kujo-hermes:'+rid,'sent_at':now,
            'producer':{'name':'kujo-hermes','version':'0.1.0','adapter_id':'kujo.hermes.native','adapter_version':'0.1.0','original_schema':'kujo.ability/v1'},
            'records':[{'record_id':rid,'record_type':'event','trace_id':hashlib.sha256(data.get('run_id',rid).encode()).hexdigest()[:32],
            'observed_at':now,'kind':'internal','name':data['name'],'status':data.get('status','ok'),
            'source':{'application.name':'kujo-hermes','harness.name':'hermes'},'references':[], 'attributes':{},'content':[],
            'privacy':{'content_mode':'off','policy_version':'watchdog.privacy.v1','transformations':['metadata_only']}}]}
    return read_response(base, '/telemetry/v2/batches' if record else '/healthz',
        json.dumps(body).encode() if body else None,
        {'Content-Type':'application/json',**({'Authorization':'Bearer '+token} if token else {})})
