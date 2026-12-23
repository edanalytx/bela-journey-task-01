# DSML-F08-P

**What the failing count test showed me.** I stopped removing repeats on purpose. The four counts still added up (5,018 = 0 + 44 + 4,974), so adding them up is not enough to catch this mistake. My test therefore counts the repeats again from the raw file. It failed with "repeats_removed: 0, repeats in the raw file: 26". I put the rule back and it passed.
