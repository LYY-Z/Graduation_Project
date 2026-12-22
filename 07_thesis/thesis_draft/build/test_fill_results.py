# -*- coding: utf-8 -*-
"""fill_results.py 的单元测试：python -m unittest discover -s build"""
import csv
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fill_results as fr  # noqa: E402

REG = {'H': {'type': '人工句'}, 'H2': {'type': '人工句'}, 'n': {'type': '数值'},
       'm': {'type': '数值(句内)'}, 'a': {'type': '自动句'}}


def mark(key, body):
    return '<!--F:%s-->%s<!--/F-->' % (key, body)


NESTED = '前。' + mark('H', '共享网络 ' + mark('n', '4') + ' 个种子，差值 ' + mark('m', '【待填:m】') + '。') + '后。'


class ApplyMarks(unittest.TestCase):
    def test_outer_unselected_keeps_text_and_fills_inner(self):
        self.assertEqual(fr.apply_marks(NESTED, {'n': '5', 'm': '0.1'}),
                         '前。' + mark('H', '共享网络 5 个种子，差值 0.1。') + '后。')

    def test_outer_selected_replaces_whole_span(self):
        self.assertEqual(fr.apply_marks(NESTED, {'H': '改写句。', 'n': '5'}), '前。改写句。后。')

    def test_inner_without_data_is_kept(self):
        self.assertEqual(fr.apply_marks(NESTED, {}), NESTED)

    def test_siblings_after_nested_span(self):
        text = NESTED + mark('n', '旧')
        self.assertTrue(fr.apply_marks(text, {'n': '5'}).endswith('后。5'))

    def test_position_given_to_adapter(self):
        seen = []
        fr.apply_marks(NESTED, {'n': '5'}, lambda pos, fill: seen.append(pos) or fill)
        self.assertEqual(seen, [NESTED.index('<!--F:n-->')])


class CheckSource(unittest.TestCase):
    def errors(self, text):
        return fr.check_source('x.md', text, REG)

    def test_numeric_inside_human_is_allowed(self):
        self.assertEqual(self.errors(NESTED), [])

    def test_other_nestings_are_errors(self):
        for outer, inner in (('n', 'm'), ('H', 'H2'), ('n', 'H'), ('H', 'a'), ('a', 'n')):
            e = self.errors(mark(outer, 'x' + mark(inner, 'y')))
            self.assertEqual(len(e), 1, (outer, inner, e))
            self.assertIn('嵌套', e[0])

    def test_numeric_inside_numeric_inside_human(self):
        self.assertEqual(len(self.errors(mark('H', mark('n', mark('m', 'y'))))), 1)

    def test_unpaired(self):
        self.assertIn('没有结束', self.errors('<!--F:H-->a' + mark('n', 'b'))[0])
        self.assertIn('多出的结束标记', self.errors(mark('n', 'b') + '<!--/F-->')[0])

    def test_unregistered_inner_and_placeholder(self):
        e = self.errors(mark('H', mark('zz', '1') + '【待填:yy】'))
        self.assertEqual(sorted(x.split()[-1] for x in e), ['yy', 'zz'])

    def test_unregistered_direct_reference(self):
        e = self.errors('<!-- {{gone}} -->\nk=1 时为 {{V.ls.k1}}，上限 {{n}}。')
        self.assertEqual(e, ['x.md:2 未登记的键 V.ls.k1'])

    def test_residual_braces(self):
        self.assertEqual(len(fr.check_output('x.md', '差值 {{n}}。')), 1)
        self.assertEqual(fr.check_output('x.md', '公式 $x_{{10}}$。'), [])


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.src, self.out, self.readout = (os.path.join(self.tmp, x) for x in ('src', 'out', 'readout'))
        os.makedirs(self.src)
        os.makedirs(self.readout)
        with io.open(os.path.join(self.readout, 'T.csv'), 'w', encoding='utf-8') as f:
            f.write('种子,v\n1,0.5\n2,0.7\n')
        cols = ['key', 'type', 'file', 'line', 'location', 'meaning', 'source', 'format', 'depends'] + \
               [p + x for x in 'ABCD' for p in ('cond', 'alt')]
        with io.open(os.path.join(self.src, 'FILL_MAP.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, cols, restval='')
            w.writeheader()
            w.writerow({'key': 'num', 'type': '数值', 'source': 'mean|T||v'})
            w.writerow({'key': 'H', 'type': '人工句', 'condA': '更高', 'altA': '均值为 {{num}}，更高。'})
        self.write('ch1.md', mark('H', '均值为 ' + mark('num', '【待填:num】') + '。') + '\n')

    def write(self, name, text):
        with io.open(os.path.join(self.src, name), 'w', encoding='utf-8') as f:
            f.write(text)

    def run_fill(self, choices):
        self.write('FILL_CHOICES.json', json.dumps(choices))
        argv = ['fill_results.py', '--src', self.src, '--out', self.out, '--readout', self.readout]
        with mock.patch.object(sys, 'argv', argv), mock.patch.object(fr, 'figures', return_value=([], [], {})), \
                mock.patch.object(sys, 'stdout', io.StringIO()):
            fr.main()                 # 有错误时 sys.exit(1)，测试随之失败
        with io.open(os.path.join(self.out, 'ch1.md'), encoding='utf-8') as f:
            return f.read().strip()

    def test_direct_reference_next_to_marks(self):
        self.write('ch1.md', '均值 {{num}}，' + mark('H', '另一处 {{num}}。'))
        self.assertEqual(self.run_fill({}), '均值 0.600，' + mark('H', '另一处 0.600。'))

    def test_unselected(self):
        self.assertEqual(self.run_fill({'H': ''}), mark('H', '均值为 0.600。'))

    def test_selected(self):
        self.assertEqual(self.run_fill({'H': 'A'}), '均值为 0.600，更高。')


if __name__ == '__main__':
    unittest.main()
