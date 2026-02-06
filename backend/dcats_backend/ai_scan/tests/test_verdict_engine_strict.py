from django.test import TestCase
from ai_scan.verdicts import Verdict as CanonicalVerdict
from ai_scan.verdict_engine import final_verdict

class PPOStrictVerdictTests(TestCase):
    def test_ai_c2pa_image(self):
        evidence = {
            "c2pa_present": True,
            "c2pa_ai_claim": True
        }
        assert final_verdict(evidence) == CanonicalVerdict.AI_GENERATED

    def test_downloaded_ai_image_no_metadata(self):
        evidence = {
            "metadata_stripped": True,
            "downloaded_content": True,
            "missing_exif": True
        }
        assert final_verdict(evidence) == CanonicalVerdict.AUTHENTIC

    def test_real_camera_photo(self):
        evidence = {
            "real_capture_detected": True,
            "genuine_exif_pipeline": True
        }
        assert final_verdict(evidence) == CanonicalVerdict.AUTHENTIC

    def test_screenshot_of_ai(self):
        evidence = {
            "is_screenshot": True,
            "known_ai_source": True
        }
        assert final_verdict(evidence) == CanonicalVerdict.AI_GENERATED

    def test_screenshot_of_real_photo(self):
        evidence = {
            "is_screenshot": True
        }
        assert final_verdict(evidence) == CanonicalVerdict.AUTHENTIC



