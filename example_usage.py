#!/usr/bin/env python3
"""
Example usage of the Ollama test harness tools.

This script demonstrates how to use the harness programmatically.
"""

from ollama_test_harness import OllamaTestHarness
from ollama_config_tester import OllamaConfigTester
import json


def example_basic_query():
    """Example: Basic API query using OllamaTestHarness."""
    print("="*70)
    print("Example 1: Basic API Query")
    print("="*70)
    
    # Initialize harness
    harness = OllamaTestHarness("http://localhost:11434")
    
    # Query configuration values
    config_keys = ['OLLAMA_NUM_PARALLEL', 'OLLAMA_MAX_LOADED_MODELS']
    results = harness.query_config_values(config_keys)
    
    print("\nResults:")
    print(json.dumps(results, indent=2))


def example_behavioral_test():
    """Example: Behavioral testing using OllamaConfigTester."""
    print("\n" + "="*70)
    print("Example 2: Behavioral Testing")
    print("="*70)
    
    # Initialize tester
    tester = OllamaConfigTester("http://localhost:11434")
    
    # Run full test suite
    tester.run_full_test(num_parallel_requests=3)


def example_custom_test():
    """Example: Custom test workflow."""
    print("\n" + "="*70)
    print("Example 3: Custom Test Workflow")
    print("="*70)
    
    tester = OllamaConfigTester("http://localhost:11434")
    
    # Step 1: Check connection
    if not tester.check_connection():
        print("Failed to connect to Ollama")
        return
    
    # Step 2: Get available models
    models = tester.get_available_models()
    
    # Step 3: Check running models
    running = tester.get_running_models()
    
    # Step 4: Run parallel test if models available
    if models:
        print(f"\nRunning parallel test with model: {models[0]}")
        parallel_results = tester.test_parallel_requests(models[0], num_requests=3)
        
        print("\nParallel Test Results:")
        print(json.dumps(parallel_results, indent=2))


if __name__ == '__main__':
    import sys
    
    # Check which example to run
    if len(sys.argv) > 1:
        example = sys.argv[1]
        if example == "1":
            example_basic_query()
        elif example == "2":
            example_behavioral_test()
        elif example == "3":
            example_custom_test()
        else:
            print(f"Unknown example: {example}")
            print("Usage: python example_usage.py [1|2|3]")
    else:
        # Run all examples
        print("Running all examples...\n")
        example_basic_query()
        example_behavioral_test()
        example_custom_test()

