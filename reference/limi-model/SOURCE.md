# LiMi model (QUAREP-LiMi, formerly 4DN-BINA-OME / NBO)

- Repository: https://github.com/QUAREP-LiMi/LiMi-model
- Commit read: `291ad0cb065b` (default branch `master`, committed 2026-11-04)
- File: `Model/NBO_MicroscopyMetadataSpecifications_ALL.xlsx`, sheets "v2.10": Core+Basic Specs, Adv-Confoc Specs+Sett, Calib-Perf Specs+Sett
- Fetched: 2026-11-24. The repository also has the releases `limi-model-v02.01` (2026-09-28) and `v02.01` (2021-04-22);
  which of them this commit corresponds to was not checked.
- Licence of the repository: LGPL v3 (`LICENSE`) and a Creative Commons text (`CC_license.txt`). The workbook itself is
  not copied here; `limi_attributes.csv` is derived from it (one row per attribute: tier, M&M flag, type, allowed values).
- Licence check (2026-12-12): `CC_license.txt` is the Creative Commons Attribution 3.0 Unported notice. It does not say which
  files it covers; the GitHub README does not either. **Unverified:** that it covers the workbook. If it does, the CSV is
  a derived work and CC BY 3.0 asks for attribution: this file gives it (QUAREP-LiMi, LiMi-model repository, commit above).
  To settle it, ask the QUAREP-LiMi working group.
- Reproduce: download the workbook at that commit, then `python extract.py <workbook.xlsx> limi_attributes.csv`.
- Tier = LiMi's tier of the attribute (1 descriptive, 2 and 3 more detailed). M&M = field needed in a Methods & Materials text.
  The LiMi file has no Must/Should flags.
- `mapping.csv`: each ADAM field and the LiMi attribute it corresponds to, and how they differ. `../../site-extra/limi_page.py`
  turns it into the page "Standards" of the website, with the Tier 1 attributes ADAM does not carry yet.
