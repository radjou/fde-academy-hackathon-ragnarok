"""Self-hosted routing safety; tests use mocked responses, no model download."""
import json
import os
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch
import httpx
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
import model


class Chunk:
    source = 'policy.pdf, clause B2'
    text = 'Notify the desk within two working days.'


class SelfHosted(unittest.TestCase):
    def run_model(self, response, question='When must the desk be notified?'):
        with patch.dict(os.environ, {'SELF_HOSTED_LLM':'1', 'LLM_CHAIN':'https://external.invalid/v1|external|NONE'}), \
             patch('local_model.local_answer') as old_local, patch('model.httpx.post', side_effect=[response]) as post:
            result=model.answer_from_evidence(question,[Chunk()],time.monotonic()+55)
            old_local.assert_not_called()
        return result,post

    def test_loopback_only_and_validated_citations(self):
        output={'answer':'Within two working days.', 'value':'2 working days','sources':['E1'],'refused':False}
        response=httpx.Response(200,json={'choices':[{'message':{'content':json.dumps(output)}}]},request=httpx.Request('POST','http://127.0.0.1:8081'))
        answer,post=self.run_model(response)
        self.assertEqual(answer['sources'],[Chunk.source])
        post.assert_called_once()
        self.assertEqual(post.call_args.args[0],'http://127.0.0.1:8081/v1/chat/completions')
        self.assertIs(post.call_args.kwargs['trust_env'],False)
        self.assertNotIn('headers',post.call_args.kwargs)
        self.assertEqual(post.call_args.kwargs['json']['chat_template_kwargs'],{'enable_thinking':False})
        self.assertLessEqual(post.call_args.kwargs['timeout'],48)

    def test_offline_failure_does_not_reach_external_provider(self):
        answer,post=self.run_model(httpx.ConnectError('unavailable'))
        self.assertIsNone(answer)
        post.assert_called_once()

    def test_page_clause_labels_come_from_evidence_text(self):
        class Page:
            source='14_Grievance_Redressal_Policy.pdf, page 1'
            text='Header\n R1  First rule.\n R2  Second rule.'
        context=model.local_context([Page()])
        self.assertEqual([c['source'] for c in context], [
            '14_Grievance_Redressal_Policy.pdf, clause R1, page 1',
            '14_Grievance_Redressal_Policy.pdf, clause R2, page 1'])
        self.assertIn('Second rule',context[1]['text'])

    def test_sensitive_identifier_is_rejected_before_inference(self):
        answer,post=self.run_model(httpx.ConnectError('unavailable'), 'What is CL-26-1234567?')
        self.assertIsNone(answer)
        post.assert_not_called()

    def test_question_echo_uses_validated_short_answer_or_abstains(self):
        question='When must the desk be notified?'
        for value, expected in [('within two working days','Within two working days.'),(None,None),(question,None)]:
            with self.subTest(value=value):
                output={'answer':question,'value':value,'sources':['E1'],'refused':False}
                response=httpx.Response(200,json={'choices':[{'message':{'content':json.dumps(output)}}]},request=httpx.Request('POST','http://127.0.0.1:8081'))
                answer,_=self.run_model(response,question)
                if expected is None:self.assertIsNone(answer)
                else:
                    self.assertEqual(answer['answer'],expected)
                    self.assertEqual(answer['sources'],[Chunk.source])
                    self.assertEqual(answer['value'],value)

    def test_rejects_unknown_source_and_abstention(self):
        for result in [{'answer':'Guess','value':'yes','sources':['E9'],'refused':False},
                       {'answer':'Unknown','value':'not_found','sources':[],'refused':False}]:
            response=httpx.Response(200,json={'choices':[{'message':{'content':json.dumps(result)}}]},request=httpx.Request('POST','http://127.0.0.1:8081'))
            answer,post=self.run_model(response)
            self.assertIsNone(answer)
            post.assert_called_once()

if __name__=='__main__':unittest.main()
