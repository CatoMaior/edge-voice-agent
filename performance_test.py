# First do minimal imports for dependency checking
import os
import sys

# Add the project root directory to the path to ensure we can import utils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Check dependencies before any other imports
from utils.dependency_check import ensure_dependencies
ensure_dependencies()

# Now proceed with other imports
import argparse
from performance_tests.run import run_performance_tests
from metrics.reporting import save_report

def parse_arguments():
    parser = argparse.ArgumentParser(description="Run performance tests for pipeline components.")
    parser.add_argument("--no-transcription", action="store_true",
                        help="Skip transcription performance tests")
    parser.add_argument("--no-synthesis", action="store_true",
                        help="Skip synthesis performance tests")
    parser.add_argument("--no-llm", action="store_true",
                        help="Skip LLM inference performance tests")
    parser.add_argument("--save", action="store_true",
                        help="Save performance results to a file")
    parser.add_argument("--test-cases", type=int, default=0,
                        help="Number of test cases to run (0 for all cases)")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    results_output = run_performance_tests(
        run_transcription=not args.no_transcription,
        run_synthesis=not args.no_synthesis,
        run_llm=not args.no_llm,
        should_save_results=args.save,
        test_cases=args.test_cases
    )

    # If --save wasn't used, ask the user if they want to save results
    if not args.save and results_output:
        user_input = input("\nDo you want to save these results? [Y/n]: ").strip().lower()
        if user_input == '' or user_input == 'y':
            # Save the results that were already generated
            saved_path = save_report(results_output, base_dir="performance_logs")
            print(f"Results saved to: {saved_path}")
