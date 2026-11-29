import json
import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest
from kujo_hermes.approval import ApprovalGate
from kujo_hermes.config import Config
from kujo_hermes.service import Service

class ApprovalTests(unittest.TestCase):
 def test_watchdog_preflight_and_execution_share_operator_defaults(self):
  with tempfile.TemporaryDirectory() as temp:
   operator_url='http://127.0.0.1:7890'
   service=Service(Config(trusted_workspaces=(temp,),profile='full',watchdog_url=operator_url),Path(temp)/'state')
   self.addCleanup(service.close)
   gate=ApprovalGate(service)
   service.approve=gate.consume
   args={'ability':'kujo.watchdog.telemetry.record','input':{'name':'fixture'},'workspace':temp}
   directive=gate.pre_tool('kujo_execute',args,session_id='session',task_id='task')
   self.assertEqual(directive['action'],'approve')
   gate.response(pattern_key='plugin_rule:'+directive['rule_key'],choice='once')
   with patch('kujo_hermes.service.watchdog',return_value={'status':200,'body':{'ok':True}}) as transport:
    result=service.execute(**args,host_context=('session','task'))
   self.assertTrue(result['ok'],result)
   self.assertEqual(transport.call_args.args[0]['url'],operator_url)

 def test_exact_human_one_time_grant(self):
  with tempfile.TemporaryDirectory() as temp:
   service=Service(Config(trusted_workspaces=(temp,),profile='full'),Path(temp)/'state')
   # Catalog description labels Scout as mutating; use extension to avoid external dependency.
   item=service.catalog.get('kujo.ability.catalog.list'); item['extension']=True; item['binding']={'argv':['/bin/echo','ok']}
   service.catalog.entries[item['definition']['id']]=item
   gate=ApprovalGate(service); args={'ability':item['definition']['id'],'input':{},'workspace':temp}
   context = {'session_id':'session','task_id':'task'}
   directive=gate.pre_tool('kujo_execute',args,**context); reason=directive['message']
   self.assertEqual(directive['action'],'approve')
   self.assertEqual(gate.pre_tool('kujo_execute',args,**context)['action'],'block')
   self.assertFalse(gate.consume('',reason,host_context=('session','task'))['approved'])
   gate.response(pattern_key='plugin_rule:'+directive['rule_key'],choice='once')
   changed=json.loads(reason); changed['request_digest']='wrong'
   self.assertFalse(gate.consume('',json.dumps(changed),host_context=('session','task'))['approved'])
   self.assertFalse(gate.consume('',reason,host_context=('other','task'))['approved'])
   self.assertFalse(gate.consume('',reason,host_context=('session','other'))['approved'])
   self.assertFalse(gate.consume('',reason)['approved'])
   self.assertTrue(gate.consume('',reason,host_context=('session','task'))['approved'])
   self.assertFalse(gate.consume('',reason,host_context=('session','task'))['approved'])
 def test_untrusted_preflight(self):
  with tempfile.TemporaryDirectory() as temp:
   gate=ApprovalGate(Service(Config(profile='full'),Path(temp)/'state'))
   self.assertEqual(gate.pre_tool('kujo_execute',{'ability':'kujo.ability.catalog.list','input':{},'workspace':temp})['action'],'block')


 def test_approval_expires_from_request_creation(self):
  with tempfile.TemporaryDirectory() as temp:
   service=Service(Config(trusted_workspaces=(temp,),profile='full'),Path(temp)/'state')
   item=service.catalog.get('kujo.ability.catalog.list')
   item['extension']=True; item['binding']={'argv':['/bin/echo','ok']}
   service.catalog.entries[item['definition']['id']]=item
   gate=ApprovalGate(service); args={'ability':item['definition']['id'],'input':{},'workspace':temp}
   self.assertEqual(gate.pre_tool('kujo_execute',args)['action'],'block')
   with patch('kujo_hermes.approval.time.monotonic',return_value=100):
    directive=gate.pre_tool('kujo_execute',args,session_id='session',task_id='task')
   with patch('kujo_hermes.approval.time.monotonic',return_value=399):
    gate.response(pattern_key='plugin_rule:'+directive['rule_key'],choice='once')
   with patch('kujo_hermes.approval.time.monotonic',return_value=400):
    self.assertFalse(gate.consume('',directive['message'],host_context=('session','task'))['approved'])
