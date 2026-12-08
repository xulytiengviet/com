import unittest
from com.core import *
from com.gao_import import adapt
class TestCore(unittest.TestCase):
    def test_symbols(self):
        for i in range(27):
            self.assertEqual(symbol(trits(i)),i)
            for p in range(-28,29): self.assertEqual(ring(ring(i,p),-p),i)
        for x in (-1,27,True):
            with self.assertRaises(ValueError): trits(x)
    def test_bytes(self):
        for s in ('abc xyz','Tôi yêu Việt Nam.','\x00🧪\n',''): self.assertEqual(decode(encode(s)),s)
        with self.assertRaises(UnicodeDecodeError): decode([282])
        with self.assertRaises(ValueError): decode([283])
    def test_gao(self):
        self.assertIsNone(adapt({'lang':'vie'}))
        r=dict(lang='vie',is_representative=True,contam_flags=[],pii_reviewed=True,license_spdx='CC0-1.0',license_evidence='review',source_locator='a:0',source='demo',group='a',text='Một câu.')
        self.assertEqual(adapt(r)['license'],'CC0-1.0')
        self.assertIsNone(adapt(r|{'contam_flags':['test']}))
