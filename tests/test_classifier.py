import os
import unittest

from app.classifier import classify_product, get_min_confidence, normalize_labels


class ProductClassifierTestCase(unittest.TestCase):
    def tearDown(self) -> None:
        os.environ.pop("MIN_CONFIDENCE", None)

    def test_classifies_clothing(self) -> None:
        labels = [{"Name": "T-Shirt", "Confidence": 96.4}]
        self.assertEqual(classify_product(labels), "Ropa")

    def test_classifies_footwear(self) -> None:
        labels = [{"Name": "Sneaker", "Confidence": 94.1}]
        self.assertEqual(classify_product(labels), "Calzado")

    def test_classifies_footwear_when_clothing_is_also_detected(self) -> None:
        labels = [
            {"Name": "Clothing", "Confidence": 100.0},
            {"Name": "Footwear", "Confidence": 100.0},
            {"Name": "Shoe", "Confidence": 100.0},
            {"Name": "Sneaker", "Confidence": 100.0},
            {"Name": "Running Shoe", "Confidence": 95.96},
        ]
        self.assertEqual(classify_product(labels), "Calzado")

    def test_classifies_bag(self) -> None:
        labels = [{"Name": "Backpack", "Confidence": 91.2}]
        self.assertEqual(classify_product(labels), "Bolso/Mochila")

    def test_classifies_accessory(self) -> None:
        labels = [{"Name": "Sunglasses", "Confidence": 89.7}]
        self.assertEqual(classify_product(labels), "Accesorio")

    def test_classifies_jewelry(self) -> None:
        labels = [{"Name": "Necklace", "Confidence": 93.0}]
        self.assertEqual(classify_product(labels), "Joyeria")

    def test_returns_other_when_confidence_is_low(self) -> None:
        labels = [{"Name": "Shoe", "Confidence": 69.9}]
        self.assertEqual(classify_product(labels), "Otros")

    def test_returns_other_for_ambiguous_product(self) -> None:
        labels = [{"Name": "Object", "Confidence": 98.0}]
        self.assertEqual(classify_product(labels), "Otros")

    def test_normalizes_labels_and_keeps_all_valid_labels(self) -> None:
        labels = [
            {"Name": "Bag", "Confidence": 80.123},
            {"Name": "Fashion", "Confidence": "91.999"},
            {"Name": "", "Confidence": 99},
            {"Name": "Broken", "Confidence": "not-a-number"},
        ]

        self.assertEqual(
            normalize_labels(labels),
            [
                {"name": "Fashion", "confidence": 92.0},
                {"name": "Bag", "confidence": 80.12},
                {"name": "Broken", "confidence": 0.0},
            ],
        )

    def test_invalid_min_confidence_falls_back_to_default(self) -> None:
        os.environ["MIN_CONFIDENCE"] = "invalid"
        self.assertEqual(get_min_confidence(), 70.0)


if __name__ == "__main__":
    unittest.main()
