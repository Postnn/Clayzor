"""Synthetic fixtures only. Does not read the user's project or execute product tests."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from check import audit, proof, results


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'package'
        self.root.mkdir()
        sink = redirect_stdout(io.StringIO())
        sink.__enter__()
        self.addCleanup(sink.__exit__, None, None, None)

    def write(self, name, data):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(data, encoding='utf-8')
        return file

    def trx(self, name, outcomes, summary='Completed'):
        body = ''.join(f'<UnitTestResult testName="Case" outcome="{o}"/>' for o in outcomes)
        return self.write(name, f'<TestRun xmlns="urn:trx"><Results>{body}</Results>'
                          f'<ResultSummary outcome="{summary}"/></TestRun>')

    def test_transition(self):
        self.assertEqual(proof(self.trx('r', ['Failed']), self.trx('g', ['Passed']), ['Case']), 0)

    def test_does_not_count_wrong_result(self):
        for state in [['NotExecuted'], ['Failed'], ['Passed', 'Passed']]:
            self.assertEqual(proof(self.trx('r', ['Failed']), self.trx('g', state), ['Case']), 1)

    def test_no_red(self):
        self.assertEqual(proof(self.trx('r', ['Passed']), self.trx('g', ['Passed']), ['Case']), 1)

    def test_same_file(self):
        r = self.trx('r', ['Passed'])
        with self.assertRaises(ValueError):
            proof(r, r, ['Case'])

    def test_summary(self):
        self.assertEqual(proof(self.trx('r', ['Failed']), self.trx('g', ['Passed'], 'Failed'), ['Case']), 1)

    def test_missing_name(self):
        self.assertEqual(proof(self.trx('r', ['Failed']), self.trx('g', ['Passed']), ['Absent']), 1)

    def test_empty(self):
        with self.assertRaises(ValueError):
            results(self.trx('g', []))

    def test_no_package(self):
        with self.assertRaises(ValueError):
            audit(self.root)

    def persons(self):
        self.write('Progress.csv', '\ufeffID;Статус\nP01;IMPLEMENTED')
        self.write('Interfaces.csv', 'Задание;Статус;Точка входа или операция\nP01;IMPLEMENTED;A')
        self.write('Checks.csv', 'ID;Статус;Тест или сценарий;Фактический результат;Сборка и свидетельство\n'
                   'P01-A;PASS;"Test;1";OK;evidence/log.md')
        self.write('evidence/log.md', 'trace')

    def test_persons(self):
        self.persons()
        self.assertEqual(audit(self.root), 0)
        self.write('Interfaces.csv', 'Задание;Статус;Точка входа или операция\nP01;TODO;A')
        self.assertEqual(audit(self.root), 1)

    def test_empty_evidence(self):
        self.persons()
        self.write('evidence/log.md', '')
        self.assertEqual(audit(self.root), 1)

    def test_csv_errors(self):
        self.persons()
        for bad in ['ID;Статус\nP01;TODO;extra', 'ID;Статус\nP01;TODO\nP01;PASS']:
            self.write('Progress.csv', bad)
            with self.assertRaises(ValueError):
                audit(self.root)

    def test_themes(self):
        self.write('Progress.csv', 'Task;Status\nF01;PASS')
        self.write('Interfaces.csv', 'Task;Вход;Status\nF01;search;VERIFIED')
        self.write('Checks.csv', 'ID;Task;Status;Evidence\nF01-01;F01;PASS;work/a.md — A')
        self.assertEqual(audit(self.root), 1)
        self.write('work/a.md', 'trace')
        self.assertEqual(audit(self.root), 0)
        self.write('Checks.csv', 'ID;Task;Status;Evidence\nF01-01;F01;TODO;')
        self.assertEqual(audit(self.root), 1)

    def test_manifest(self):
        self.write('manifest.json', json.dumps([dict(id='A01', cases=['A01-1'])]))
        header = 'ID;Задача;Ожидаемая проверка;Статус;Legacy;Clayzor;Доказательство;Отклонение\n'
        self.write('evidence/cases.csv', header + 'A01-1;A01;Search;NOT_RUN;;;;')
        row = 'A01-1;A01;Search;PASS;l;c;a.md;'
        self.write('work/review.csv', header + row)
        self.assertEqual(audit(self.root), 1)
        self.write('work/a.md', 'trace')
        self.assertEqual(audit(self.root), 0)
        self.write('work/review.csv', header + row.replace('Search', 'Other'))
        with self.assertRaises(ValueError):
            audit(self.root)


if __name__ == '__main__':
    unittest.main()
