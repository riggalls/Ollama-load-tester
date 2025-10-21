# Prompt Selection Feature

## Overview
The Ollama Config Tester now includes interactive prompt selection, allowing users to choose from 4 different test prompts instead of using a hardcoded "Test" prompt.

## Available Prompts

1. **"What is 2+2?"** - Simple Q&A
2. **"Hello, how are you?"** - Conversational
3. **"Explain Python in one sentence."** - Technical
4. **"Write a brief haiku about fall"** - Creative

## Usage

### Interactive Mode (Recommended)

When you run the script without specifying a prompt, you'll be prompted to select:

```bash
python ollama_config_tester.py
```

**Interactive Selection Screen:**
```
======================================================================
  Select Test Prompt
======================================================================

  1. What is 2+2?
     (simple Q&A)

  2. Hello, how are you?
     (conversational)

  3. Explain Python in one sentence.
     (technical)

  4. Write a brief haiku about fall
     (creative)

======================================================================

Select a prompt to use (1-4):
```

### Command-Line Mode

Specify the prompt directly via command line:

```bash
# Simple Q&A prompt
python ollama_config_tester.py --model mistral:latest --total 10 --parallel 2 --prompt "What is 2+2?"

# Conversational prompt
python ollama_config_tester.py --model phi3:mini --prompt "Hello, how are you?"

# Technical prompt
python ollama_config_tester.py --model llama3:latest --prompt "Explain Python in one sentence."

# Creative prompt
python ollama_config_tester.py --model gemma:7b --prompt "Write a brief haiku about fall"

# Or use any custom prompt you want
python ollama_config_tester.py --model mistral:latest --prompt "Tell me a joke"
```

## What Changed

### Code Changes

1. **New Method: `select_prompt()`** - Added interactive prompt selection similar to model selection
2. **Updated: `test_parallel_requests()`** - Now accepts a `prompt` parameter
3. **Updated: `run_full_test()`** - Calls prompt selection and passes selected prompt to tests
4. **Updated: `main()`** - Added `--prompt` command-line argument
5. **Results Storage** - Selected prompt is now stored in `results['test_prompt']`

### Output Changes

The test output now shows which prompt was used:

```
======================================================================
  Testing Model: mistral:latest
  Using Prompt: What is 2+2?
======================================================================
```

And in the summary:

```
======================================================================
  Configuration Summary
======================================================================

  Tested Model: mistral:latest
  Test Prompt: What is 2+2?
  Total Requests: 10
  Parallel at Once: 2
  
  Server Configuration:
  OLLAMA_NUM_PARALLEL (detected): ~2
  
======================================================================
```

## JSON Output

The results JSON now includes the test prompt:

```json
{
  "version": "0.1.17",
  "available_models": ["mistral:latest", "llama3:latest"],
  "tested_model": "mistral:latest",
  "test_prompt": "What is 2+2?",
  "parallel_test": {
    "total_time": 5.42,
    "avg_request_time": 2.71,
    "successful_requests": 10,
    "total_requests": 10,
    "estimated_parallel": 1.8
  }
}
```

## Why Different Prompts Matter

Different prompt types can have different performance characteristics:

- **Simple Q&A**: Usually fastest, minimal processing
- **Conversational**: Moderate complexity, typical chat usage
- **Technical**: May require more processing for technical context
- **Creative**: Often takes longer for creative generation (poetry, stories)

This allows you to test how your Ollama server handles different workload types!

## Backward Compatibility

If you don't specify a prompt and skip the interactive selection, the test will exit gracefully. The default prompt "Test" is only used as a fallback in the function signature.

