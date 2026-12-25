"""Offline unit tests. No third-party model code, checkpoints or network."""
import hashlib
import importlib.util
import io
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from blind import minimind as mm


class IntegrityTests(unittest.TestCase):
    def test_bad_fetch_rejected_before_publication(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            data = b'valid'
            files = {'tiny': (len(data), hashlib.sha256(data).hexdigest())}
            with patch.object(mm, 'FILES', files), patch.object(mm, 'urlopen') as fetch:
                fetch.return_value = io.BytesIO(b'wrong')
                with self.assertRaises(ValueError):
                    mm.download(folder)
                self.assertEqual(list(folder.iterdir()), [])
                fetch.return_value = io.BytesIO(data)
                mm.download(folder)
                self.assertTrue(mm.check(folder / 'tiny'))
                self.assertIn('/resolve/' + mm.REV + '/tiny', fetch.call_args.args[0])
                mm.download(folder)
                self.assertEqual(fetch.call_count, 2)

    def test_offline_loader_rejects_bad_files(self):
        with tempfile.TemporaryDirectory() as work, patch.object(mm, 'urlopen') as fetch:
            (Path(work) / 'config.json').write_text('{}')
            with self.assertRaises(ValueError):
                mm.load(work)
            fetch.assert_not_called()

    def test_exact_single_turn_template(self):
        self.assertEqual(mm.chat('X'), '<|im_start|>system\nYou are a helpful assistant<|im_end|>\n'
                         '<|im_start|>user\nX<|im_end|>\n<|im_start|>assistant\n')

    def test_seeded_gumbel_tail_distribution(self):
        # Unit-temperature probabilities conditional on excluding the retained expert.
        logits = list(map(math.log, [100, 1, 2, 5]))
        def choices(layer, pos):
            return [mm._draw_second(logits, 0, key, layer, pos) for key in range(1024)]
        draw = choices(0, 5)
        self.assertNotIn(0, draw)
        for i, p in enumerate([0, .125, .25, .625]):
            self.assertAlmostEqual(draw.count(i) / len(draw), p, delta=.055)
        self.assertNotEqual(draw, choices(1, 5))
        self.assertNotEqual(draw, choices(0, 6))


@unittest.skipUnless(importlib.util.find_spec('torch'), 'CPU torch unavailable')
class DispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import torch
        cls.torch = torch
        cls.cfg = dict(hidden_size=8, intermediate_size=12, num_hidden_layers=1,
                       num_attention_heads=2, num_key_value_heads=1, vocab_size=10,
                       n_routed_experts=4, num_experts_per_tok=2, n_shared_experts=1,
                       max_seq_len=40, rms_norm_eps=1e-5, rope_theta=1e6)
        g = torch.Generator().manual_seed(7)
        cls.state = {k: torch.randn(*s, generator=g) / 3 for k, s in mm.shapes(cls.cfg).items()}
        cls.state['lm_head.weight'] = cls.state['model.embed_tokens.weight']

    def test_mixture_matches_dense_reference(self):
        t = self.torch
        weights = self.state
        x = t.arange(24, dtype=t.float32).view(3, 8) / 11
        prefix = 'model.layers.0.mlp.'
        trace = []
        y = mm.mix(x, weights, prefix, self.cfg, trace)
        def ff(expert):
            def mat(s):
                return x @ weights[prefix + expert + '.' + s + '_proj.weight'].T
            return (t.nn.functional.silu(mat('gate')) * mat('up')) @ weights[prefix + expert + '.down_proj.weight'].T
        logits = x @ weights[prefix + 'gate.weight'].T
        mask = logits.argsort(dim=1, descending=True).argsort(dim=1) < 2
        probs = logits.masked_fill(~mask, -t.inf).softmax(-1)
        ref = sum(probs[:, i:i+1] * ff('experts.' + str(i)) for i in range(4)) + ff('shared_experts.0')
        t.testing.assert_close(y, ref)
        self.assertEqual(trace[0]['counts'], mask.sum(0).tolist())
        self.assertTrue(trace[0]['dispatch_matches'])

    def test_batch_and_input_validation(self):
        t = self.torch
        model = mm.Reader(self.cfg, self.state, None)
        out = model.logits([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(tuple(out.shape), (2, 10))
        t.testing.assert_close(out[0], model.logits([[1, 2, 3]])[0])
        for bad in ([], [[]], [[1], [1, 2]], [[-1]], [[10]], [[1] * 41]):
            with self.assertRaises(ValueError):
                model.logits(bad)
        with self.assertRaises(ValueError):
            mm.Reader(self.cfg, dict(self.state, invalid=t.ones(1)), None)

    def test_routing_replay_on_extension_and_batch_reordering(self):
        t = self.torch
        cfg = dict(self.cfg, num_hidden_layers=3)
        state = dict(self.state)
        for k, w in self.state.items():
            if k.startswith('model.layers.0.'):
                for layer in (1, 2):
                    state[k.replace('layers.0.', f'layers.{layer}.')] = w
        model = mm.Reader(cfg, state, None)
        batch = [[1, 2, 3], [4, 5, 6]]
        keys = [982, 113]
        plain = model.logits(batch)
        ordinary, empty = model.routed(batch, [], keys)
        self.assertTrue(t.equal(ordinary, plain))
        self.assertEqual(empty, [[], []])
        a, first = model.routed(batch, [-1], keys)
        b, replay = model.routed([row + [7, 8] for row in batch], [2, -1], keys)
        self.assertEqual(tuple(b.shape), (2, 10))
        self.assertNotEqual(first, [[], []])
        self.assertFalse(t.equal(a, plain))
        for i in range(len(batch)):
            self.assertEqual([x[0] for x in replay[i]], [2, 4] * 3)
            self.assertEqual(first[i], replay[i][::2])
            for _, local, actual in replay[i]:
                self.assertEqual(actual[0], local[0])
                self.assertEqual(len(set(actual)), 2)
        again, reverse = model.routed(batch[::-1], [2], keys[::-1])
        self.assertEqual(first, reverse[::-1])
        t.testing.assert_close(a, again.flip(0))
        changed, different = model.routed(batch, [-1], [77, 78])
        self.assertNotEqual(first, different)
        self.assertFalse(t.equal(a, changed))
        repeat, same = model.routed(batch, [-1], keys)
        self.assertEqual(first, same)
        self.assertTrue(t.equal(a, repeat))
        self.assertTrue(t.equal(plain, model.logits(batch)))

    def test_routed_dispatch_matches_independent_dense_mixture(self):
        t = self.torch
        x = t.arange(48, dtype=t.float32).view(2, 3, 8) / 17
        w, prefix = self.state, 'model.layers.0.mlp.'
        trace = [[], []]
        y = mm.mix(x, w, prefix, self.cfg, route=([1, 2], [101, 202], trace), layer=0)
        gate = x @ w[prefix + 'gate.weight'].T
        top = gate.argsort(descending=True, dim=-1)[..., :2]
        original = top.clone()
        for row, entries in enumerate(trace):
            self.assertEqual([e[0] for e in entries], [1, 2])
            for pos, local, actual in entries:
                self.assertEqual(local, original[row, pos].tolist())
                top[row, pos] = t.tensor(actual)
        self.assertFalse(t.equal(top, original))
        masked = t.full_like(gate, -t.inf).scatter_(-1, top, gate.gather(-1, top))
        probs = masked.softmax(-1)
        def ff(expert):
            def mat(s):
                return x @ w[prefix + expert + '.' + s + '_proj.weight'].T
            return (t.nn.functional.silu(mat('gate')) * mat('up')) @ w[prefix + expert + '.down_proj.weight'].T
        dense = sum(probs[..., i:i+1] * ff('experts.' + str(i)) for i in range(4))
        t.testing.assert_close(y, dense + ff('shared_experts.0'))
        t.testing.assert_close(y[:, 0], mm.mix(x, w, prefix, self.cfg)[:, 0])

    def test_invalid_routing_schedule(self):
        model = mm.Reader(self.cfg, self.state, None)
        for positions, keys in [([-4], [11]), ([3], [11]), ([2, -1], [11]),
                                ([1.5], [11]), ([2], []), ([2], ['11']), ([2], [1, 2])]:
            with self.assertRaises(ValueError):
                model.routed([[1, 2, 3]], positions, keys)
