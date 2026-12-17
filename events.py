import secrets
import time

from flask import g


ACTIONS = {'login', 'two_factor_verify', 'two_factor_setup', 'access', 'account_status',
           'checkout', 'add_to_cart', 'change_cart', 'apply_coupon', 'logout', 'profile', 'newsletter', 'reward_redeemed',
           'product', 'coupon', 'sessions_revoke_others'}


def record(db, action, outcome, target_id=None):
    if action not in ACTIONS or outcome not in {'success', 'denied'}:
        raise ValueError('Invalid security event')
    if target_id is not None and type(target_id) is not int:
        raise ValueError('Expected numeric target')
    if 'correlation_id' not in g:
        g.correlation_id = secrets.token_hex(16)
    actor = g.user['id'] if g.get('user') else None
    db.execute('INSERT INTO security_events (occurred_at,actor_id,action,target_id,outcome,correlation_id) '
               'VALUES (?,?,?,?,?,?)', (int(time.time()), actor, action, target_id, outcome, g.correlation_id))
