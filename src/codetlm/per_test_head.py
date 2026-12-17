"""PerTestHead: which test of the suite does an edited program fail?

An edited-program tower and a test tower (each 3,584 -> 768 -> 512, GELU, dropout 0.1, L2 normalisation) plus a learned log-scale and a
scalar bias. The logit of a (program, test) pair is exp(log_t) * cos(program, test) + bias; a high logit means the program passes the test.
Trainable parameters: 6,294,018 (two towers of 3,147,008, log_t and bias).

The test text given to the frozen encoder is `format_test(input, output)`.
"""
from __future__ import annotations

import torch
import torch.nn as nn

from .pair_head import Tower, _fetch


def format_test(test_input: str, test_output: str) -> str:
    """Text of one test as the encoder saw it in training: input and output, truncated to 6,000 and 2,000 characters."""
    return "input:\n%s\noutput:\n%s" % (test_input[:6000], test_output[:2000])


class PerTestHead(nn.Module):
    def __init__(self, log_t: float = 2.3):
        super().__init__()
        self.hv, self.ht = Tower(), Tower()
        self.log_t = nn.Parameter(torch.tensor(float(log_t)))
        self.bias = nn.Parameter(torch.tensor(0.0))

    def logits(self, program_feats: torch.Tensor, test_feats: torch.Tensor) -> torch.Tensor:
        """program_feats (B, 3584); test_feats (B, K, 3584) (zero rows for padding are masked by the caller). Returns (B, K) logits."""
        ev = self.hv(program_feats)
        et = self.ht(test_feats.reshape(-1, test_feats.shape[-1])).view(test_feats.shape[0], test_feats.shape[1], -1)
        return self.log_t.exp() * (ev.unsqueeze(1) * et).sum(-1) + self.bias

    @classmethod
    def from_pretrained(cls, repo_or_dir: str, subfolder: str = "per_test_head", seed: int = 0, token=None, device: str = "cpu"):
        from safetensors.torch import load_file

        path = _fetch(repo_or_dir, "%s/seed_%d.safetensors" % (subfolder, seed), token)
        model = cls()
        model.load_state_dict(load_file(path))
        return model.to(device).eval()

    @classmethod
    def from_legacy_checkpoint(cls, path: str):
        """Read a research checkpoint {state, epoch, val_auc, seed} written by the training script."""
        ck = torch.load(path, map_location="cpu", weights_only=False)
        model = cls()
        model.load_state_dict(ck["state"])
        return model.eval()
