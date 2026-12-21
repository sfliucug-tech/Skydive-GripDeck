import unittest
from robot_controller import G1AbstractRobotController

class Stability(unittest.TestCase):
    def test_verify(self):
        c=G1AbstractRobotController()
        try:
            self.assertIsNone(c.hold_ok)
            c.execute_action('verify')
            self.assertFalse(c.hold_ok)
            c.reset()
            self.assertIsNone(c.hold_ok)
            for action,n in [('left_up',2),('left_right',5),('left_down',4),('left_grasp',1),('left_up',2)]:
                for i in range(n):c.execute_action(action)
            start=c.state['time_s']
            c.execute_action('verify')
            self.assertAlmostEqual(c.state['time_s']-start,0.5)
            self.assertTrue(c.hold_ok)
            c.execute_action('left_open')
            self.assertIsNone(c.hold_ok)
        finally:c.close()
