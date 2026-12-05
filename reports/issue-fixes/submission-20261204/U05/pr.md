For scalar device tanhf, return the signed unit value when the input magnitude reaches 16. The original expression divides two infinite intermediate values for large inputs. Rebuild the XPU device library to exercise the change.

## Validation

The ordinary and TLE kernel variants passed one of four cases with the packaged library and one of four with the unmodified library rebuilt using the same SDK. The proposed library passed all four, including the saturation region, infinities and NaN propagation. An extended bitwise test still found differences for negative zero and tiny inputs on two forced-scalar paths.

```bash
python -m pytest -q third_party/xpu/python/test/unit/language/test_kl3_tanh_saturation.py
```

The P800 measurements used [the November 29 test revision](https://github.com/flagos-ai/FlagTree/commit/92f8c7574fafe47bc8ff49294183d5168e01de11). The proposed diff was checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
