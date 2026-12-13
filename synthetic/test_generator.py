import struct
import unittest
from generator import SUPPORTED_TYPES, generate, record, validate

def split_records(blob):
    p = 0
    while p < len(blob):
        t, n, _ = struct.unpack_from("<BBH", blob, p); q, had = p + n, False
        while True:
            z = blob.find(b"\0", q)
            if z < 0: raise ValueError("unterminated fixture")
            if z == q: q += 1 if had else 2; break
            q, had = z + 1, True
        yield t, p; p = q

def strings_for_type(blob, wanted):
    for t, p in split_records(blob):
        if t != wanted: continue
        length = blob[p + 1]; q = p + length; values = []
        while blob[q] != 0:
            z = blob.index(0, q); values.append(blob[q:z].decode("ascii")); q = z + 1
        return values
    raise AssertionError(f"missing type {wanted}")

class Tests(unittest.TestCase):
    def test_10000_seeds(self):
        blobs = set(); expected = set(SUPPORTED_TYPES)
        for seed in range(10000):
            blob = generate(seed); rows = validate(blob); blobs.add(blob)
            self.assertEqual(rows[-1][0], 127)
            self.assertEqual(len(rows), 34)
            self.assertEqual({row[0] for row in rows}, expected)
        self.assertEqual(len(blobs), 10000)

    def test_reproducibility_and_boundaries(self):
        for seed in (-(1 << 63), -1, 0, 1, (1 << 32) - 1, 1 << 63):
            self.assertEqual(generate(seed), generate(seed))
        self.assertNotEqual(generate(0), generate(1))
        self.assertEqual(record(127, 0xffff), b"\x7f\x04\xff\xff\0\0")
        with self.assertRaisesRegex(ValueError, "unsupported type 126"): record(126, 0)
        with self.assertRaises((struct.error, OverflowError)): record(0, 0x10000)

    def test_identity_is_machine_wide_and_seed_specific(self):
        first, second = generate(100), generate(101)
        identity_types = (0, 1, 2, 3, 4, 7, 8, 9, 10, 17, 26, 27, 28, 29, 34, 35, 39, 41, 45)
        for type_id in identity_types:
            with self.subTest(type=type_id):
                self.assertNotEqual(strings_for_type(first, type_id), strings_for_type(second, type_id))
        serials = [
            strings_for_type(first, 1)[3], strings_for_type(first, 2)[3],
            strings_for_type(first, 3)[2], strings_for_type(first, 4)[3],
            strings_for_type(first, 39)[3],
        ]
        self.assertEqual(len(serials), len(set(serials)))
        dimm_serials = []
        for t, p in split_records(first):
            if t == 17:
                length = first[p + 1]; q = p + length; values = []
                while first[q] != 0:
                    z = first.index(0, q); values.append(first[q:z].decode("ascii")); q = z + 1
                dimm_serials.append(values[3])
        self.assertEqual(2, len(set(dimm_serials)))

    def test_malformed_and_reserved_rejected(self):
        cases = (b"", b"\x7f\x03\0\0\0\0", b"\x7f\x05\0\0\0",
                 b"\x7f\x04\0\0\0", b"\x7e\x04\0\0\0\0", b"\x7f\x04\0\0\xff\0")
        for blob in cases:
            with self.subTest(blob=blob), self.assertRaises((ValueError, UnicodeDecodeError)): validate(blob)

    def test_terminator_trailing_and_duplicate(self):
        blob = generate(1); records = list(split_records(blob))
        with self.assertRaisesRegex(ValueError, "missing type 127"): validate(blob[:records[-1][1]])
        with self.assertRaisesRegex(ValueError, "trailing"): validate(blob + b"x")
        damaged = bytearray(blob); damaged[records[1][1]+2:records[1][1]+4] = damaged[2:4]
        with self.assertRaisesRegex(ValueError, "duplicate handle"): validate(bytes(damaged))

    def test_all_references_rejected_when_corrupt(self):
        fields = {2:(7,), 4:(22,24,26), 14:(2,), 17:(0,), 19:(8,), 20:(8,10),
                  27:(0,), 35:(1,5), 39:(12,14,16), 44:(0,), 45:(19,)}
        original = generate(3); offsets = dict(split_records(original))
        for type_id, positions in fields.items():
            for field in positions:
                damaged = bytearray(original); pos = offsets[type_id] + 4 + field
                damaged[pos:pos+2] = b"\xad\xde"
                with self.subTest(type=type_id, field=field), self.assertRaisesRegex(ValueError, "bad reference"):
                    validate(bytes(damaged))

if __name__ == "__main__": unittest.main()
