from .relevance import active_acknowledgments, components, key, number, result_score, ticket_for, verified_evidence


def evaluate(query, records, policy, context):
    day = number(query.get('day'), '工单当日')
    number(policy.get('horizon'), '知识库有效期', 1, 365)
    number(policy.get('minimum_hits'), '最少症状数', 1, 10)
    requested = components(query.get('text', ''), policy)
    ticket = ticket_for(records, key(query.get('ticket'), '工单'), context['actor'], context['role'])
    if ticket is None or ticket['day'] > day:
        return {'items': [], 'state': '未取得已核准的工单摘要'}
    verified = verified_evidence(ticket)
    acknowledged = active_acknowledgments(records, ticket, day, policy)
    selected, muted = [], set()
    for row in records:
        if row.get('kind') != 'article' or row['product'] != ticket['product']:
            continue
        ranked = result_score(row, verified, requested, day, policy)
        if ranked is None:
            continue
        score, symptoms, clips = ranked
        if (row['family'], row['revision']) in acknowledged:
            muted.add(row['family'])
            continue
        selected.append({'id': row['id'], 'title': row['title'], 'family': row['family'],
                         'article_revision': row['revision'], 'ticket_revision': ticket['revision'],
                         'score': score, 'symptoms': symptoms, 'evidence_segments': clips})
    selected.sort(key=lambda item: (-item['score'], item['id']))
    return {'items': selected, 'muted_families': sorted(muted), 'verified_segment_count': len({v for values in verified.values() for v in values})}
