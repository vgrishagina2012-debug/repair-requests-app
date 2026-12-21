import os
import tempfile
import unittest
from database import DatabaseManager

class TestRepairServiceModule(unittest.TestCase):
    def setUp(self):
        fd, self.test_db_file = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.db = DatabaseManager(self.test_db_file)

    def tearDown(self):
        del self.db
        try:
            if os.path.exists(self.test_db_file):
                os.remove(self.test_db_file)
        except PermissionError:
            pass

    def test_authentication_success_and_fail(self):
        valid_user = self.db.authenticate_user("manager", "1234")
        self.assertIsNotNone(valid_user)
        self.assertEqual(valid_user[2], "Менеджер")

        invalid_user = self.db.authenticate_user("manager", "wrong_pass")
        self.assertIsNone(invalid_user)

    def test_add_and_get_request(self):
        new_id = self.db.add_request(
            "2026-12-15",
            "2026-12-20",
            1,
            "Samsung RB37",
            "Шумит компрессор",
            "Соколов Игорь",
            "+79990001122",
            1,
            2
        )
        record = self.db.get_request_by_id(new_id)
        self.assertIsNotNone(record)
        self.assertEqual(record[5], "Samsung RB37")

    def test_update_request_and_manager_extension(self):
        self.db.update_request(
            2,
            "2026-12-30",
            None,
            2,
            "Bosch Serie 4",
            "Не сливает воду при отжиме",
            "Морозова Анна",
            "+79004445566",
            3,
            3,
            "Срок продлён менеджером по согласованию с клиентом"
        )
        updated = self.db.get_request_by_id(2)
        self.assertEqual(updated[3], "2026-12-30")
        self.assertEqual(updated[11], "Срок продлён менеджером по согласованию с клиентом")

    def test_search_requests(self):
        found = self.db.get_all_requests("LG GA-B459")
        self.assertEqual(len(found), 1)

        not_found = self.db.get_all_requests("НесуществующаяМодельXYZ")
        self.assertEqual(len(not_found), 0)

    def test_delete_request(self):
        self.db.delete_request(1)
        deleted = self.db.get_request_by_id(1)
        self.assertIsNone(deleted)

    def test_statistics_calculation(self):
        count = self.db.get_completed_requests_count()
        self.assertEqual(count, 1)

        avg_days = self.db.calculate_average_repair_days()
        self.assertEqual(avg_days, 3.0)

if __name__ == "__main__":
    unittest.main()