import unittest
from unittest.mock import MagicMock, patch
from modules.program import program

class TestProgramScheduling(unittest.TestCase):
    def create_mock_sprinkler(self, name, days, shift=0, duration=1, cycles=1, enabled=True):
        s = MagicMock()
        s.enabled = enabled
        s.name = name
        s.schedule.duration = duration
        s.schedule.cycles = cycles
        s.schedule.days = days
        s.schedule.shift = shift
        s.schedule.getCalculatedDays.return_value = days
        return s

    @patch('modules.program.program._getDayCounter')
    def test_sprinkler_scheduling(self, mock_day_counter):
        # Create sprinklers for this test
        s1 = self.create_mock_sprinkler("Sprinkler 1", days=1)
        s2 = self.create_mock_sprinkler("Sprinkler 2", days=2)
        s3 = self.create_mock_sprinkler("Sprinkler 3", days=3)

        # We will use all 3 sprinklers for this test
        sprinklers = [s1, s2, s3]

        # Test Run 1: Day 120 (A multiple of 1, 2, and 3 - so all align)
        mock_day_counter.return_value = 120
        prog_run_1 = program(sprinklers, scaling=1)
        self.assertEqual(prog_run_1.getDaysBeforeNextRun(), 0)
        self.assertIn("Sprinkler 1", prog_run_1.getNextRunSprinklers())
        self.assertIn("Sprinkler 2", prog_run_1.getNextRunSprinklers())
        self.assertIn("Sprinkler 3", prog_run_1.getNextRunSprinklers())

        # Test Run 2: The following day (Day 121 - Only Sprinkler 1 triggers)
        mock_day_counter.return_value = 121
        prog_run_2 = program(sprinklers, scaling=1)
        self.assertIn("Sprinkler 1", prog_run_2.getNextRunSprinklers())
        self.assertNotIn("Sprinkler 2", prog_run_2.getNextRunSprinklers())
        self.assertNotIn("Sprinkler 3", prog_run_2.getNextRunSprinklers())

        # Test Run 3: The next day (Day 122 - Sprinklers 1 and 2 trigger)
        mock_day_counter.return_value = 122
        prog_run_3 = program(sprinklers, scaling=1)
        self.assertIn("Sprinkler 1", prog_run_3.getNextRunSprinklers())
        self.assertIn("Sprinkler 2", prog_run_3.getNextRunSprinklers())
        self.assertNotIn("Sprinkler 3", prog_run_3.getNextRunSprinklers())

        # Test Run 4: Fast forward to next full sync (Day 126 - LCM of 1, 2, and 3 is 6 days)
        mock_day_counter.return_value = 126
        prog_run_4 = program(sprinklers, scaling=1)
        self.assertIn("Sprinkler 1", prog_run_4.getNextRunSprinklers())
        self.assertIn("Sprinkler 2", prog_run_4.getNextRunSprinklers())
        self.assertIn("Sprinkler 3", prog_run_4.getNextRunSprinklers())

    @patch('modules.program.program._getDayCounter')
    def test_shift_scheduling(self, mock_day_counter):
        # Note: We use days=2 (every other day) so the schedules can alternate. 
        # If days=1 (every day), a shift of 1 still results in the sprinkler running every day!
        s1 = self.create_mock_sprinkler("Sprinkler 1", days=2, shift=1)
        s2 = self.create_mock_sprinkler("Sprinkler 2", days=2, shift=0)

        sprinklers = [s1, s2]

        # Test Run 1: Even day (Day 100) - Sprinkler 2 runs, Sprinkler 1 is shifted to tomorrow
        mock_day_counter.return_value = 100
        prog_run_1 = program(sprinklers, scaling=1)
        self.assertNotIn("Sprinkler 1", prog_run_1.getNextRunSprinklers())
        self.assertIn("Sprinkler 2", prog_run_1.getNextRunSprinklers())

        # Test Run 2: Odd day (Day 101) - Sprinkler 1 runs, Sprinkler 2 waits for tomorrow
        mock_day_counter.return_value = 101
        prog_run_2 = program(sprinklers, scaling=1)
        self.assertIn("Sprinkler 1", prog_run_2.getNextRunSprinklers())
        self.assertNotIn("Sprinkler 2", prog_run_2.getNextRunSprinklers())

if __name__ == '__main__':
    unittest.main()
