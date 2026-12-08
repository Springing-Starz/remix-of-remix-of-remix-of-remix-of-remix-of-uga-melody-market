import unittest

from scripts.bake_artwork_queue import advance_past_baked, batch_bounds, build_state


class ArtworkQueueTests(unittest.TestCase):
    def test_requested_limits_create_one_1500_batch_then_one_5000_batch(self):
        urls = {f"https://example.com/{index}.jpg" for index in range(7000)}
        state = build_state("batch3", [1500, 5000], urls, {})
        self.assertEqual(state["batch_sizes"], [1500, 5000])
        self.assertEqual(len(state["queue"]), 6500)
        self.assertEqual(batch_bounds(state["batch_sizes"]), [(0, 1500), (1500, 6500)])

    def test_resume_skips_saved_images_without_expanding_the_queue(self):
        urls = {f"https://example.com/{index}.jpg" for index in range(7000)}
        state = build_state("batch3", [1500, 5000], urls, {})
        original_queue = list(state["queue"])
        baked = {url: f"{index}.webp.asset.json" for index, url in enumerate(original_queue[:700])}
        self.assertEqual(advance_past_baked(state, baked), 700)
        self.assertEqual(state["next"], 700)
        self.assertEqual(state["queue"], original_queue)
        self.assertEqual(len(state["queue"]), 6500)


if __name__ == "__main__":
    unittest.main()
