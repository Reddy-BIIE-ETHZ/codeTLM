"""CrossAttentionDecoder: the codeTLM decoder.

A pre-norm autoregressive Transformer decoder trained from random initialisation on verified passing programs. At every block it
cross-attends to the unpooled states of a problem (frozen Qwen2.5-Coder-7B, layer 18, first token dropped, at most 1,024 positions),
projected from 3,584 to the model width. Byte-level BPE vocabulary of 16,000 tokens, at most 512 program tokens, tied embeddings,
learned positions.

Three sizes (trainable parameters): 7.5M (7,514,368), 27.6M (27,631,104) and 92M (91,836,672).
"""
from __future__ import annotations

from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F

VOCAB, MAXLEN, MAXMEM, D_IN = 16000, 512, 1024, 3584


@dataclass(frozen=True)
class DecoderConfig:
    layers: int = 4
    d_model: int = 512
    heads: int = 8
    d_ff: int = 2048


CONFIGS = {
    "7.5M": DecoderConfig(layers=2, d_model=256, heads=4, d_ff=1024),
    "27.6M": DecoderConfig(layers=4, d_model=512, heads=8, d_ff=2048),
    "92M": DecoderConfig(layers=8, d_model=768, heads=12, d_ff=3072),
}


class Block(nn.Module):
    def __init__(self, c: DecoderConfig):
        super().__init__()
        d = c.d_model
        self.nh = c.heads
        self.d = d
        self.n1, self.qkv, self.o1 = nn.LayerNorm(d), nn.Linear(d, 3 * d), nn.Linear(d, d)
        self.n2, self.q2, self.kv2, self.o2 = nn.LayerNorm(d), nn.Linear(d, d), nn.Linear(d, 2 * d), nn.Linear(d, d)
        self.n3 = nn.LayerNorm(d)
        self.ff = nn.Sequential(nn.Linear(d, c.d_ff), nn.GELU(), nn.Linear(c.d_ff, d))
        self.drop = nn.Dropout(0.1)

    def heads(self, x):
        b, t, _ = x.shape
        return x.view(b, t, self.nh, self.d // self.nh).transpose(1, 2)

    def forward(self, x, mem, mem_mask):
        b, t, _ = x.shape
        q, k, v = self.qkv(self.n1(x)).chunk(3, -1)
        a = F.scaled_dot_product_attention(self.heads(q), self.heads(k), self.heads(v), is_causal=True, dropout_p=0.1 if self.training else 0.0)
        x = x + self.drop(self.o1(a.transpose(1, 2).reshape(b, t, self.d)))
        q = self.heads(self.q2(self.n2(x)))
        k, v = self.kv2(mem).chunk(2, -1)
        a = F.scaled_dot_product_attention(q, self.heads(k), self.heads(v), attn_mask=mem_mask, dropout_p=0.1 if self.training else 0.0)
        x = x + self.drop(self.o2(a.transpose(1, 2).reshape(b, t, self.d)))
        return x + self.drop(self.ff(self.n3(x)))


class CrossAttentionDecoder(nn.Module):
    """mu and sd are the per-dimension statistics of the training problems' token states (buffers, 3,584 values each)."""

    def __init__(self, config: DecoderConfig = CONFIGS["27.6M"], mu=None, sd=None):
        super().__init__()
        self.config = config
        d = config.d_model
        self.emb, self.pos = nn.Embedding(VOCAB, d), nn.Embedding(MAXLEN, d)
        self.memproj, self.mempos = nn.Linear(D_IN, d), nn.Embedding(MAXMEM, d)
        self.blocks = nn.ModuleList([Block(config) for _ in range(config.layers)])
        self.nf = nn.LayerNorm(d)
        self.drop = nn.Dropout(0.1)
        self.register_buffer("mu", torch.zeros(D_IN) if mu is None else mu)
        self.register_buffer("sd", torch.ones(D_IN) if sd is None else sd)
        for e in (self.emb, self.pos, self.mempos):
            nn.init.normal_(e.weight, std=0.02)

    def memory(self, feats: torch.Tensor) -> torch.Tensor:
        """feats (B, M, 3584) float16, padded; returns (B, M, d_model)."""
        m = ((feats.float() - self.mu) / self.sd).clamp(-10, 10)
        return self.memproj(m) + self.mempos(torch.arange(m.shape[1], device=m.device))[None]

    def forward(self, ids, feats, mem_len):
        b, t = ids.shape
        mem = self.memory(feats)
        mask = (torch.arange(mem.shape[1], device=ids.device)[None, :] < mem_len[:, None])[:, None, None, :]
        x = self.drop(self.emb(ids) + self.pos(torch.arange(t, device=ids.device))[None])
        for blk in self.blocks:
            x = blk(x, mem, mask)
        return F.linear(self.nf(x), self.emb.weight)

    @torch.no_grad()
    def sample(self, feats, mem_len, n, temperature=0.8, top_p=0.95, bos=1, eos=2, maxlen=MAXLEN, gen=None):
        """feats (1, M, 3584); returns a list of n token-id lists (the end token included when reached)."""
        dev = feats.device
        mem = self.memory(feats)
        mask = (torch.arange(mem.shape[1], device=dev)[None, :] < mem_len[:, None])[:, None, None, :]
        nh, d = self.config.heads, self.config.d_model
        hd = d // nh
        ck = [blk.kv2(mem).chunk(2, -1) for blk in self.blocks]
        ck = [(blk.heads(k).expand(n, -1, -1, -1), blk.heads(v).expand(n, -1, -1, -1)) for blk, (k, v) in zip(self.blocks, ck)]
        K = [torch.zeros(n, nh, maxlen, hd, device=dev, dtype=mem.dtype) for _ in self.blocks]
        V = [torch.zeros(n, nh, maxlen, hd, device=dev, dtype=mem.dtype) for _ in self.blocks]
        tok = torch.full((n,), bos, device=dev, dtype=torch.long)
        out = torch.zeros(n, maxlen, dtype=torch.long, device=dev)
        done = torch.zeros(n, dtype=torch.bool, device=dev)
        lens = torch.zeros(n, dtype=torch.long, device=dev)
        for t in range(maxlen - 1):
            x = (self.emb(tok) + self.pos.weight[t][None])[:, None]
            for li, blk in enumerate(self.blocks):
                q, k, v = blk.qkv(blk.n1(x)).chunk(3, -1)
                K[li][:, :, t] = blk.heads(k)[:, :, 0]
                V[li][:, :, t] = blk.heads(v)[:, :, 0]
                a = F.scaled_dot_product_attention(blk.heads(q), K[li][:, :, : t + 1], V[li][:, :, : t + 1])
                x = x + blk.o1(a.transpose(1, 2).reshape(n, 1, d))
                q = blk.heads(blk.q2(blk.n2(x)))
                a = F.scaled_dot_product_attention(q, ck[li][0], ck[li][1], attn_mask=mask)
                x = x + blk.o2(a.transpose(1, 2).reshape(n, 1, d))
                x = x + blk.ff(blk.n3(x))
            logits = F.linear(self.nf(x[:, 0]), self.emb.weight).float() / temperature
            probs = F.softmax(logits, -1)
            sp, si = probs.sort(-1, descending=True)
            cum = sp.cumsum(-1)
            sp[(cum - sp) > top_p] = 0
            sp = sp / sp.sum(-1, keepdim=True)
            nxt = si.gather(1, torch.multinomial(sp, 1, generator=gen)).squeeze(1)
            nxt = torch.where(done, torch.zeros_like(nxt), nxt)
            out[:, t] = nxt
            lens += (~done).long()
            done = done | (nxt == eos)
            tok = nxt
            if done.all():
                break
        return [r[:l] for r, l in zip(out.cpu().tolist(), lens.cpu().tolist())]

    @torch.no_grad()
    def generate(self, encoder, tokenizer, problem_text: str, n: int = 16, temperature: float = 0.8, top_p: float = 0.95, seed: int | None = None):
        """n programs for one problem text. `encoder` is a FrozenEncoder, `tokenizer` the tokenizers.Tokenizer of the repository."""
        dev = next(self.parameters()).device
        feats = encoder.encode_tokens(problem_text)[None].to(dev)
        mem_len = torch.tensor([feats.shape[1]], device=dev)
        gen = None if seed is None else torch.Generator(device=dev).manual_seed(seed)
        bos, eos = tokenizer.token_to_id("<bos>"), tokenizer.token_to_id("<eos>")
        seqs = self.sample(feats, mem_len, n, temperature=temperature, top_p=top_p, bos=bos, eos=eos, gen=gen)
        return [tokenizer.decode(q, skip_special_tokens=True) for q in seqs]

    @classmethod
    def from_pretrained(cls, repo_or_dir: str, subfolder: str = "decoder_27.6M_split_v3", seed: int = 0, size: str = "27.6M", token=None, device: str = "cpu"):
        """Load seed_{seed}.safetensors and the tokenizer from a Hugging Face repository (token=True while it is private) or a local directory."""
        from safetensors.torch import load_file

        from .pair_head import _fetch

        model = cls(CONFIGS[size])
        model.load_state_dict(load_file(_fetch(repo_or_dir, "%s/seed_%d.safetensors" % (subfolder, seed), token)))
        return model.to(device).eval()

    @staticmethod
    def load_tokenizer(repo_or_dir: str, subfolder: str = "decoder_27.6M_split_v3", token=None):
        from tokenizers import Tokenizer

        from .pair_head import _fetch

        return Tokenizer.from_file(_fetch(repo_or_dir, "%s/tokenizer.json" % subfolder, token))

    @classmethod
    def from_legacy_checkpoint(cls, path: str, size: str = "27.6M"):
        ck = torch.load(path, map_location="cpu", weights_only=False)
        model = cls(CONFIGS[size])
        model.load_state_dict(ck["state"] if "state" in ck else ck)
        return model.eval()
