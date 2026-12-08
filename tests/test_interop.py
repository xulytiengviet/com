import unittest
from com.interop import *
class Interop(unittest.TestCase):
    def test_core(self):
        c=verify_core();self.assertEqual(c["formal_surface_count"],23361);self.assertEqual(c["feature_abi"]["sizes"],[26,174,8,23363])
    def test_spans(self):
        s="Hòa AI 👋\ne\u0301";r=encode(s);self.assertTrue(validate(r));self.assertEqual("".join(x["text"] for x in r["spans"]),s)
        r["spans"][0]["ids"][0]=0
        with self.assertRaises(ValueError):validate(r)
    def test_teacher(self):
        r=dict(text="Tôi yêu tiếng Việt.",doc_id="demo",source="demo",url="https://example.org",license="CC0-1.0",attribution="demo",split="train");r["id"]=sha(r["text"])
        e=teacher_record(r,"toi",["tôi","tối"],[1.,0.],"a"*64,"b"*64);self.assertTrue(validate_teacher(e,r))
        with self.assertRaises(ValueError):teacher_record(r|{"split":"test"},"toi",["tôi","tối"],[1.,0.],"a"*64,"b"*64)
        with self.assertRaises(ValueError):teacher_record(r,"toi",["tôi","tối"],[float("nan"),0.],"a"*64,"b"*64)
