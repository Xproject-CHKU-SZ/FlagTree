"""Lazy full-packet DMA reuse, conflict checks and independent completion fences."""
import json
import os
from pathlib import Path
import subprocess
import unittest


class InvariantPacketTests(unittest.TestCase):
    source = Path(__file__).with_name('dma-invariant-packet.ll').read_text()

    def lower(self, source):
        result = subprocess.run([os.environ['XPU_DMA_OPT'], '--sync'], input=source,
                                text=True, capture_output=True, check=True)
        return result.stdout, json.loads(result.stderr.splitlines()[-1])

    def test_lazy_reads_and_physical_alias_guard(self):
        for reverse in (False, True):
            source = self.source
            if reverse:
                source = source.replace('label %full, label %partial', 'label %partial, label %full')
            ir, stats = self.lower(source)
            self.assertEqual(stats['invariant_packets'], 1)
            self.assertEqual(stats['grouped_load_waits'], 2)
            self.assertNotIn('gm2lm', ir.split('pre:', 1)[1].split('loop:', 1)[0])
            self.assertIn('[ false, %pre ]', ir)
            self.assertIn('[ false, %partial ]', ir)
            self.assertIn('ptr addrspace(1) %alternate, i32 0, i32 2', ir)
            self.assertIn('ptrtoint ptr addrspace(1) %out to i64', ir)
            self.assertIn('ptrtoint ptr addrspace(1) %slot to i64', ir)
            self.assertIn('icmp uge i64', ir)
            self.assertIn('icmp ule i64', ir)
            self.assertEqual(ir.count('fadd half'), 1)

    def test_unproved_writes_partial_packets_or_escapes(self):
        for before, after in (
            ('%tile = shl i32 %pid, 8', '%tile = shl i32 %pid, 7'),
            ('%slot, i32 0, i32 8', '%slot, i32 0, i32 4'),
            ('load half, ptr %b', 'load volatile half, ptr %b'),
            ('  %x =', '  store half 0.0, ptr %b\n  %x ='),
            ('  %x =', '  store half 0.0, ptr addrspace(1) %slot\n  %x ='),
            ('  %x =', '  call void @escape(ptr %b)\n  %x ='),
            ('  %x =', '  %opaque = call i32 asm "opaque $0, $1", "=r,r"(ptr addrspace(1) %slot)\n  %x ='),
            ('i32 %start, %grid', 'i32 %start, %core'),
        ):
            with self.subTest(after=after):
                _, stats = self.lower(self.source.replace(before, after) + '\ndeclare void @escape(ptr)\n')
                self.assertFalse(stats.get('invariant_packets', 0))

    def test_first_reader_can_prevent_wait_coalescing(self):
        source = self.source.replace('ptr %a, ptr addrspace(1) %dst, i32 0, i32 8)',
                                     'ptr %c, ptr addrspace(1) %dst, i32 0, i32 8)')
        _, stats = self.lower(source)
        self.assertEqual(stats['invariant_packets'], 1)
        self.assertEqual(stats['grouped_load_waits'], 0)
