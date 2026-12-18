"""GlobalPairHead: the ranking head of codeTLM, also read zero-shot as a mutational survival score.

Two independent towers (3,584 -> 768 -> 512, GELU, dropout 0.1, L2 normalisation) take the frozen-encoder vectors of a problem and of a
program. The score is the cosine of the two 512-vectors. Each tower carries the standardisation statistics (mu, sd) of its training
set as buffers. One learned log-temperature belongs to the training loss; the cosine score does not use it.

Parameters: 3,147,008 per tower, 6,294,016 for the pair, 6,294,017 with the learned log-temperature.
"""
from __future__ import annotations

import math
import torch
import torch.nn as nn
import torch.nn.functional as F

D_IN, D_HID, D_OUT = 3584, 768, 512


class Tower(nn.Module):
    def __init__(self, mu: torch.Tensor | None = None, sd: torch.Tensor | None = None):
        super().__init__()
        self.register_buffer("mu", torch.zeros(D_IN) if mu is None else mu)
        self.register_buffer("sd", torch.ones(D_IN) if sd is None else sd)
        self.net = nn.Sequential(nn.Linear(D_IN, D_HID), nn.GELU(), nn.Dropout(0.1), nn.Linear(D_HID, D_OUT))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.net((x.float() - self.mu) / self.sd), dim=-1)


class GlobalPairHead(nn.Module):
    """hq reads the problem, hp reads the program; log_temp is the learned log-temperature (initial log 0.07)."""

    def __init__(self):
        super().__init__()
        self.hq, self.hp = Tower(), Tower()
        self.log_temp = nn.Parameter(torch.tensor(math.log(0.07)))

    @torch.no_grad()
    def score(self, problem_feats: torch.Tensor, program_feats: torch.Tensor) -> torch.Tensor:
        """Cosine matrix (n_problems, n_programs). Rank programs within one problem; do not apply one cutoff across problems."""
        return self.hq(problem_feats) @ self.hp(program_feats).T

    @torch.no_grad()
    def rank(self, problem_feat: torch.Tensor, program_feats: torch.Tensor) -> torch.Tensor:
        """Indices of the programs, best first, for one problem vector of shape (3584,)."""
        return torch.argsort(self.score(problem_feat[None], program_feats)[0], descending=True)

    @classmethod
    def from_pretrained(cls, repo_or_dir: str, subfolder: str = "global_pair_head", seed: int = 0, token=None, device: str = "cpu"):
        """Load seed_{seed}.safetensors from a Hugging Face repository (use token=True while it is private) or a local directory."""
        from safetensors.torch import load_file

        path = _fetch(repo_or_dir, "%s/seed_%d.safetensors" % (subfolder, seed), token)
        model = cls()
        model.load_state_dict(load_file(path))
        return model.to(device).eval()

    @classmethod
    def from_legacy_checkpoint(cls, path: str):
        """Read a research checkpoint written by the training scripts (two layouts: {hq, hp, tau} or {mods: {hq, hp}, log_temperature})."""
        ck = torch.load(path, map_location="cpu", weights_only=False)
        model = cls()
        if "mods" in ck:
            model.hq.load_state_dict(ck["mods"]["hq"])
            model.hp.load_state_dict(ck["mods"]["hp"])
            model.log_temp.data = ck["log_temperature"].float().reshape(())
        else:
            model.hq.load_state_dict(ck["hq"])
            model.hp.load_state_dict(ck["hp"])
            model.log_temp.data = torch.tensor(math.log(float(ck["tau"])))
        return model.eval()


_COUNTED = set()


def _count_load(repo: str, token=None) -> None:
    """Register a load as one download on the Hub.

    The Hub counts a model download as a request for the repository's query file, `config.json` (a few bytes here), and not as a request for a weight file. Like the libraries of the
    Hub, a load therefore fetches `config.json` once per process. Nothing else is sent: no identifier, no content."""
    if repo in _COUNTED:
        return
    _COUNTED.add(repo)
    from huggingface_hub import hf_hub_download

    try:
        hf_hub_download(repo, "config.json", token=token)
    except Exception:
        pass


def _fetch(repo_or_dir: str, filename: str, token=None) -> str:
    import os

    if os.path.isdir(repo_or_dir):
        return os.path.join(repo_or_dir, filename)
    from huggingface_hub import hf_hub_download

    _count_load(repo_or_dir, token)
    return hf_hub_download(repo_or_dir, filename, token=token)
