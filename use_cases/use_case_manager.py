"""Manager for loading use case-specific resources."""

import os
import importlib
from pathlib import Path
import logging
import traceback
import sys

class UseCaseManager:
    """Manager for loading use case-specific resources."""

    def __init__(self, base_dir=None):
        """Initialize the use case manager.

        Args:
            base_dir: Base directory for use case resources. If None,
                     defaults to 'use_cases' in the current directory.
        """
        if base_dir is None:
            # Default to the 'use_cases' directory in the same directory as this file
            self.base_dir = Path(__file__).parent
        else:
            self.base_dir = Path(base_dir)

        # Add this line to fix the error - use_cases_dir should point to the same directory
        self.use_cases_dir = self.base_dir

        # Validate that the directory exists
        if not self.base_dir.exists() or not self.base_dir.is_dir():
            raise ValueError(f"Use case directory not found: {self.base_dir}")

        self.current_input_index = {}  # Track current input index for each use case

    def get_questions(self, use_case="general"):
        """Get questions for the specified use case.

        Args:
            use_case: Name of the use case (corresponds to a subdirectory)

        Returns:
            List of questions for the specified use case
        """
        questions_file = self.base_dir / use_case / "questions.py"

        if not questions_file.exists():
            raise ValueError(f"Questions file not found for use case: {use_case}")

        # Load the questions dynamically
        spec = importlib.util.spec_from_file_location("questions", questions_file)
        questions_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(questions_module)

        return questions_module.questions

    def get_inputs(self, use_case="general"):
        """Get the list of predefined inputs for a use case.

        Args:
            use_case: Name of the use case (corresponds to a subdirectory)

        Returns:
            List of predefined inputs for the specified use case
        """
        try:
            # Import the inputs module for the use case
            inputs_module = importlib.import_module(f"use_cases.{use_case}.inputs")
            return inputs_module.inputs
        except (ImportError, AttributeError) as e:
            logging.error(f"Error importing use case {use_case}: {str(e)}")
            traceback.print_exc()
            sys.exit(1)

    def get_system_prompt(self, use_case="general"):
        """Get the system prompt for the specified use case.

        Args:
            use_case: Name of the use case (corresponds to a subdirectory)

        Returns:
            The system prompt for the specified use case
        """
        try:
            # Import the prompts module for the use case
            prompts_module = importlib.import_module(f"use_cases.{use_case}.prompt")
            return prompts_module.SYSTEM_PROMPT
        except (ImportError, AttributeError) as e:
            logging.error(f"Error importing system prompt for use case {use_case}: {str(e)}")
            traceback.print_exc()
            return "Default system prompt: How can I assist you today?"

    def get_input_wav_path(self, use_case="general"):
        """Get the path to an input WAV file for a use case, rotating through available files.

        Args:
            use_case: Name of the use case (corresponds to a subdirectory)

        Returns:
            Path to the input WAV file
        """
        # Initialize index for this use case if not already done
        if use_case not in self.current_input_index:
            self.current_input_index[use_case] = 0

        # Get list of inputs for this use case
        inputs = self.get_inputs(use_case)

        # If no inputs, return a default path
        if not inputs:
            return os.path.join(self.use_cases_dir, use_case, "input1.wav")

        # Get the current index and increment for next call
        index = self.current_input_index[use_case]
        wav_file = f"input{index + 1}.wav"

        # Increment for next call and saturate
        self.current_input_index[use_case] = min(index + 1, len(inputs))

        return os.path.join(self.use_cases_dir, use_case, wav_file)

    def get_current_input_transcription(self, use_case="general"):
        """Get the transcription for the current input file.

        Args:
            use_case: Name of the use case (corresponds to a subdirectory)

        Returns:
            Transcription of the current input file
        """
        inputs = self.get_inputs(use_case)
        if not inputs:
            return ""

        # Get index before it was incremented in get_input_wav_path
        index = (self.current_input_index[use_case] - 1) % len(inputs) if use_case in self.current_input_index else 0

        return inputs[index] if index < len(inputs) else ""

    def get_available_use_cases(self):
        """Get a list of available use cases.

        Returns:
            List of use case names
        """
        return [d.name for d in self.base_dir.iterdir()
                if d.is_dir() and (d / "questions.py").exists()]
