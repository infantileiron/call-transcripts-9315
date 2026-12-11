from unittest import TestCase

from app.domain.contracts import POLICY, Q, RECORDS
from app.domain.engine import evaluate
from app.domain.workflow import apply


C = {'actor': 'demo-viewer', 'role': 'viewer', 'generation': 1, 'revision': 1}
ACK = {'ack': 'ACK-331', 'ticket': 'TX-331', 'article': 'KB-1', 'revision': 5, 'day': 102}


def merge(rows, new):
    by_id = {row['id']: row for row in rows}
    by_id.update((row['id'], row) for row in new['changes'])
    return list(by_id.values())


class KnowledgeTests(TestCase):
    def test_pertinence_uses_only_verified_segments_and_same_product(self):
        result = evaluate(Q, RECORDS, POLICY, C)
        self.assertEqual([item['id'] for item in result['items']], ['KB-1', 'KB-3', 'KB-2'])
        self.assertEqual(result['items'][0]['evidence_segments'], ['S-12'])

    def test_acknowledgment_suppresses_same_family_and_revision(self):
        rows = merge(RECORDS, apply('acknowledge_article', ACK, RECORDS, POLICY, C))
        result = evaluate(Q, rows, POLICY, C)
        self.assertEqual([item['id'] for item in result['items']], ['KB-2'])
        self.assertEqual(result['muted_families'], ['video-handshake'])

    def test_changed_article_revision_bypasses_old_acknowledgment(self):
        rows = merge(RECORDS, apply('acknowledge_article', ACK, RECORDS, POLICY, C))
        published = apply('replace_article', {'article': 'KB-1', 'revision': 5, 'day': 103,
                                                'tags': ['blank', 'handshake']}, rows, POLICY, C)
        result = evaluate(dict(Q, day=103), merge(rows, published), POLICY, C)
        self.assertEqual(result['items'][0]['article_revision'], 6)

    def test_ack_scope_follows_transcript_revision(self):
        rows = merge(RECORDS, apply('acknowledge_article', ACK, RECORDS, POLICY, C))
        rows[0] = dict(rows[0], revision=4)
        self.assertEqual(evaluate(Q, rows, POLICY, C)['items'][0]['id'], 'KB-1')

    def test_another_queue_cannot_infer_transcript_matches(self):
        response = evaluate(Q, RECORDS, POLICY, dict(C, actor='other-desk'))
        self.assertEqual(set(response), {'items', 'state'})
        self.assertFalse(response['items'])

    def test_expired_acknowledgment_reopens_troubleshooting_at_boundary(self):
        rows = merge(RECORDS, apply('acknowledge_article', ACK, RECORDS, POLICY, C))
        self.assertEqual(evaluate(dict(Q, day=116), rows, POLICY, C)['items'][0]['id'], 'KB-2')
        self.assertEqual(evaluate(dict(Q, day=117), rows, POLICY, C)['items'][0]['id'], 'KB-1')

    def test_future_article_does_not_leak_knowledge(self):
        rows = [dict(row, released=103) if row['id'] == 'KB-1' else row for row in RECORDS]
        self.assertEqual(evaluate(Q, rows, POLICY, C)['items'][0]['id'], 'KB-3')

    def test_dedup_fences_and_query_validation(self):
        with self.assertRaisesRegex(ValueError, '改版'):
            apply('acknowledge_article', dict(ACK, revision=4), RECORDS, POLICY, C)
        with self.assertRaises(ValueError):
            evaluate(dict(Q, day='102'), RECORDS, POLICY, C)
