"""Decoder A of package P7 (the dtSFM-style decoder): a cross-attentive autoregressive Transformer trained from scratch.
4 pre-norm blocks (causal self-attention, cross-attention to the projected per-token statement features, feed-forward 2048), model dimension 512, 8 heads, learned positions, tied embeddings. About 27 million parameters."""
import math
import torch, torch.nn as nn, torch.nn.functional as Fn
import os
V, MAXLEN, MAXMEM, DIN = 16000, 512, 1024, 3584
# P8 scaling, size axis (30 November 2026): copy of gate29_model.py of P7 with the dimensions read from the environment (default: decoder A of P7, 4 layers, 512, 8 heads, 2,048)
D, NH, FF, NL = int(os.environ.get("DEC_D", "512")), int(os.environ.get("DEC_NH", "8")), int(os.environ.get("DEC_FF", "2048")), int(os.environ.get("DEC_NL", "4"))
class Block(nn.Module):
    def __init__(s):
        super().__init__(); s.n1 = nn.LayerNorm(D); s.qkv = nn.Linear(D, 3 * D); s.o1 = nn.Linear(D, D); s.n2 = nn.LayerNorm(D); s.q2 = nn.Linear(D, D); s.kv2 = nn.Linear(D, 2 * D); s.o2 = nn.Linear(D, D)
        s.n3 = nn.LayerNorm(D); s.ff = nn.Sequential(nn.Linear(D, FF), nn.GELU(), nn.Linear(FF, D)); s.drop = nn.Dropout(0.1)
    def heads(s, x): b, t, _ = x.shape; return x.view(b, t, NH, D // NH).transpose(1, 2)
    def forward(s, x, mem, mem_mask):
        b, t, _ = x.shape; q, k, v = s.qkv(s.n1(x)).chunk(3, -1); a = Fn.scaled_dot_product_attention(s.heads(q), s.heads(k), s.heads(v), is_causal=True, dropout_p=0.1 if s.training else 0.0)
        x = x + s.drop(s.o1(a.transpose(1, 2).reshape(b, t, D))); q = s.heads(s.q2(s.n2(x))); k, v = s.kv2(mem).chunk(2, -1)
        a = Fn.scaled_dot_product_attention(q, s.heads(k), s.heads(v), attn_mask=mem_mask, dropout_p=0.1 if s.training else 0.0); x = x + s.drop(s.o2(a.transpose(1, 2).reshape(b, t, D)))
        return x + s.drop(s.ff(s.n3(x)))
class DecoderA(nn.Module):
    def __init__(s, mu=None, sd=None):
        super().__init__(); s.emb = nn.Embedding(V, D); s.pos = nn.Embedding(MAXLEN, D); s.memproj = nn.Linear(DIN, D); s.mempos = nn.Embedding(MAXMEM, D); s.blocks = nn.ModuleList([Block() for _ in range(NL)]); s.nf = nn.LayerNorm(D); s.drop = nn.Dropout(0.1)
        s.register_buffer("mu", torch.zeros(DIN) if mu is None else mu); s.register_buffer("sd", torch.ones(DIN) if sd is None else sd)
        for e in (s.emb, s.pos, s.mempos): nn.init.normal_(e.weight, std=0.02)
    def memory(s, feats):
        """feats: (B, M, DIN) float16 padded; returns (B, M, D)"""
        m = ((feats.float() - s.mu) / s.sd).clamp(-10, 10); return s.memproj(m) + s.mempos(torch.arange(m.shape[1], device=m.device))[None]
    def forward(s, ids, feats, mem_len):
        b, t = ids.shape; mem = s.memory(feats); M = mem.shape[1]; mask = (torch.arange(M, device=ids.device)[None, :] < mem_len[:, None])[:, None, None, :]
        x = s.drop(s.emb(ids) + s.pos(torch.arange(t, device=ids.device))[None])
        for blk in s.blocks: x = blk(x, mem, mask)
        return Fn.linear(s.nf(x), s.emb.weight)
    @torch.no_grad()
    def sample(s, feats, mem_len, n, temperature=0.8, top_p=0.95, bos=1, eos=2, maxlen=MAXLEN, gen=None):
        """feats: (1, M, DIN); returns a list of n token lists"""
        dev = feats.device; mem = s.memory(feats); M = mem.shape[1]; H = D // NH; mask = (torch.arange(M, device=dev)[None, :] < mem_len[:, None])[:, None, None, :]
        ck = [blk.kv2(mem).chunk(2, -1) for blk in s.blocks]; ck = [(blk.heads(k).expand(n, -1, -1, -1), blk.heads(v).expand(n, -1, -1, -1)) for blk, (k, v) in zip(s.blocks, ck)]
        K = [torch.zeros(n, NH, maxlen, H, device=dev, dtype=mem.dtype) for _ in s.blocks]; Vc = [torch.zeros(n, NH, maxlen, H, device=dev, dtype=mem.dtype) for _ in s.blocks]
        tok = torch.full((n,), bos, device=dev, dtype=torch.long); out = torch.zeros(n, maxlen, dtype=torch.long, device=dev); done = torch.zeros(n, dtype=torch.bool, device=dev); lens = torch.zeros(n, dtype=torch.long, device=dev)
        for t in range(maxlen - 1):
            x = s.emb(tok) + s.pos.weight[t][None]; x = x[:, None]
            for li, blk in enumerate(s.blocks):
                q, k, v = blk.qkv(blk.n1(x)).chunk(3, -1); K[li][:, :, t] = blk.heads(k)[:, :, 0]; Vc[li][:, :, t] = blk.heads(v)[:, :, 0]
                a = Fn.scaled_dot_product_attention(blk.heads(q), K[li][:, :, :t + 1], Vc[li][:, :, :t + 1]); x = x + blk.o1(a.transpose(1, 2).reshape(n, 1, D))
                q = blk.heads(blk.q2(blk.n2(x))); a = Fn.scaled_dot_product_attention(q, ck[li][0], ck[li][1], attn_mask=mask); x = x + blk.o2(a.transpose(1, 2).reshape(n, 1, D)); x = x + blk.ff(blk.n3(x))
            logits = Fn.linear(s.nf(x[:, 0]), s.emb.weight).float() / temperature; probs = Fn.softmax(logits, -1)
            sp, si = probs.sort(-1, descending=True); cum = sp.cumsum(-1); sp[(cum - sp) > top_p] = 0; sp = sp / sp.sum(-1, keepdim=True)
            nxt = si.gather(1, torch.multinomial(sp, 1, generator=gen)).squeeze(1); nxt = torch.where(done, torch.zeros_like(nxt), nxt); out[:, t] = nxt; lens += (~done).long(); done = done | (nxt == eos); tok = nxt
            if done.all(): break
        res = out.cpu().tolist(); ln = lens.cpu().tolist(); return [r[:l] for r, l in zip(res, ln)]
