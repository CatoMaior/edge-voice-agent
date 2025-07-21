# First do minimal imports for dependency checking
import os
import sys

# Try to perform dependency check
try:
    # Use the dependency checker from core directory
    from core.check_dependencies import check_dependencies
    check_dependencies()
except ImportError as e:
    # If we can't import the dependency checker itself, show a friendly message
    print("\nError: Missing required packages. Please install them or activate the correct virtual environment.")
    print(f"Could not import dependency checker: {e}")
    print("\nYou might need to run: pip install -r requirements.txt")
    sys.exit(1)

# Now proceed with other imports
import argparse
from performance_tests.run import run_performance_tests
from performance_tests.utils import save_results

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
            saved_path = save_results(results_output)
            print(f"Results saved to: {saved_path}")
