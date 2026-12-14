"""Role-aware dtype validation for fused SDPA auxiliary outputs; no device is needed."""
import copy
import unittest
from flagtree_model_ir.rule_checks import _check_floating_with_explicit_accumulator as check

TARGET = "aten._scaled_dot_product_fused_attention_overrideable.default"

def observation(index, dtype):
    return {"id": f"root/attention:[{index}]", "dtype": dtype, "shape": []}

def outputs():
    return [observation(0, "bfloat16"), observation(1, "float32"),
            observation(6, "int64"), observation(7, "int64")]

class SdpaAuxiliaryDtypeTests(unittest.TestCase):
    def evaluate(self, values, target=TARGET):
        return check([{"dtype": "bfloat16"}], values, {"target": target})["status"]

    def test_mlu_observed_signature_passes(self):
        self.assertEqual(self.evaluate(outputs()), "passed")

    def test_primary_and_logsumexp_remain_floating(self):
        for index in (0, 1):
            values=outputs();values[index]["dtype"]="int64"
            self.assertEqual(self.evaluate(values), "failed")

    def test_philox_state_requires_int64(self):
        for index in (2, 3):
            for dtype in ("float32", "int32", "bool"):
                values=outputs();values[index]["dtype"]=dtype
                self.assertEqual(self.evaluate(values), "failed")

    def test_optional_cumulative_indices_require_integer_dtype(self):
        values=outputs();values[2:2]=[observation(2,"int32"),observation(3,"int64")]
        self.assertEqual(self.evaluate(values), "passed")
        values[2]["dtype"]="float32"
        self.assertEqual(self.evaluate(values), "failed")

    def test_missing_paths_and_roles_do_not_claim_pass(self):
        values=outputs();values[2].pop("id")
        self.assertEqual(self.evaluate(values), "insufficient_metadata")
        self.assertEqual(self.evaluate(outputs()[:2]), "insufficient_metadata")

    def test_duplicate_or_unknown_roles_fail(self):
        values=outputs();values[-1]["id"]=values[-2]["id"]
        self.assertEqual(self.evaluate(values), "failed")
        self.assertEqual(self.evaluate(outputs()+[observation(9,"int64")]), "failed")

    def test_other_normalization_and_attention_targets_stay_strict(self):
        self.assertEqual(self.evaluate(outputs(),"aten.native_layer_norm.default"), "failed")
        self.assertEqual(self.evaluate(outputs(),"aten._scaled_dot_product_other.default"), "failed")

    def test_existing_efficient_sdpa_contract_is_preserved(self):
        values=outputs()
        self.assertEqual(self.evaluate(values,"aten._scaled_dot_product_efficient_attention.default"), "passed")
        values[-1]["dtype"]="float32"
        self.assertEqual(self.evaluate(values,"aten._scaled_dot_product_efficient_attention.default"), "failed")

if __name__ == "__main__":
    unittest.main(verbosity=2)
