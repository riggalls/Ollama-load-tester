# Ollama Test Harness - Project Summary

## Overview

A comprehensive Python-based test harness for querying and testing Ollama instance configuration values, specifically designed to retrieve and validate `OLLAMA_NUM_PARALLEL` and `OLLAMA_MAX_LOADED_MODELS` settings.

## What Was Built

### Core Testing Tools

1. **ollama_test_harness.py**
   - Basic API query tool
   - Connects to Ollama REST API
   - Retrieves server information
   - Queries available models and running processes
   - Provides baseline configuration information

2. **ollama_config_tester.py** ⭐ (Recommended)
   - Advanced behavioral testing tool
   - Sends parallel requests to estimate `OLLAMA_NUM_PARALLEL`
   - Loads multiple models to determine `OLLAMA_MAX_LOADED_MODELS`
   - Provides detailed analysis and estimation of configuration values
   - Includes timing analysis and concurrency testing

3. **run_with_config.py**
   - Configuration-based test runner
   - Loads settings from `config.json`
   - Validates actual vs expected configuration values
   - Useful for CI/CD integration and regression testing

### Helper Scripts

4. **run_test.bat** (Windows)
   - Convenient batch script for Windows users
   - Auto-installs dependencies
   - Supports multiple test modes
   - Usage: `run_test.bat [basic|behavioral|example] [url]`

5. **run_test.sh** (Linux/Mac)
   - Shell script for Unix-based systems
   - Auto-installs dependencies
   - Supports multiple test modes
   - Usage: `./run_test.sh [basic|behavioral|example] [url]`

6. **example_usage.py**
   - Demonstrates programmatic usage
   - Shows how to integrate the harness into your own code
   - Includes three different usage patterns

### Configuration & Documentation

7. **config.json.example**
   - Template configuration file
   - Stores server URLs, test settings, and expected values
   - Copy to `config.json` and customize

8. **requirements.txt**
   - Python dependencies (only `requests`)
   - Used by pip for installation

9. **README.md**
   - Complete documentation
   - Usage instructions for all tools
   - Configuration value explanations
   - Troubleshooting guide

10. **QUICKSTART.md**
    - Step-by-step getting started guide
    - Common scenarios and examples
    - Troubleshooting tips

11. **.gitignore**
    - Excludes Python cache, config files, and IDE settings
    - Ready for version control

12. **PROJECT_SUMMARY.md** (this file)
    - High-level project overview

## Key Features

### 🎯 Configuration Detection

- **OLLAMA_NUM_PARALLEL**: Detected through parallel request testing
  - Sends multiple simultaneous requests
  - Measures response timing
  - Estimates parallelism based on total vs individual request times

- **OLLAMA_MAX_LOADED_MODELS**: Detected through model loading tests
  - Sequentially loads multiple models
  - Monitors which models remain in memory
  - Determines maximum concurrent loaded models

### 🔧 Flexible Testing Options

1. **Quick CLI Testing**: Simple command-line execution
2. **Configuration-Based**: Store and reuse test settings
3. **Programmatic**: Import classes into your Python code
4. **Cross-Platform**: Works on Windows, Linux, and Mac

### 📊 Rich Output

- Human-readable console output with visual indicators (✓/✗)
- JSON formatted results for automation
- Detailed timing and concurrency analysis
- Comparison of expected vs actual values

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run behavioral test (recommended)
python ollama_config_tester.py

# Or use the convenience scripts
run_test.bat          # Windows
./run_test.sh         # Linux/Mac
```

## File Structure

```
Ollama Testing/
├── ollama_test_harness.py      # Basic API query tool
├── ollama_config_tester.py     # Behavioral testing tool ⭐
├── run_with_config.py          # Config-based runner
├── example_usage.py            # Usage examples
├── run_test.bat                # Windows runner script
├── run_test.sh                 # Unix/Linux/Mac runner script
├── config.json.example         # Configuration template
├── requirements.txt            # Python dependencies
├── README.md                   # Full documentation
├── QUICKSTART.md               # Getting started guide
├── PROJECT_SUMMARY.md          # This file
└── .gitignore                  # Git ignore rules
```

## How It Works

### Parallel Request Testing (OLLAMA_NUM_PARALLEL)

1. Sends N parallel requests to the Ollama server
2. Measures total time vs individual request times
3. Calculates parallelism ratio:
   - If requests are truly parallel: `total_time ≈ avg_request_time`
   - If sequential: `total_time ≈ avg_request_time × N`
4. Estimates OLLAMA_NUM_PARALLEL from the ratio

### Max Loaded Models Testing (OLLAMA_MAX_LOADED_MODELS)

1. Loads models one at a time
2. After each load, queries `/api/ps` to see running models
3. Tracks maximum number of models kept in memory
4. The maximum observed = OLLAMA_MAX_LOADED_MODELS

## Use Cases

1. **Configuration Verification**: Confirm your Ollama settings
2. **Performance Testing**: Test impact of different configurations
3. **CI/CD Integration**: Automated configuration validation
4. **Environment Comparison**: Compare dev vs production settings
5. **Capacity Planning**: Understand server limits and behavior

## Technical Details

- **Language**: Python 3.7+
- **Dependencies**: requests library only
- **API**: Uses Ollama REST API (default port 11434)
- **Endpoints Used**:
  - `/api/version` - Server version
  - `/api/tags` - Available models
  - `/api/ps` - Running processes/models
  - `/api/generate` - Model inference (for testing)

## Limitations & Notes

⚠️ **Important**: Ollama does not directly expose environment variables through its API. The test harness uses behavioral testing to *infer* these values based on server behavior.

- Results are estimates based on observed behavior
- Accuracy depends on model loading times and server load
- Multiple models required for OLLAMA_MAX_LOADED_MODELS testing
- Network latency can affect parallel request measurements

## Next Steps

1. **Run Tests**: Start with `QUICKSTART.md`
2. **Customize**: Create `config.json` with your settings
3. **Integrate**: Use classes in your own automation
4. **Extend**: Add more configuration checks as needed

## License

MIT License - Feel free to use and modify as needed.

---

**Created**: October 2024  
**Purpose**: Ollama configuration testing and validation  
**Status**: Complete and ready to use ✅

