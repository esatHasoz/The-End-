> **Outdated results (old split, eda-v2).** Test and training data came from the same attack sessions, so these scores are inflated. Current results: [`results/v3`](../../v3/README.md). Kept only for the old vs. new comparison.

# A4 result figures: 6 datasets

Colors: **blue = baseline model**, **orange = + injected spurious feature**, **teal = − fingerprint features (TTL, port, TCP window)**. All values are on the test set. Panels: macro-F1 (higher is better), MCC (higher is better), false alarms on benign traffic, FPR (lower is better).

## Main finding: removing fingerprint features makes false alarms explode

On CIC2018 and the original CICIDS2017, in the multi-class task, removing the fingerprint features leaves macro-F1 almost unchanged, but false alarms on benign traffic increase several-fold: the models use TTL/port/window to recognise benign traffic. **This effect is absent on CICIDS2017 corrected (fixed feature extractor).**

![](variants_nf3_cse_cic_ids2018_multiclass.png)
![](variants_cicids2017_orig_multiclass.jpg)
![](variants_cicids2017_corrected_multiclass.jpg)

## Injected spurious feature test (preparation for RQ2)

A large validation → test drop means the model uses the spurious feature; the number on the right is the feature's position in the model's own importance ranking.

![](groupB_injection_val_vs_test.png)
![](groupA_injection_val_vs_test.jpg)
![](groupC_injection_val_vs_test.jpg)

## Effect of suspicious labels

![](label_policy_nf3_cse_cic_ids2018.png)
![](label_policy_cicids2017_corrected.jpg)

## Other variant figures

### Group B: NF3
![](variants_nf3_cse_cic_ids2018_binary.png)
![](variants_nf3_unsw_nb15_binary.png)
![](variants_nf3_unsw_nb15_multiclass.png)

### Group A: CICIDS2017
![](variants_cicids2017_orig_binary.jpg)
![](variants_cicids2017_corrected_binary.jpg)

### Group C: 5G-NIDD, TII-SSRC-23
![](variants_5g_nidd_binary.jpg)
![](variants_5g_nidd_multiclass.jpg)
![](variants_tii_ssrc_23_binary.jpg)
![](variants_tii_ssrc_23_multiclass.jpg)

Note: The Group A and C figures are screenshots taken from team members' runs (.jpg). The full result files (`metrics.json`, `per_class.csv`) will be added separately.
