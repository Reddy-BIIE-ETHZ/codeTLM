"""Frozen Qwen2.5-Coder-7B features: hidden_states[18], mean over the tokens without the first token.

The first token takes a large share of the attention and its state is an outlier, so it is left out of the mean.
Problems and programs are each encoded alone (no prompt). At most 1,024 tokens. bf16. The result is stored as float16.
"""
from __future__ import annotations

import torch

MODEL_ID = "Qwen/Qwen2.5-Coder-7B"
LAYER = 18
MAX_TOKENS = 1024
D_MODEL = 3584


class FrozenEncoder:
    """Frozen language model that turns texts into 3,584-dimensional vectors (0 trainable parameters)."""

    def __init__(self, model_id: str = MODEL_ID, layer: int = LAYER, max_tokens: int = MAX_TOKENS, device: str = "cuda", token=None):
        from transformers import AutoModel, AutoTokenizer

        self.layer, self.max_tokens, self.device = layer, max_tokens, device
        self.tok = AutoTokenizer.from_pretrained(model_id, token=token)
        self.model = AutoModel.from_pretrained(model_id, dtype=torch.bfloat16, attn_implementation="sdpa", token=token).to(device).eval()
        for p in self.model.parameters():
            p.requires_grad_(False)

    def _ids(self, text: str):
        ids = self.tok(text, truncation=True, max_length=self.max_tokens)["input_ids"]
        pad = self.tok.pad_token_id or 0
        return ids or [pad, pad]

    @torch.no_grad()
    def encode(self, texts, batch_tokens: int = 24000) -> torch.Tensor:
        """Mean-pooled layer-`layer` states without the first token; float16 tensor (n, 3584) on the CPU, in the order of `texts`."""
        enc = [self._ids(t) for t in texts]
        order = sorted(range(len(enc)), key=lambda i: len(enc[i]))
        batches, cur, curmax = [], [], 0
        for i in order:
            longest = max(curmax, len(enc[i]))
            if cur and longest * (len(cur) + 1) > batch_tokens:
                batches.append(cur)
                cur, curmax, longest = [], 0, len(enc[i])
            cur.append(i)
            curmax = longest
        if cur:
            batches.append(cur)
        out = torch.zeros((len(enc), D_MODEL), dtype=torch.float16)
        pad = self.tok.pad_token_id or 0
        for idx in batches:
            width = max(len(enc[i]) for i in idx)
            ids = torch.full((len(idx), width), pad, dtype=torch.long)
            mask = torch.zeros((len(idx), width), dtype=torch.long)
            for r, i in enumerate(idx):
                ids[r, : len(enc[i])] = torch.tensor(enc[i])
                mask[r, : len(enc[i])] = 1
            ids, mask = ids.to(self.device), mask.to(self.device)
            hs = self.model(input_ids=ids, attention_mask=mask, output_hidden_states=True).hidden_states[self.layer].float()
            m = mask.float()
            m[:, 0] = 0
            mean = (hs * m.unsqueeze(-1)).sum(1) / m.sum(1, keepdim=True).clamp(min=1)
            out[torch.tensor(idx)] = mean.cpu().to(torch.float16)
        return out

    @torch.no_grad()
    def encode_tokens(self, text: str) -> torch.Tensor:
        """Unpooled layer-`layer` states of one text without the first token, float16 (tokens - 1, 3584): the memory of the decoder."""
        ids = torch.tensor([self._ids(text)], device=self.device)
        hs = self.model(input_ids=ids, output_hidden_states=True).hidden_states[self.layer].float()
        return hs[0, 1:].cpu().to(torch.float16)
