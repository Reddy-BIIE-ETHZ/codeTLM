"""codeTLM: a thermodynamic language model for code.

A problem and a candidate program are scored as a pair on the frozen representation of Qwen2.5-Coder-7B.

Modules
-------
encoder        frozen Qwen2.5-Coder-7B, layer 18, mean pool without the first token
pair_head      GlobalPairHead: two towers and a learned temperature (ranking, zero-shot mutational survival)
per_test_head  PerTestHead: edited program against each test of the suite
decoder        CrossAttentionDecoder: 7.5M, 27.6M and 92M, with the 16,000-token tokenizer
sandbox        bubblewrap-isolated execution verifier (Linux)
variants       rebuild the code of a single-token or combinatorial variant of the binding table from its parent
"""
__version__ = "1.0.0"

from .pair_head import GlobalPairHead, Tower  # noqa: F401
from .per_test_head import PerTestHead, format_test  # noqa: F401
from .decoder import CrossAttentionDecoder, DecoderConfig, CONFIGS  # noqa: F401

# FrozenEncoder (needs transformers) and Sandbox (needs bubblewrap) are imported from their modules on demand.
