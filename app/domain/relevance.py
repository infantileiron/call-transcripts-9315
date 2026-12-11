from collections import defaultdict
import re
import unicodedata


KEY = re.compile(r'[^\W_][\w-]{0,49}\Z', re.ASCII)


def key(value, label):
    if not isinstance(value, str) or not KEY.fullmatch(value):
        raise ValueError(f'{label}编号无效')
    return value


def number(value, label, low=0, high=1_000_000):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{label}须在 {low} 至 {high} 之间')
    return value


def components(value, policy):
    if not isinstance(value, str) or len(value) > 100:
        raise ValueError('症状检索词应为最多 100 字的文本')
    clean = unicodedata.normalize('NFKC', value).casefold()
    return {policy['aliases'].get(word, word) for word in clean.split()}


def ticket_for(records, ticket, actor, role):
    row = next((item for item in records if item['id'] == ticket and item.get('kind') == 'transcript'), None)
    if row is None or role == 'viewer' and row['queue'] != actor:
        return None
    return row


def verified_evidence(ticket):
    mapping = defaultdict(set)
    for segment in ticket['segments']:
        if segment.get('verified') is not True:
            continue
        for tag in segment['flags']:
            mapping[tag].add(segment['id'])
    return mapping


def active_acknowledgments(records, ticket, day, policy):
    horizon = number(policy.get('suppression'), '确认抑制天数', 1, 90)
    return {(row['family'], row['version']) for row in records if row.get('kind') == 'ack' and
            row['ticket'] == ticket['id'] and row['ticket_revision'] == ticket['revision'] and
            0 <= day - row['day'] < horizon}


def result_score(document, verified, requested, day, policy):
    if document['state'] != 'current' or not 0 <= day - document['released'] <= policy['horizon']:
        return None
    overlap = set(document['tags']) & verified.keys()
    if requested and not requested <= overlap:
        return None
    if len(overlap) < policy['minimum_hits']:
        return None
    proof = sorted(set().union(*(verified[tag] for tag in overlap)))
    age = day - document['released']
    return len(overlap) * 35 + len(proof) * 3 - age // 7, sorted(overlap), proof
