import argparse
from performance_tests.run import run_performance_tests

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
    parser.add_argument("--single-case", action="store_true",
                        help="Run only a single test case (for quick testing)")
    return parser.parse_args()

if __name__ == "__main__":
    args = parse_arguments()
    run_performance_tests(
        run_transcription=not args.no_transcription,
        run_synthesis=not args.no_synthesis,
        run_llm=not args.no_llm,
        should_save_results=args.save,
        single_case=args.single_case
    )

    # If --save wasn't used, ask the user if they want to save results
    if not args.save:
        user_input = input("\nDo you want to save these results? [Y/n]: ").strip().lower()
        if user_input == '' or user_input == 'y':
            # Run again with save option enabled
            from performance_tests.utils import save_results
            from performance_tests.run import run_performance_tests
            results = run_performance_tests(
                run_transcription=not args.no_transcription,
                run_synthesis=not args.no_synthesis,
                run_llm=not args.no_llm,
                should_save_results=True
            )
