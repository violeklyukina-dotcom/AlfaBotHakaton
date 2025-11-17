# run_tests.py
import subprocess
import sys

def run_tests():
    """Запуск всех тестов"""
    result = subprocess.run([
        sys.executable, "-m", "pytest",
        "tests/",
        "-v",
        "-s"
    ])
    return result.returncode

if __name__ == "__main__":
    print("Запуск тестов...")
    exit_code = run_tests()
    sys.exit(exit_code)

