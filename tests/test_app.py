import threading, unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
import json
import app
S='Water is leaking under my sink and spreading.'
def candidate():
 return dict(category='Plumbing',priority='High',category_reason='Leak under sink',priority_reason='Water spreading',category_excerpt='leaking under my sink',priority_excerpt='spreading',missing_information=['Is water flowing?'],follow_up_questions=['Can water be shut off safely?'],uncertainty_note='')
class ValidationTests(unittest.TestCase):
 def test_input(self):
  for x in ('','  ','x'*2001,None):
   with self.subTest(x=x), self.assertRaises(ValueError): app.validate_input(x)
  self.assertEqual(app.validate_input(' a '),'a')
 def test_risks(self):
  self.assertTrue(app.risk_flag('sparks at outlet')); self.assertTrue(app.risk_flag('I smell gas')); self.assertFalse(app.risk_flag('cabinet loose'))
 def test_candidate(self): self.assertEqual(app.validate_candidate(candidate(),S)['category'],'Plumbing')
 def test_excerpts_use_original_source_text(self):
  for quote in ('LEAKING UNDER MY SINK', '“leaking under my sink”', '  leaking under my sink  '):
   with self.subTest(quote=quote):
    obj=candidate(); obj['category_excerpt']=quote
    self.assertEqual(app.validate_candidate(obj,S)['category_excerpt'], 'leaking under my sink')
 def test_ambiguous_case_match_is_rejected(self):
  with self.assertRaises(app.InvalidCandidate): app.match_source_excerpt('SPARKS', 'sparks and Sparks')
 def test_invalid_candidate(self):
  for field,val in [('category','Other'),('priority','critical'),('category_excerpt','invented'),('priority_excerpt',''),('missing_information',['x']*6),('follow_up_questions',[None])]:
   with self.subTest(field=field):
    obj=candidate(); obj[field]=val
    with self.assertRaises(app.InvalidCandidate): app.validate_candidate(obj,S)
 def test_breaker_questions_are_removed_and_counted(self):
  obj=candidate(); obj['missing_information']=['Have you tried resetting the circuit breaker?', 'When did the sparks begin?']; obj['follow_up_questions']=['Can you reset the breaker?', 'Are sparks still visible?']
  result=app.filter_risky_questions(app.validate_candidate(obj,S))
  self.assertEqual(result['questions_removed'], 2)
  self.assertEqual(result['missing_information'], ['When did the sparks begin?'])
  self.assertEqual(result['follow_up_questions'], ['Are sparks still visible?'])
  self.assertEqual(len(obj['missing_information']), 2)
 def test_question_about_using_other_outlets_is_removed(self):
  obj=candidate(); obj['missing_information']=['Have you tried using any other outlets?', 'Is there a burning smell?']
  result=app.filter_risky_questions(app.validate_candidate(obj,S))
  self.assertEqual(result['questions_removed'], 1)
  self.assertEqual(result['missing_information'], ['Is there a burning smell?'])
 def test_flagged_hazard_withholds_all_questions_without_changing_priority(self):
  obj=candidate(); obj['priority']='Undetermined'; obj['missing_information']=['Have you tried to unplug anything?', 'Is there a burning smell?']; obj['follow_up_questions']=['Is the outlet still functioning?']
  result=app.filter_risky_questions(obj, 'There are sparks coming from my kitchen outlet.')
  self.assertEqual(result['missing_information'], [])
  self.assertEqual(result['follow_up_questions'], [])
  self.assertEqual(result['questions_removed'], 3)
  self.assertTrue(result['questions_withheld_for_hazard'])
  self.assertEqual(result['priority'], 'Undetermined')
 def test_unflagged_hazard_coverage_remains_limited(self):
  result=app.filter_risky_questions(candidate(), 'A cabinet door is loose.')
  self.assertFalse(result['questions_withheld_for_hazard'])
  self.assertTrue(result['follow_up_questions'])
 def test_unrelated_questions_remain(self):
  result=app.filter_risky_questions(app.validate_candidate(candidate(),S))
  self.assertEqual(result['questions_removed'], 0)
  self.assertEqual(result['follow_up_questions'], ['Can water be shut off safely?'])
 def test_vague_request_adjusts_normal_and_preserves_model_output(self):
  obj=candidate(); obj['priority']='Normal'; obj['priority_reason']='No emergency described'; obj['priority_excerpt']='broken'
  result=app.apply_vague_priority(obj, 'my sink is broken')
  self.assertEqual(result['priority'], 'Undetermined')
  self.assertEqual(result['priority_adjustment']['model_priority'], 'Normal')
  self.assertEqual(result['priority_adjustment']['model_reason'], 'No emergency described')
  self.assertEqual(result['priority_excerpt'], 'my sink is broken')
  self.assertEqual(obj['priority'], 'Normal')
 def test_vague_rule_never_downgrades_higher_priority_or_specific_request(self):
  obj=candidate(); obj['priority']='Urgent'
  self.assertEqual(app.apply_vague_priority(obj, 'my sink is broken')['priority'], 'Urgent')
  obj['priority']='Normal'
  self.assertEqual(app.apply_vague_priority(obj, 'My sink is broken and flooding the floor')['priority'], 'Normal')
 def test_vague_rule_is_narrow(self):
  self.assertTrue(app.VAGUE_REQUEST.fullmatch('My sink is not working.'))
  self.assertFalse(app.VAGUE_REQUEST.fullmatch('My sink is broken and sparks are visible.'))
  self.assertFalse(app.VAGUE_REQUEST.fullmatch('My sink is working.'))
 @patch.dict('os.environ',{},clear=True)
 def test_missing_key(self):
  with self.assertRaisesRegex(RuntimeError,'not configured'): app.analyze(S)
class OfflineDemoTests(unittest.TestCase):
 @patch.dict('os.environ', {'DEMO_MODE':'1', 'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_demo_examples_need_no_provider_call(self, mock_open):
  for text, category, priority in [
   ('Water is leaking under my sink and spreading across the floor.', 'Plumbing', 'High'),
   ('My sink is broken.', 'Plumbing', 'Undetermined'),
   ('One kitchen cabinet door is loose.', 'General Maintenance', 'Normal'),
   ('There are sparks coming from my kitchen outlet.', 'Electrical', 'Urgent')]:
   with self.subTest(text=text):
    result=app.analyze(text)
    self.assertEqual((result['category'], result['priority']), (category, priority))
    self.assertIn(result['category_excerpt'], text)
  mock_open.assert_not_called()
 @patch.dict('os.environ', {'DEMO_MODE':'1'}, clear=True)
 def test_demo_rejects_unrecognized_requests_for_manual_review(self):
  with self.assertRaisesRegex(RuntimeError, 'four listed example'): app.analyze('The refrigerator is hot.')
 @patch.dict('os.environ', {'DEMO_MODE':'1'}, clear=True)
 def test_demo_hazard_questions_are_withheld(self):
  result=app.analyze('There are sparks coming from my kitchen outlet.')
  self.assertTrue(result['questions_withheld_for_hazard'])
  self.assertEqual(result['follow_up_questions'], [])

class EndpointTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=ThreadingHTTPServer(('127.0.0.1',0),app.Handler); cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True); cls.thread.start(); cls.url=f'http://127.0.0.1:{cls.server.server_port}/analyze'
 @classmethod
 def tearDownClass(cls): cls.server.shutdown(); cls.server.server_close(); cls.thread.join()
 def post(self,s):
  req=Request(self.url,data=json.dumps({'description':s}).encode(),headers={'Content-Type':'application/json'},method='POST')
  with urlopen(req) as r: return json.load(r)
 @patch.dict('os.environ', {'DEMO_MODE':'1'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_offline_endpoint_labels_result_and_does_not_call_provider(self, mock_open):
  result=self.post('My sink is broken.')
  self.assertEqual(result['mode'], 'offline-demo')
  self.assertEqual(result['candidate']['priority'], 'Undetermined')
  mock_open.assert_not_called()
 @patch.dict('os.environ', {'DEMO_MODE':'1'}, clear=True)
 def test_offline_endpoint_unknown_request_shows_manual_failure(self):
  result=self.post('The refrigerator is hot.')
  self.assertEqual(result['mode'], 'offline-demo')
  self.assertEqual(result['status'], 'Analysis failed')
  self.assertIn('four listed example', result['error'])
 @patch('app.analyze',return_value=candidate())
 def test_success(self,_): self.assertEqual(self.post(S)['status'],'Needs review')
 @patch('app.analyze',side_effect=RuntimeError('unavailable'))
 def test_failure(self,_):
  result=self.post('sparks at outlet'); self.assertEqual(result['status'],'Analysis failed'); self.assertTrue(result['risk']); self.assertNotIn('candidate',result)
class AdapterTests(unittest.TestCase):
 class FakeResponse:
  headers = {}
  def __init__(self, content): self.content = content
  def __enter__(self): return self
  def __exit__(self, *args): return False
  def read(self, limit): return self.content
 def response(self, content):
  return self.FakeResponse(json.dumps({'choices':[{'message':{'content':content}}]}).encode())
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key', 'OPENAI_MODEL':'test-model'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_adapter_sends_request_and_validates_response(self, mock_open):
  mock_open.return_value=self.response(json.dumps(candidate()))
  self.assertEqual(app.analyze(S)['category'], 'Plumbing')
  request=mock_open.call_args.args[0]
  payload=json.loads(request.data)
  self.assertEqual(payload['model'], 'test-model')
  self.assertEqual(payload['messages'][-1]['content'], S)
  self.assertEqual(payload['response_format'], {'type':'json_object'})
  self.assertEqual(mock_open.call_args.kwargs['timeout'], 25)
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_provider_response_filters_breaker_question(self, mock_open):
  obj=candidate(); obj['missing_information']=['Have you tried resetting the circuit breaker?']
  mock_open.return_value=self.response(json.dumps(obj))
  result=app.analyze(S)
  self.assertEqual(result['questions_removed'], 1)
  self.assertEqual(result['missing_information'], [])
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_malformed_or_unsupported_model_response_fails_safely(self, mock_open):
  bad=candidate(); bad['category_excerpt']='not in the request'
  for content in ('not JSON', json.dumps(bad), json.dumps({'category':'Plumbing'})):
   with self.subTest(content=content):
    mock_open.return_value=self.response(content)
    with self.assertRaisesRegex(RuntimeError, 'could not verify'): app.analyze(S)
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_validation_message_does_not_expose_response(self, mock_open):
  bad=candidate(); bad['category_excerpt']='private response content'
  mock_open.return_value=self.response(json.dumps(bad))
  with self.assertRaises(RuntimeError) as error: app.analyze(S)
  self.assertIn('A cited excerpt did not match the request.', str(error.exception))
  self.assertNotIn('private response content', str(error.exception))
  self.assertNotIn('test-key', str(error.exception))
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_excerpt_mismatch_retries_once_then_succeeds(self, mock_open):
  bad=candidate(); bad['category_excerpt']='wrong quote'
  mock_open.side_effect=[self.response(json.dumps(bad)), self.response(json.dumps(candidate()))]
  self.assertEqual(app.analyze(S)['category_excerpt'], 'leaking under my sink')
  self.assertEqual(mock_open.call_count, 2)
  retry=json.loads(mock_open.call_args.args[0].data)
  self.assertIn('previous answer had an excerpt', retry['messages'][0]['content'])
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_repeated_excerpt_mismatch_still_fails(self, mock_open):
  bad=candidate(); bad['category_excerpt']='wrong quote'
  mock_open.side_effect=[self.response(json.dumps(bad)), self.response(json.dumps(bad))]
  with self.assertRaisesRegex(RuntimeError, 'cited excerpt did not match'): app.analyze(S)
  self.assertEqual(mock_open.call_count, 2)
 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen', side_effect=TimeoutError())
 def test_timeout_fails_safely(self, mock_open):
  with self.assertRaisesRegex(RuntimeError, 'timed out'): app.analyze(S)

 @patch.dict('os.environ', {'OPENAI_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_http_error_messages_are_specific_and_safe(self, mock_open):
  from urllib.error import HTTPError
  for status, expected in [(401, 'rejected the API key'), (429, 'usage or rate limit'), (403, 'denied access'), (404, 'configured model'), (503, 'temporarily unavailable')]:
   with self.subTest(status=status):
    mock_open.side_effect=HTTPError('https://example.invalid',status,'test-key',None,None)
    with self.assertRaises(RuntimeError) as error: app.analyze(S)
    self.assertIn(expected, str(error.exception))
    self.assertNotIn('test-key', str(error.exception))

 @patch.dict('os.environ', {'AI_PROVIDER':'claude', 'ANTHROPIC_API_KEY':'test-key', 'CLAUDE_MODEL':'test-model'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_claude_adapter_sends_and_validates_response(self, mock_open):
  mock_open.return_value=self.FakeResponse(json.dumps({'content':[{'type':'text','text':json.dumps(candidate())}]}).encode())
  self.assertEqual(app.analyze(S)['category'], 'Plumbing')
  request=mock_open.call_args.args[0]
  self.assertEqual(request.full_url, 'https://api.anthropic.com/v1/messages')
  self.assertEqual(request.get_header('Anthropic-version'), '2026-10-21')
  self.assertEqual(json.loads(request.data)['model'], 'test-model')
 @patch.dict('os.environ', {'AI_PROVIDER':'claude', 'ANTHROPIC_API_KEY':'test-key'}, clear=True)
 @patch('app.urllib.request.urlopen')
 def test_claude_rejects_unsupported_excerpt(self, mock_open):
  bad=candidate(); bad['category_excerpt']='not in request'
  mock_open.return_value=self.FakeResponse(json.dumps({'content':[{'type':'text','text':json.dumps(bad)}]}).encode())
  with self.assertRaisesRegex(RuntimeError, 'could not verify'): app.analyze(S)
 @patch.dict('os.environ', {'AI_PROVIDER':'claude'}, clear=True)
 def test_claude_missing_key(self):
  with self.assertRaisesRegex(RuntimeError, 'ANTHROPIC_API_KEY'): app.analyze(S)

if __name__=='__main__': unittest.main()
