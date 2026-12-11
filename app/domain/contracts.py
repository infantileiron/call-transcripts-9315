PROFILE = {
    'title': '音桥工单·客服通话知识回推', 'direction': '支持通话证词的文档关联及复读抑制',
    'summary': '音桥音视频服务台的 12 位座席使用已脱敏通话摘要找接线知识。工单确认过的同版同解决方案进入抑制窗，版次改善时立即可以重新推荐。',
    'object': '客服通话脱敏片段与可回推知识条目', 'outcome': '含通话证据片段编号、症状命中和生效版次的客服知识引用',
    'workflow': ['09:00 接收通话 TX-331 的已脱敏摘要。', '09:15 在接线工单下检索返回的途径。',
                 '09:20 校对产品及版本，只显示已核准的故障解法。', '09:25 座席确认已在本工单读过主解法。',
                 '09:30 相同解决族退到抑制窗，展示另一条排查线。', '11:30 知识库改版后，原确认不抑制新解法。'],
}
POLICY = {'horizon': 90, 'suppression': 15, 'aliases': {'黑屏': 'blank', '握手': 'handshake', '跳闪': 'flicker'}, 'minimum_hits': 1}
OTHER_POLICY = dict(POLICY, horizon=60)
RECORDS = [
    {'id': 'TX-331', 'kind': 'transcript', 'queue': 'demo-viewer', 'product': 'desk', 'day': 101, 'revision': 3,
     'segments': [{'id': 'S-12', 'flags': ['handshake', 'blank'], 'verified': True},
                  {'id': 'S-13', 'flags': ['network'], 'verified': False},
                  {'id': 'S-14', 'flags': ['flicker'], 'verified': True}]},
    {'id': 'KB-1', 'kind': 'article', 'title': '黑屏协议核对', 'product': 'desk', 'tags': ['handshake', 'blank'],
     'family': 'video-handshake', 'revision': 5, 'released': 93, 'state': 'current'},
    {'id': 'KB-2', 'kind': 'article', 'title': '会话抖动排查', 'product': 'desk', 'tags': ['flicker'],
     'family': 'timing', 'revision': 2, 'released': 92, 'state': 'current'},
    {'id': 'KB-3', 'kind': 'article', 'title': '黑屏协议简卡', 'product': 'desk', 'tags': ['blank'],
     'family': 'video-handshake', 'revision': 5, 'released': 99, 'state': 'current'},
    {'id': 'KB-4', 'kind': 'article', 'title': '转接线网络过渡', 'product': 'desk', 'tags': ['network'],
     'family': 'network', 'revision': 1, 'released': 100, 'state': 'current'},
    {'id': 'KB-5', 'kind': 'article', 'title': '会议桥黑屏', 'product': 'bridge', 'tags': ['handshake', 'blank'],
     'family': 'video-handshake', 'revision': 1, 'released': 98, 'state': 'current'},
]
Q = {'text': '', 'ticket': 'TX-331', 'day': 102}
DEMOS = [(Q, 'KB-1'), (dict(Q, text='跳闪'), 'KB-2'), (dict(Q, text='network'), None), (dict(Q, day=200), None)]
COMMANDS = {'acknowledge_article': '按已读版本确认解决途径，随后在此工单内抑制同版同类建议。',
            'replace_article': '经审批发布新解法修订，解除旧版确认对新修订的影响。'}
VIEWER_COMMANDS = {'acknowledge_article'}
PUBLISHER_COMMANDS = {'replace_article'}
