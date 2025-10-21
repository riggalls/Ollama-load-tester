#!/usr/bin/env python3
"""
Run Ollama tests using configuration file.

This script loads settings from config.json and runs the test harness.
"""

import json
import sys
import os
from pathlib import Path
from ollama_config_tester import OllamaConfigTester


def load_config(config_path: str = "config.json") -> dict:
    """Load configuration from JSON file."""
    if not os.path.exists(config_path):
        print(f"Config file not found: {config_path}")
        print("Creating example config file...")
        
        # Check if example exists
        if os.path.exists("config.json.example"):
            import shutil
            shutil.copy("config.json.example", config_path)
            print(f"Created {config_path} from example template")
            print("Please edit config.json with your settings")
        else:
            print("No example config found. Please create config.json manually.")
        
        return None
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except json.JSONDecodeError as e:
        print(f"Error parsing config file: {e}")
        return None


def run_tests_from_config(config: dict):
    """Run tests using configuration settings."""
    ollama_config = config.get('ollama', {})
    test_settings = config.get('test_settings', {})
    expected_config = config.get('expected_config', {})
    
    base_url = ollama_config.get('base_url', 'http://localhost:11434')
    parallel_requests = test_settings.get('parallel_requests', 5)
    
    print(f"\n{'='*70}")
    print(f"Running Ollama Tests with Configuration")
    print(f"{'='*70}")
    print(f"Server: {base_url}")
    print(f"Parallel Requests: {parallel_requests}")
    
    if expected_config:
        print(f"\nExpected Configuration:")
        for key, value in expected_config.items():
            if key != 'description':
                print(f"  {key}: {value}")
    
    print(f"{'='*70}\n")
    
    # Run the test
    tester = OllamaConfigTester(base_url)
    tester.run_full_test(num_parallel_requests=parallel_requests)
    
    # Compare with expected values if provided
    if expected_config and tester.results:
        print(f"\n{'='*70}")
        print(f"Configuration Validation")
        print(f"{'='*70}\n")
        
        # Check OLLAMA_NUM_PARALLEL
        if 'parallel_test' in tester.results:
            estimated = tester.results['parallel_test'].get('estimated_parallel')
            expected = expected_config.get('OLLAMA_NUM_PARALLEL')
            
            if estimated and expected:
                estimated_int = int(round(estimated))
                match = "✓" if abs(estimated_int - expected) <= 1 else "✗"
                print(f"{match} OLLAMA_NUM_PARALLEL:")
                print(f"    Expected: {expected}")
                print(f"    Estimated: ~{estimated_int}")
        
        # Check OLLAMA_MAX_LOADED_MODELS
        if 'max_models_test' in tester.results:
            estimated = tester.results['max_models_test'].get('estimated_max_loaded_models')
            expected = expected_config.get('OLLAMA_MAX_LOADED_MODELS')
            
            if estimated and expected:
                match = "✓" if estimated == expected else "✗"
                print(f"{match} OLLAMA_MAX_LOADED_MODELS:")
                print(f"    Expected: {expected}")
                print(f"    Estimated: {estimated}")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Run Ollama tests using configuration file'
    )
    parser.add_argument(
        '--config',
        default='config.json',
        help='Path to configuration file (default: config.json)'
    )
    
    args = parser.parse_args()
    
    config = load_config(args.config)
    
    if config:
        run_tests_from_config(config)
    else:
        print("\nFailed to load configuration. Exiting.")
        sys.exit(1)


if __name__ == '__main__':
    main()

