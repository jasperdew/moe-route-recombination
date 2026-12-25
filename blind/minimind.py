"""Small CPU reader for one immutable MiniMind2-MoE snapshot.

Fetch explicitly with python -m blind.minimind fetch PATH. load(PATH) is offline.
Implements the single-user, no-tools chat template and FP32 inference only.
Architecture reference: model_minimind.py at REV, SHA-256
1e0d8e5364ddedac291f1077a2c99682ef93218fce601ed727fd63effb6c423a.
No downloaded Python or Jinja is evaluated. Use a current patched PyTorch.
"""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

REPO = 'jingyaogong/MiniMind2-MoE'
REV = '72268267a8f778df4c8caf2947df5e2d6a499938'
FILES = {
    'config.json': (853, '9ff131d8955c5c1ea7dbfbc16278465f830acb4e33ffe5a4e879657be71722d8'),
    'tokenizer.json': (439547, 'd98595c6aef70d95f72748582fb9b4f53d76dd58c1ae1dd702ad7c84e1caf5e4'),
    'tokenizer_config.json': (4506, '57edb808531fc23ff7c182a849c68a349c108d01bc4b6dbb5a6116785b85e562'),
    'pytorch_model.bin': (290118354, 'eda2077ba415f651ff07e3e1408d268e1dcdc15a86364454747753a5b12d9f0e'),
}


def check(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != FILES[path.name][0]:
        return False
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest() == FILES[path.name][1]


def download(folder):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    for name, (size, digest) in FILES.items():
        dest = folder / name
        if check(dest):
            continue
        if dest.exists() or dest.is_symlink():
            raise ValueError(f'Unexpected file at {dest}, choose an empty folder')
        url = f'https://huggingface.co/{REPO}/resolve/{REV}/{name}'
        verifier = hashlib.sha256()
        with NamedTemporaryFile(dir=folder, delete=False) as out:
            tmp = Path(out.name)
            try:
                with urlopen(url, timeout=90) as src:
                    while block := src.read(256 * 1024):
                        if out.tell() + len(block) > size:
                            raise ValueError(f'Oversized {name}')
                        verifier.update(block)
                        out.write(block)
                if out.tell() != size or verifier.hexdigest() != digest:
                    raise ValueError(f'Wrong length or digest for {name}')
                out.close()
                tmp.replace(dest)
                print(name, 'verified', flush=True)
            finally:
                tmp.unlink(missing_ok=True)


def chat(prompt):
    return ('<|im_start|>system\nYou are a helpful assistant<|im_end|>\n'
            f'<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n')


def shapes(cfg):
    """Complete expected state dict, including both names for the tied matrix."""
    d, ff = cfg['hidden_size'], cfg['intermediate_size']
    kv = d // cfg['num_attention_heads'] * cfg['num_key_value_heads']
    vocab = cfg['vocab_size']
    expected = {'model.embed_tokens.weight': (vocab, d), 'lm_head.weight': (vocab, d),
                'model.norm.weight': (d,)}
    for layer in range(cfg['num_hidden_layers']):
        p = f'model.layers.{layer}.'
        for norm in ('input_layernorm', 'post_attention_layernorm'):
            expected[p + norm + '.weight'] = (d,)
        for key in 'qkvo':
            expected[p + 'self_attn.' + key + '_proj.weight'] = (kv if key in 'kv' else d, d)
        expected[p + 'mlp.gate.weight'] = (cfg['n_routed_experts'], d)
        for group, n in [('experts', cfg['n_routed_experts']), ('shared_experts', cfg['n_shared_experts'])]:
            for i in range(n):
                base = p + f'mlp.{group}.{i}.'
                for key in ('gate', 'up', 'down'):
                    expected[base + key + '_proj.weight'] = (d, ff) if key == 'down' else (ff, d)
    return expected


def _draw_second(logits, first, key, layer, position):
    """Gumbel-max at unit temperature. A token's seed is independent of batch or suffix."""
    rng = random.Random(f'minimind-v1:{key}:{layer}:{position}')
    def jitter(i):
        # Open interval avoids a logarithm at zero, even for an extreme draw.
        u = (rng.getrandbits(52) + 0.5) * 2.0**-52
        return logits[i] - math.log(-math.log(u))
    return max((i for i in range(len(logits)) if i != first), key=jitter)


def mix(x, weights, prefix, cfg, trace=None, *, route=None, layer=None):
    """Use normalized softmax weights for the selected experts only, then add shared FFN."""
    import torch
    import torch.nn.functional as F

    def expert(z, key):
        p = prefix + key + '.'
        gate = F.silu(F.linear(z, weights[p + 'gate_proj.weight']))
        up = F.linear(z, weights[p + 'up_proj.weight'])
        return F.linear(gate * up, weights[p + 'down_proj.weight'])

    flat = x.reshape(-1, x.shape[-1])
    logits = F.linear(flat, weights[prefix + 'gate.weight'])
    scores = logits.softmax(-1)
    prob, ids = scores.topk(cfg['num_experts_per_tok'], dim=-1, sorted=False)
    if route is not None:
        positions, keys, traces = route
        if trace is not None or ids.shape[1] != 2 or layer is None:
            raise ValueError('Intervention requires a layer, top-2 routing and no ordinary trace')
        # Local refers to the current hidden state, including earlier interventions.
        selected = [r * x.size(1) + pos for r in range(len(keys)) for pos in positions]
        local = logits[selected].topk(2, dim=-1, sorted=True).indices.tolist()
        proposals = []
        for j, raw in enumerate(logits[selected].tolist()):
            row, pos = divmod(selected[j], x.size(1))
            first = local[j][0]
            proposals.append([first, _draw_second(raw, first, keys[row], layer, pos)])
        ids[selected] = torch.tensor(proposals, dtype=ids.dtype)
        # Jitter changes membership only. Use the original gate probabilities.
        prob = scores.gather(1, ids)
    prob = prob / (prob.sum(-1, keepdim=True) + 1e-20)
    output = torch.zeros_like(flat)
    audit = trace is not None or route is not None
    if audit:
        actual = torch.full_like(ids, -1)
    for i in range(cfg['n_routed_experts']):
        rows, slots = torch.where(ids == i)
        if rows.numel():
            contribution = expert(flat[rows], f'experts.{i}')
            output.index_add_(0, rows, contribution * prob[rows, slots, None])
            if audit:
                actual[rows, slots] = i
    for i in range(cfg['n_shared_experts']):
        output += expert(flat, f'shared_experts.{i}')
    if route is not None:
        if not torch.equal(actual, ids) or not torch.allclose(prob.sum(-1), torch.ones_like(prob[:, 0])):
            raise AssertionError('Routed expert dispatch or mixture normalization failure')
        for j, dispatched in enumerate(actual[selected].tolist()):
            row, pos = divmod(selected[j], x.size(1))
            if dispatched[0] != local[j][0] or len(set(dispatched)) != 2:
                raise AssertionError('Expected the local head and a distinct second expert')
            traces[row].append([pos, local[j], dispatched])
    if trace is not None:
        # Include ties at the cutoff without imposing a tie-break on topk.
        cutoff = scores.sort(descending=True).values[:, ids.shape[1] - 1:ids.shape[1]]
        valid = torch.equal(actual, ids) and bool((scores.gather(1, actual) >= cutoff).all())
        if not valid or not torch.allclose(prob.sum(-1), torch.ones_like(prob[:, 0])):
            raise AssertionError('Expert dispatch or mixture normalization failure')
        trace.append(dict(layer=prefix, counts=actual.flatten().bincount(minlength=scores.shape[1]).tolist(),
                          dispatch_matches=valid, last_experts=actual[-1].tolist()))
    return output.view_as(x)


class Reader:
    def __init__(self, cfg, state, tokenizer):
        import torch
        expected = shapes(cfg)
        if state.keys() != expected.keys():
            raise ValueError(f'Unexpected state dict keys: {set(state) ^ set(expected)}')
        for k, s in expected.items():
            w = state[k]
            if not isinstance(w, torch.Tensor) or w.shape != s or not w.is_floating_point():
                raise ValueError(f'Unexpected tensor {k}')
        if not torch.equal(state['lm_head.weight'], state['model.embed_tokens.weight']):
            raise ValueError('Snapshot does not have tied input and output embeddings')
        self.cfg, self.tokenizer = cfg, tokenizer
        self.weights = {k: v.float() for k, v in state.items() if k != 'lm_head.weight'}

    def tokens(self, s):
        return self.tokenizer.encode(s, add_special_tokens=False).ids

    def encode(self, user_prompt):
        return self.tokens(chat(user_prompt))

    def logits(self, batch_ids):
        import torch
        with torch.inference_mode():
            return self._forward(batch_ids)

    def routed(self, batch_ids, positions, keys):
        """Return CPU logits and one list per row of [absolute position, local IDs, actual IDs].

        Entries are ordered by layer, then position. Negative indices count from the
        end. To replay a prefix, pass its absolute positions again with the same keys.
        Empty positions use ordinary routing without collecting dispatch traces.
        """
        import torch
        batch = torch.as_tensor(batch_ids, device='cpu')
        if batch.ndim != 2 or not batch.numel():
            raise ValueError('Expected a non-empty rectangular batch')
        keys, positions = list(keys), list(positions)
        if len(keys) != batch.size(0) or any(type(k) is not int for k in keys):
            raise ValueError('Provide one integer key per batch row')
        width = batch.size(1)
        if any(type(p) is not int or not -width <= p < width for p in positions):
            raise ValueError('Position outside sequence or not an integer')
        absolute = sorted(p % width for p in positions)
        if len(set(absolute)) != len(absolute):
            raise ValueError('Repeated intervention position')
        traces = [[] for _ in keys]
        route = (absolute, keys, traces) if absolute else None
        with torch.inference_mode():
            result = self._forward(batch, route=route)
        if any(len(row) != len(absolute) * self.cfg['num_hidden_layers'] for row in traces):
            raise AssertionError('Incomplete intervention trace')
        return result, traces

    def routing_check(self):
        import torch
        trace = []
        ids = self.encode('1+2=')
        with torch.inference_mode():
            logits = self._forward([ids], trace)
        if len(trace) != self.cfg['num_hidden_layers'] or not torch.isfinite(logits).all():
            raise AssertionError('Incomplete routing trace or invalid logits')
        return dict(revision=REV, tokens=len(ids), top_k=self.cfg['num_experts_per_tok'],
                    shared=self.cfg['n_shared_experts'], layers=trace, dispatch_matches=True)

    def _forward(self, batch_ids, trace=None, route=None):
        import torch
        import torch.nn.functional as F
        cfg, w = self.cfg, self.weights
        ids = torch.as_tensor(batch_ids, device='cpu')
        if (ids.ndim != 2 or not ids.numel() or ids.size(1) > cfg['max_seq_len']
                or ids.dtype not in (torch.int32, torch.int64)
                or ids.min() < 0 or ids.max() >= cfg['vocab_size']):
            raise ValueError('Expected a non-empty rectangular batch of valid token IDs')
        embed = w['model.embed_tokens.weight']
        x = F.embedding(ids, embed)
        heads = cfg['num_attention_heads']
        dim = cfg['hidden_size'] // heads
        repeat = heads // cfg['num_key_value_heads']
        freq = 1.0 / (cfg['rope_theta'] ** (torch.arange(0, dim, 2).float() / dim))
        phase = torch.outer(torch.arange(ids.size(1)).float(), freq).repeat(1, 2)
        cos, sin = phase.cos(), phase.sin()

        def norm(z, name):
            return w[name + '.weight'] * (z * torch.rsqrt(z.square().mean(-1, keepdim=True) + cfg['rms_norm_eps']))

        def rotary(v):
            a, b = v.chunk(2, dim=-1)
            return v * cos + torch.cat((-b, a), dim=-1) * sin

        for layer in range(cfg['num_hidden_layers']):
            p = f'model.layers.{layer}.'
            z = norm(x, p + 'input_layernorm')
            def project(letter):
                v = F.linear(z, w[p + 'self_attn.' + letter + '_proj.weight'])
                return v.view(*ids.shape, -1, dim).transpose(1, 2)
            query = rotary(project('q'))
            key = rotary(project('k')).repeat_interleave(repeat, dim=1)
            value = project('v').repeat_interleave(repeat, dim=1)
            h = F.scaled_dot_product_attention(query, key, value, is_causal=True)
            x = x + F.linear(h.transpose(1, 2).reshape_as(x), w[p + 'self_attn.o_proj.weight'])
            x = x + mix(norm(x, p + 'post_attention_layernorm'), w, p + 'mlp.', cfg,
                        trace, route=route, layer=layer)
        return F.linear(norm(x[:, -1], 'model.norm'), embed)


def load(folder):
    """Verify local artifacts before parsing. No fallback to executable deserialization."""
    root = Path(folder)
    for name in FILES:
        if not check(root / name):
            raise ValueError(f'Missing or invalid pinned file {name}')
    import torch
    from tokenizers import Tokenizer
    cfg = json.loads((root / 'config.json').read_text())
    tokenizer = Tokenizer.from_file(str(root / 'tokenizer.json'))
    state = torch.load(root / 'pytorch_model.bin', map_location='cpu', weights_only=True)
    return Reader(cfg, state, tokenizer)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['fetch'])
    parser.add_argument('folder', type=Path)
    download(parser.parse_args().folder)
