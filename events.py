import secrets
import time

from flask import g


ACTIONS = {'login', 'two_factor_verify', 'two_factor_setup', 'access', 'account_status',
           'checkout', 'add_to_cart', 'change_cart', 'apply_coupon', 'logout', 'profile', 'newsletter', 'reward_redeemed',
           'product', 'coupon', 'sessions_revoke_others'}

ENDPOINT_ACTIONS = {'revoke_other_sessions': 'sessions_revoke_others'}


def record(db, action, outcome, target_id=None, affected_count=None):
    if action not in ACTIONS or outcome not in {'success', 'denied'}:
        raise ValueError('Invalid security event')
    if target_id is not None and type(target_id) is not int:
        raise ValueError('Expected numeric target')
    if affected_count is not None and (type(affected_count) is not int or affected_count < 0):
        raise ValueError('Expected nonnegative affected_count')
    if 'correlation_id' not in g:
        g.correlation_id = secrets.token_hex(16)
    actor = g.user['id'] if g.get('user') else None
    db.execute(
        'INSERT INTO security_events (occurred_at,actor_id,action,target_id,affected_count,outcome,correlation_id) '
        'VALUES (?,?,?,?,?,?,?)',
        (int(time.time()), actor, action, target_id, affected_count, outcome, g.correlation_id),
    )
