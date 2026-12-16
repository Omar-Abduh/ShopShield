"""Fictional course examples only. No application imports or login privileges."""
import math
import statistics
import unittest


class IdentityExercises(unittest.TestCase):
    def test_timing_step_up(self):
        self.assertFalse(step_up([90, 100, 110], 105))
        self.assertTrue(step_up([90, 100, 110], 145))
        self.assertTrue(step_up([100, 100], 100))
        self.assertTrue(step_up([], None))

    def test_location_and_hours(self):
        self.assertEqual(context_checks((0, 0), 9), (True, True))
        self.assertEqual(context_checks((0, 1), 12), (False, True))
        self.assertEqual(context_checks((0, 0), 17), (True, False))
        self.assertEqual(context_checks(None, None), (False, False))
        self.assertFalse(all(context_checks((0, 1), 16)) and not step_up([90, 100, 110], 100))

    def test_mock_assertions(self):
        valid = dict(signature_verified=True, issuer='fictional-idp', audience='demo-shop',
                     request_id='request-1', issued=90, expiry=110, subject='student', role='admin')
        pending = {'request-1'}
        for key, value in [('signature_verified', False), ('issuer', 'unknown'), ('audience', 'other'),
                           ('request_id', 'unknown'), ('issued', 101), ('expiry', 100), ('subject', 'unknown')]:
            self.assertIsNone(mock_role(dict(valid, **{key: value}), pending, now=100))
        self.assertEqual(mock_role(valid, pending, now=100), 'customer')
        self.assertIsNone(mock_role(valid, pending, now=100))


def step_up(baseline, sample):
    if sample is None or len(baseline) < 2:
        return True
    spread = statistics.stdev(baseline)
    return not spread or abs(sample - statistics.mean(baseline)) / spread >= 3


def context_checks(point, hour):
    # Great-circle distance from the fictional office at (0, 0).
    nearby = False
    if point is not None:
        latitude, longitude = map(math.radians, point)
        nearby = 6371 * math.acos(math.cos(latitude) * math.cos(longitude)) <= 10
    return nearby, hour is not None and 9 <= hour < 17


def mock_role(assertion, pending, now):
    # signature_verified models a trusted verifier's output. No XML or network input.
    if (assertion['signature_verified'] and assertion['issuer'] == 'fictional-idp'
            and assertion['audience'] == 'demo-shop' and assertion['subject'] == 'student'
            and assertion['request_id'] in pending and assertion['issued'] <= now < assertion['expiry']):
        pending.remove(assertion['request_id'])
        return 'customer'
