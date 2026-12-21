import unittest
import numpy as np
from robot_controller import G1AbstractRobotController, ARM_MM, ROLL_DEG
from server import observe

class Precision(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.c=G1AbstractRobotController()
    @classmethod
    def tearDownClass(cls): cls.c.close()
    def test_resolution(self):
        c=self.c
        for mm in ARM_MM:
            c.reset()
            before=c.tgt_pos.copy()
            c.execute_action('mm_'+str(mm))
            self.assertTrue(np.array_equal(c.tgt_pos,before))
            s=c.execute_action('left_up')
            self.assertAlmostEqual(1000*(c.tgt_pos[1,2]-before[1,2]),mm,5)
            self.assertAlmostEqual(s['last_move']['setpoint'],mm,5)
            print(mm,'requested / measured mm',s['last_move']['measured'])
    def test_wrist(self):
        c=self.c
        for angle in ROLL_DEG:
            c.reset()
            q=c.tgt_quat[2].copy()
            c.execute_action('deg_'+str(angle))
            c.execute_action('right_roll_in')
            self.assertAlmostEqual(np.degrees(2*np.arccos(abs(q@c.tgt_quat[2]))),angle,4)
    def test_bounds(self):
        c=self.c
        c.reset()
        c.execute_action('mm_70')
        for _ in range(6): d=c.execute_action('right_up')
        self.assertLessEqual(c.tgt_pos[2,2],1.12)
        self.assertEqual(d['last_move']['setpoint'],0)
        self.assertTrue(d['warning'])
        for a in ('mm_0','mm_71','mm_1000','deg_90','autopick'):
            with self.assertRaises(ValueError): c.execute_action(a)
    def test_head_only(self):
        from third_view import ThirdViewRecorder
        from unittest.mock import patch
        c=self.c
        c.reset()
        c.recorder=ThirdViewRecorder()
        with patch.object(c,'render_depth_jpeg',side_effect=AssertionError("unexpected depth")):
            d=observe(c,True)
        self.assertEqual(set(d['images']),{'head'})
        self.assertEqual(d['vision'],'rgb')
        self.assertTrue(d['images']['head'].startswith('data:image/jpeg;base64,'))
        self.assertTrue(all('point' not in hand for hand in d['hands'].values()))
        with patch('server.SIM_DEPTH',True):
            self.assertEqual(set(observe(c,True)['images']),{'head','depth'})

    def test_no_xyz(self):
        from third_view import ThirdViewRecorder
        self.c.reset()
        self.c.recorder=ThirdViewRecorder()
        d=observe(self.c,False)
        self.assertFalse({'telemetry','task','evaluation_z_cm','bottle_xyz'} & d.keys())
        self.assertFalse(d['lifted'])
