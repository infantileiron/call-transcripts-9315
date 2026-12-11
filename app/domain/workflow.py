from .engine import evaluate
from .relevance import key, number


def acknowledge(payload, records, policy, context):
    ack = key(payload.get('ack'), '知识确认')
    if any(row['id'] == ack for row in records):
        raise ValueError('确认单已登记')
    ticket = key(payload.get('ticket'), '工单')
    article = key(payload.get('article'), '知识条目')
    day = number(payload.get('day'), '确认日')
    context_view = dict(context, role='viewer') if context['role'] == 'viewer' else context
    result = evaluate({'ticket': ticket, 'day': day}, records, policy, context_view)
    item = next((row for row in result['items'] if row['id'] == article), None)
    revision = number(payload.get('revision'), '知识版号', 1)
    if item is None or revision != item['article_revision']:
        raise ValueError('知识建议失效、已确认或改版')
    row = {'id': ack, 'kind': 'ack', 'ticket': ticket, 'family': item['family'], 'version': revision,
           'day': day, 'actor': context['actor'], 'ticket_revision': item['ticket_revision']}
    return {'changes': [row], 'response': {'acknowledgment': ack, 'family': row['family'], 'suppressed_until': day + policy['suppression']}}


def replace(payload, records):
    article = key(payload.get('article'), '知识条目')
    row = next((row for row in records if row.get('kind') == 'article' and row['id'] == article), None)
    if row is None or number(payload.get('revision'), '知识版号', 1) != row['revision']:
        raise ValueError('知识版号已变化')
    day = number(payload.get('day'), '发布日', row['released'] + 1)
    tags = payload.get('tags')
    if not isinstance(tags, list) or not 1 <= len(tags) <= 10:
        raise ValueError('须登记新版症状标签')
    observed = sorted({key(value, '症状') for value in tags})
    change = dict(row, tags=observed, released=day, revision=row['revision'] + 1)
    return {'changes': [change], 'response': {'article': article, 'current_revision': change['revision']}}


def apply(command, payload, records, policy, context):
    if command == 'acknowledge_article':
        return acknowledge(payload, records, policy, context)
    if command == 'replace_article':
        return replace(payload, records)
    raise ValueError('未知通话知识操作')
