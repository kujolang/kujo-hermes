"""Hermes public hook approval bridge. Observations cannot mint remote Kujo approvals."""
import json
import threading
import time
import uuid
from .commands import plan
from .service import execution_digest, redact

APPROVAL_SECONDS = 300
MAX_APPROVALS = 100


def approval_context(values):
    session = values.get('session_id')
    task = values.get('task_id') or ''
    if not isinstance(session, str) or not session or not isinstance(task, str):
        return None
    return session, task


class ApprovalGate:
    def __init__(self, service):
        self.service = service
        self.pending = {}
        self.grants = {}
        self.lock = threading.Lock()

    def prune(self, now):
        self.pending = {pattern: record for pattern, record in self.pending.items()
                        if now - record[1] < APPROVAL_SECONDS}
        self.grants = {request: started for request, started in self.grants.items()
                       if now - started < APPROVAL_SECONDS}

    def pre_tool(self, tool_name, args, **kwargs):
        if tool_name != 'kujo_execute':
            return None
        try:
            item = self.service.catalog.get(args['ability'])
            data = self.service.normalize_input(item, args['input'])
            root = self.service.config.workspace(args['workspace'])
            argv, cwd, environment = plan(item, data, root, self.service.config)
            if not self.service.privileged(item):
                return None
            context = approval_context(kwargs)
            if context is None:
                raise PermissionError('Hermes session identity unavailable for human approval')
            request = execution_digest(item, data, root, argv, cwd, environment)
            scope = (context, request)
            key = 'kujo:' + str(uuid.uuid4()) + ':' + request
            with self.lock:
                now = time.monotonic()
                self.prune(now)
                if scope in self.grants or any(pending == scope for pending, _ in self.pending.values()):
                    raise RuntimeError('An identical request is awaiting approval or execution')
                if len(self.pending) + len(self.grants) >= MAX_APPROVALS:
                    raise RuntimeError('Too many outstanding approvals')
                self.pending['plugin_rule:' + key] = (scope, now)
            return {'action': 'approve', 'rule_key': key, 'message': json.dumps({
                'ability': args['ability'], 'workspace': str(root), 'effects': item['definition']['effects'],
                'command': argv, 'cwd': str(cwd), 'request_digest': request,
            })}
        except Exception as error:
            return {'action': 'block', 'message': ('Kujo preflight: ' + redact(str(error)))[:8192]}

    def response(self, pattern_key='', choice='', decided_by='', **kwargs):
        with self.lock:
            now = time.monotonic()
            self.prune(now)
            pending = self.pending.pop(pattern_key, None)
            if pending and choice in ('once', 'session', 'always') and decided_by != 'aux_llm':
                scope, started = pending
                self.grants[scope] = started

    def consume(self, tool, reason, host_context=None, **kwargs):
        request = json.loads(reason)['request_digest']
        with self.lock:
            self.prune(time.monotonic())
            if host_context is not None and self.grants.pop((host_context, request), None) is not None:
                return {'approved': True}
        return {'approved': False, 'message': 'No matching, unexpired human Hermes approval'}
