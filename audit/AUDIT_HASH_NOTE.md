# Audit hash note

The audit records are published as the auditors returned them, with one exception: local file-system paths of the machine on which an auditor worked and the account code of the research cluster were replaced by the placeholders `<WORKSPACE>`, `<HOME>` and `<SLURM_ACCOUNT>` before release. No number, verdict or sentence changed.
Because the text changed, the SHA-256 of these files is no longer the value that the auditors recorded in the `AUDITOR_FILES_SHA256.txt` of each folder (those files are unchanged and list the hashes of the originals as returned). The table gives, for every changed file, the SHA-256 of the file as returned by the auditor and of the file as published here.

| File | SHA-256 as returned | SHA-256 as published | Replacements |
|:---|:---|:---|---:|
| `audit/A1_binding_table/followup/report_followup.md` | `3868d453aae531b268f893012fbf841aaacb047eb87ad86e641c63f21296fa88` | `dd90e1d71a8b088bda3014149dde7cbee25cf4daf56c89391785f4db547b7108` | 19 |
| `audit/A1_binding_table/report.md` | `521f594802dcb2a15ce8fee4e87da180d9159ab322af4db8156f3a52550d9e9a` | `a52750c3f49a3e63cf41cee38be82e446cd30e2de64313087562273537d1b2de` | 1 |
| `audit/A2_retrieval_and_ablations/followup/verdicts_followup.csv` | `9d4360ac244d100683fb50f99eaba4c477f52f69bc1a98be562fa5c2a1a2a69c` | `53530cd4f9602521e867ff7faac6d5c2abc0307b53ecc0eae025963fd7afa81b` | 49 |
| `audit/A3_scaling_and_screening/followup/report_followup.md` | `2355d5990df2a9018f090b0477847c3f163612843152a6e4c09370ca858af762` | `d24e71c452afae996b6519e677b140673e2fdfcecb7fe2572cc7453e0310c7b5` | 336 |
| `audit/A3_scaling_and_screening/followup/verdicts_followup.csv` | `338837e860db7acf57fbef418737ac43652e404131ecbaa54697c238d0e1e472` | `f49285584347db29a2031eabf00467e6acd716d49a9c12670f93f1b985f677a5` | 2797 |
| `audit/A3_scaling_and_screening/report.md` | `c48556c36abacbed4712fd18069a10b2c9e19a68f708899e1874f547272778c5` | `38ddcbfb2ab936df4805a3335176ceea328ec028a84565086ab94cabeabe1925` | 265 |
| `audit/A3_scaling_and_screening/verdicts.csv` | `fa30caa5ab974e5c4a9df8e4f1ccea6cb1252fe6d47f123b7aad60a9f2e5ad05` | `39c99db463a52d67332ada9d0fcd98d724df7d9467c209215654e6f9ea9b4a95` | 4554 |
| `audit/A4_tolerance_and_mirrors/followup/report_followup.md` | `31754f4a560e8108734316e7a4cbc01727df3019ce253477fb9f40fb8263a53f` | `6174438e5840620209ca9dcc15d31ec92c8c61bb01189825e1792b9cf7a6df63` | 4 |
| `audit/A4_tolerance_and_mirrors/followup2/returned/report.md` | `34a817acd755c5cf5728edee9da41f3ef0b46fd9e7c104a62122fee34153f4b4` | `7d58f5dbd3ac6567e76c1d461cc4da367faa1c4a319d764f5b31161aa2409524` | 6 |
| `audit/A4_tolerance_and_mirrors/report.md` | `c65885cb6c9f77d0f8aa490e8f8e327ed32047b8b093fee7d7ca54ced21f00d3` | `bb31787ca19d71bf3b5672519899a4434a41d40b4a6d3d94c26d2737c8a44651` | 3 |
| `audit/A4_tolerance_and_mirrors/verdicts.csv` | `3ca162bde83643ccd85dc7cad58623632e91ae56fe73771894f61c38c4d6e4b5` | `b4406a3fb43089def61565ac9c1eb50ae8db9eeb5125d6af20aa9bae061eea5b` | 16 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/build_deliverables.py` | `d083dda0722e9107f7f5b747d1eb9dcdc096d9053686ec84d6ee2575b0fd0ea5` | `2ddf1930234bf28d2def88fc6da9467e2f9521c5326cb1dcd1c2319af45c086f` | 1 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/bundle_verify.log` | `3516b2a96d3cf330199cca14a13e5b8d542429af6e9c382b30eb38e40f3700b2` | `730d4f8ba4e3eafec165b55467f1a1791fea8355d184692e3b6e1b5d35f157fe` | 1 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/custody_check.py` | `3336783367899ca90cf08c1d5908dae36eead0086c84c1937aff1a2174376252` | `fb71d927e46d7af7d63d1cd2cf1be3ca29c01dbd38c8d9e9bb7b4acfd23ac766` | 1 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/independent_metrics.py` | `f41e9f61f2a9712cbe5883af668cfd3e5db3e2f80ecefa497b56cc8be0d89858` | `ec295e29d5eeab522e0ea88f6aea1aa08a2bf05e3b46459bacc5a76e1472ecce` | 1 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/report.md` | `7de59bd669bbc992e7a83c7c34aab4ba4e5f1e437c1dd61aa82dd9f1ee075687` | `7564bbbcce22437eb141575f148a59697f18b04c1a3ce25952db7fbbe2a21b82` | 2 |
| `audit/A5_decoder_and_manuscript_pack/followup1/returned/supplement.py` | `dc893aa598ea62cc318f28cd1ba31e0a82e764f0d45c142a7bb60b63f8f0afbb` | `0ba892cb81ab03c893c6ee69e8cf8f8999a1be2116d963cabfbed7de20ab0241` | 1 |
| `audit/A5_decoder_and_manuscript_pack/report.md` | `4378e7adb99b28ca1472a1bb9088f5be23fc5f91215b058cb6cd27761da8c1f5` | `694bc126e339804fe78f7137836e4121fcb2d98c86af8eec89c677e92c472455` | 2 |
