#!/usr/bin/env python3
"""
Unified evaluation runner for ASCII reasoning datasets.
Integrates with existing evaluation infrastructure while providing new comprehensive prompts.
"""

import sys
import os
import argparse
import json
from typing import Dict, List

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ascii_evaluator import ASCIIEvaluator
from scenario_prompts import SCENARIO_PROMPTS

def print_scenario_info():
    """Print information about all available scenarios."""
    print("\n" + "="*80)
    print("AVAILABLE SCENARIOS FOR EVALUATION")
    print("="*80)
    
    for i, (scenario, config) in enumerate(SCENARIO_PROMPTS.items(), 1):
        print(f"\n{i}. {scenario.upper().replace('_', ' ')}")
        print(f"   Description: {config['description']}")
        
        # Try to get sample count
        try:
            dataset_path = f"../data/{scenario}/{scenario}_dataset.json"
            if os.path.exists(dataset_path):
                with open(dataset_path, 'r') as f:
                    data = json.load(f)
                print(f"   Samples: {len(data)}")
            else:
                print(f"   Samples: Dataset not found")
        except:
            print(f"   Samples: Could not load")
    
    print("\n" + "="*80)

def run_quick_demo():
    """Run a quick demonstration with mock LLM."""
    print("\n=== QUICK DEMO (Mock LLM) ===")
    
    evaluator = ASCIIEvaluator("mock", "demo-model")
    
    # Evaluate 2 samples from each scenario
    demo_scenarios = ["ascii_mechanism", "maze_pathfinding", "ascii_jigsaw"]
    
    for scenario in demo_scenarios:
        try:
            print(f"\nTesting {scenario}...")
            evaluator.evaluate_scenario(scenario, max_samples=2)
        except Exception as e:
            print(f"Error with {scenario}: {e}")
    
    # Print summary
    evaluator.print_detailed_report()
    return evaluator.results

def run_full_evaluation(provider: str, model: str, max_samples: int = None, 
                       scenarios: List[str] = None, output_file: str = None):
    """Run full evaluation with specified LLM."""
    print(f"\n=== FULL EVALUATION: {provider}/{model} ===")
    
    evaluator = ASCIIEvaluator(provider, model)
    
    stream_summary = os.environ.get("STREAM_SUMMARY_PATH")
    stream_detailed = os.environ.get("STREAM_DETAILED_PATH")
    if stream_summary or stream_detailed:
        evaluator.enable_streaming(stream_summary, stream_detailed)
    
    # Determine scenarios to evaluate
    if scenarios:
        scenarios_to_eval = scenarios
    else:
        scenarios_to_eval = list(SCENARIO_PROMPTS.keys())
    
    print(f"Scenarios to evaluate: {scenarios_to_eval}")
    if max_samples:
        print(f"Max samples per scenario: {max_samples}")
    
    # Run evaluation
    for scenario in scenarios_to_eval:
        try:
            evaluator.evaluate_scenario(scenario, max_samples)
        except Exception as e:
            print(f"Error evaluating {scenario}: {e}")
            continue
    
    # Generate report
    evaluator.print_detailed_report()
    
    # Save results
    if output_file:
        evaluator.save_results(output_file)
        print(f"\nResults saved to: {output_file}")
    
    return evaluator.results

def interactive_mode():
    """Interactive mode for exploring scenarios and running evaluations."""
    print("\n" + "="*60)
    print("INTERACTIVE EVALUATION MODE")
    print("="*60)
    
    while True:
        print("\nOptions:")
        print("1. Show scenario information")
        print("2. Run quick demo (mock LLM)")
        print("3. Evaluate specific scenario")
        print("4. Run full evaluation")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            print_scenario_info()
        
        elif choice == "2":
            run_quick_demo()
        
        elif choice == "3":
            print("\nAvailable scenarios:")
            scenarios = list(SCENARIO_PROMPTS.keys())
            for i, scenario in enumerate(scenarios, 1):
                print(f"{i}. {scenario}")
            
            try:
                scenario_idx = int(input("Select scenario number: ")) - 1
                if 0 <= scenario_idx < len(scenarios):
                    scenario = scenarios[scenario_idx]
                    max_samples = input("Max samples (press Enter for all): ").strip()
                    max_samples = int(max_samples) if max_samples else None
                    
                    provider = input("LLM provider (e.g., openai): ").strip() or "mock"
                    model = input("Model name (e.g., gpt-4): ").strip() or "demo-model"
                    
                    evaluator = ASCIIEvaluator(provider, model)
                    evaluator.evaluate_scenario(scenario, max_samples)
                    evaluator.print_detailed_report()
                else:
                    print("Invalid scenario number")
            except ValueError:
                print("Invalid input")
        
        elif choice == "4":
            provider = input("LLM provider (e.g., openai): ").strip() or "mock"
            model = input("Model name (e.g., gpt-4): ").strip() or "demo-model"
            max_samples = input("Max samples per scenario (press Enter for all): ").strip()
            max_samples = int(max_samples) if max_samples else None
            output_file = input("Output file (press Enter for default): ").strip() or "evaluation_results.json"
            
            run_full_evaluation(provider, model, max_samples, None, output_file)
        
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter 1-5.")

def main():
    parser = argparse.ArgumentParser(
        description="Comprehensive evaluation of LLM performance on ASCII reasoning datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python run_evaluation.py --interactive
  
  # Quick demo with mock LLM
  python run_evaluation.py --demo
  
  # Evaluate all scenarios with OpenAI GPT-4
  python run_evaluation.py --provider openai --model gpt-4
  
  # Evaluate specific scenarios with limited samples
  python run_evaluation.py --provider anthropic --model claude-3 --scenarios ascii_mechanism maze_pathfinding --max-samples 10
  
  # Show available scenarios
  python run_evaluation.py --info
        """
    )
    
    parser.add_argument("--interactive", action="store_true", 
                       help="Run in interactive mode")
    parser.add_argument("--demo", action="store_true", 
                       help="Run quick demo with mock LLM")
    parser.add_argument("--info", action="store_true", 
                       help="Show information about available scenarios")
    
    parser.add_argument("--provider", default="mock", 
                       help="LLM provider (openai, anthropic, etc.)")
    parser.add_argument("--model", default="demo-model", 
                       help="LLM model name")
    parser.add_argument("--max-samples", type=int, 
                       help="Maximum samples per scenario")
    parser.add_argument("--scenarios", nargs="+", 
                       help="Specific scenarios to evaluate")
    parser.add_argument("--output", default="evaluation_results.json", 
                       help="Output file for results")
    
    args = parser.parse_args()
    
    # Handle different modes
    if args.interactive:
        interactive_mode()
    elif args.demo:
        run_quick_demo()
    elif args.info:
        print_scenario_info()
    else:
        # Validate scenarios if specified
        if args.scenarios:
            invalid_scenarios = [s for s in args.scenarios if s not in SCENARIO_PROMPTS]
            if invalid_scenarios:
                print(f"Error: Unknown scenarios: {invalid_scenarios}")
                print(f"Available scenarios: {list(SCENARIO_PROMPTS.keys())}")
                return
        
        # Run full evaluation
        run_full_evaluation(
            args.provider, 
            args.model, 
            args.max_samples, 
            args.scenarios, 
            args.output
        )

if __name__ == "__main__":
    main()
