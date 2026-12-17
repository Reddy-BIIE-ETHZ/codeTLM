"""Materialise the code of a variant of the binding table.

The tables store a variant as an edit of its parent program, not as a second copy of the program: a single-token variant is (parent, token position, alternative rank), a
combinatorial variant is (parent, edited positions, alternative ranks). The code is rebuilt from three public tables:

    repertoire      the parent program (`program_uid` equals the `parent_uid` of the variants)
    dms_positions   the character span of every token position of the parent
    dms_variants    the replacement text of every alternative (`alt_text`, 20 ranked alternatives per position)

    from codetlm.variants import load_parent_context
    ctx = load_parent_context("code_contests:test:00000:101|phi4|0")          # reads the rows of one parent from the Hugging Face dataset
    code = ctx.single_token(token_pos=17, alt_rank=3)
    code = ctx.combinatorial([17, 40], [3, 5])                                   # edited_positions and alt_ranks of a combinatorial_library row

The edits are applied from the last position to the first, so that earlier character offsets stay valid.
"""
from __future__ import annotations

from dataclasses import dataclass, field

DATASET = "SFM-BIIE-ETHZ/codeTLM-binding-table-v1"


@dataclass
class ParentContext:
    parent_uid: str
    code: str
    spans: dict = field(default_factory=dict)   # token_pos -> (char_start, char_end)
    alts: dict = field(default_factory=dict)    # (token_pos, alt_rank) -> replacement text

    def _apply(self, edits):
        code = self.code
        for s, e, r in sorted(edits, key=lambda x: -x[0]):
            code = code[:s] + r + code[e:]
        return code

    def single_token(self, token_pos: int, alt_rank: int) -> str:
        s, e = self.spans[token_pos]
        return self._apply([(s, e, self.alts[(token_pos, alt_rank)])])

    def combinatorial(self, edited_positions, alt_ranks) -> str:
        return self._apply([(*self.spans[p], self.alts[(p, a)]) for p, a in zip(edited_positions, alt_ranks)])


def load_parent_context(parent_uid: str, repo_or_dir: str = DATASET, token=None) -> ParentContext:
    """Read the rows of one parent: from a Hugging Face dataset repository (token=True while it is private) or from a local folder with the same layout."""
    import os

    import pyarrow.compute as pc
    import pyarrow.dataset as ds

    if os.path.isdir(repo_or_dir):
        fs, root = None, repo_or_dir
    else:
        from huggingface_hub import HfFileSystem

        fs, root = HfFileSystem(token=token), "datasets/" + repo_or_dir

    def rows(config, key, cols):
        d = ds.dataset(root + "/" + config, filesystem=fs, format="parquet")
        return d.to_table(columns=cols, filter=pc.field(key) == parent_uid).to_pylist()

    rep = rows("repertoire", "program_uid", ["program_uid", "code"])
    if not rep:
        raise KeyError("parent not in the repertoire: " + parent_uid)
    ctx = ParentContext(parent_uid, rep[0]["code"])
    for r in rows("dms_positions", "parent_uid", ["parent_uid", "token_pos", "char_start", "char_end"]):
        ctx.spans[r["token_pos"]] = (r["char_start"], r["char_end"])
    for r in rows("dms_variants", "parent_uid", ["parent_uid", "token_pos", "alt_rank", "alt_text"]):
        ctx.alts[(r["token_pos"], r["alt_rank"])] = r["alt_text"]
    return ctx
