import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

loader = unittest.TestLoader()
suite = loader.discover(str(ROOT / "tests"), pattern="test_*.py")
runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
result = runner.run(suite)
print(f"VALIDATION_TESTS_RUN={result.testsRun}")
print(f"VALIDATION_FAILURES={len(result.failures)}")
print(f"VALIDATION_ERRORS={len(result.errors)}")
print(f"VALIDATION_SUCCESS={result.wasSuccessful()}")
raise SystemExit(0 if result.wasSuccessful() else 1)
