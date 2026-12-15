Could we extend the GM2LM predicate tests to cover a non-unit global stride together with a nonconstant `other` value? The DMA can pack valid elements into consecutive local slots. Applying the global stride again on the local side can then select the wrong slot, even when the predicate guard is present.

On a separate local build based on `6380a8882`, a stride-only change failed all 42 basic cases. With the predicate guard added, those cases passed, but 27 extended cases still failed. The extended matrix uses strides −3, 0 and 3 with prefix, sparse and fully inactive masks, `other = lane % 17 - 8` and 64 output guards in FP32, FP16 and BF16.

These are local results. I have not run this matrix on the head of #1720 or #1954. It would be useful to check both the local stride and retention of the per-lane fallback before merging overlapping changes.
