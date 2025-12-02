#!/usr/bin/env python3
"""
Main Evaluator for Text-Spatial-Bench

Evaluates LLMs on spatial reasoning tasks with English prompts.
"""

import json
import os
import argparse
import time
import sys
from typing import Dict, List, Optional
from dataclasses import asdict
import pandas as pd
from datetime import datetime

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OPENROUTER_CONFIG, SILICONFLOW_CONFIG

from llm_client import LLMClient, EvaluationResult
from scenario_prompts import format_prompt, SCENARIO_PROMPTS


class TextSpatialBenchEvaluator:
    """Main evaluator for ASCII reasoning datasets with enhanced prompts."""
    
    def __init__(self, provider: str, model: str):
        self.client = LLMClient(provider, model)
        self.provider = provider
        self.model = model
        self.results: List[EvaluationResult] = []
        
        # Validate provider and model
        self._validate_provider_model(provider, model)
    
    def _validate_provider_model(self, provider: str, model: str):
        """Validate that the provider and model are supported."""
        if provider.lower() == "openrouter":
            if model not in OPENROUTER_CONFIG["models"]:
                print(f"Warning: Model '{model}' not in OpenRouter config. Available models:")
                for m in OPENROUTER_CONFIG["models"]:
                    print(f"  - {m}")
        elif provider.lower() == "siliconflow":
            if model not in SILICONFLOW_CONFIG["models"]:
                print(f"Warning: Model '{model}' not in SiliconFlow config. Available models:")
                for m in SILICONFLOW_CONFIG["models"]:
                    print(f"  - {m}")
        else:
            raise ValueError(f"Unsupported provider: {provider}. Supported: openrouter, siliconflow")
    
    def load_dataset(self, scenario: str) -> List[Dict]:
        """Load dataset for a specific scenario."""
        dataset_path = f"../data/{scenario}/{scenario}_dataset.json"
        
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset not found: {dataset_path}")
        
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Loaded {len(data)} samples from {scenario}")
        return data
    
    def evaluate_scenario(self, scenario: str, max_samples: Optional[int] = None) -> Dict:
        """Evaluate a specific scenario with enhanced prompts."""
        print(f"\n=== Evaluating {scenario} with {self.model} ===")
        
        # Check if scenario is supported
        if scenario not in SCENARIO_PROMPTS:
            raise ValueError(f"Unsupported scenario: {scenario}. Available: {list(SCENARIO_PROMPTS.keys())}")
        
        print(f"Scenario description: {SCENARIO_PROMPTS[scenario]['description']}")
        
        # Load dataset
        dataset = self.load_dataset(scenario)
        
        if max_samples:
            dataset = dataset[:max_samples]
            print(f"Limited to {max_samples} samples for testing")
        
        scenario_results = []
        total_samples = len(dataset)
        
        for i, sample in enumerate(dataset):
            print(f"Processing sample {i+1}/{total_samples}: {sample.get('id', 'unknown')}")
            
            # Use enhanced prompt evaluation
            sample_results = self._evaluate_sample_with_enhanced_prompt(sample, scenario)
            scenario_results.extend(sample_results)
            self.results.extend(sample_results)
            
            # Progress update
            if (i + 1) % 10 == 0:
                correct = sum(1 for r in scenario_results if r.is_correct)
                accuracy = correct / len(scenario_results) * 100
                print(f"Progress: {i+1}/{total_samples}, Current accuracy: {accuracy:.1f}%")
        
        # Calculate scenario statistics
        stats = self._calculate_scenario_stats(scenario_results, scenario)
        
        print(f"\n=== {scenario} Results ===")
        print(f"Total questions: {stats['total_questions']}")
        print(f"Correct answers: {stats['correct_answers']}")
        print(f"Overall accuracy: {stats['accuracy']:.2f}%")
        print(f"Average response time: {stats['avg_response_time']:.2f}s")
        
        if stats['by_question_type']:
            print("\nAccuracy by question type:")
            for qtype, qstats in stats['by_question_type'].items():
                print(f"  {qtype}: {qstats['accuracy']:.2f}% ({qstats['correct']}/{qstats['total']})")
        
        if stats['by_difficulty']:
            print("\nAccuracy by difficulty:")
            for diff, dstats in stats['by_difficulty'].items():
                print(f"  Difficulty {diff}: {dstats['accuracy']:.2f}% ({dstats['correct']}/{dstats['total']})")
        
        return stats
    
    def _calculate_scenario_stats(self, results: List[EvaluationResult], scenario: str) -> Dict:
        """Calculate statistics for a scenario."""
        if not results:
            return {}
        
        total = len(results)
        correct = sum(1 for r in results if r.is_correct)
        accuracy = correct / total * 100 if total > 0 else 0
        avg_time = sum(r.response_time for r in results) / total if total > 0 else 0
        
        # Group by question type
        by_question_type = {}
        for result in results:
            qtype = result.question_type
            if qtype not in by_question_type:
                by_question_type[qtype] = {'correct': 0, 'total': 0}
            
            by_question_type[qtype]['total'] += 1
            if result.is_correct:
                by_question_type[qtype]['correct'] += 1
        
        # Calculate accuracy for each question type
        for qtype in by_question_type:
            stats = by_question_type[qtype]
            stats['accuracy'] = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
        
        # Group by difficulty (if available)
        by_difficulty = {}
        for result in results:
            # Extract difficulty from sample_id or use a default approach
            difficulty = getattr(result, 'difficulty', 1)  # Default to 1 if not available
            if difficulty not in by_difficulty:
                by_difficulty[difficulty] = {'correct': 0, 'total': 0}
            
            by_difficulty[difficulty]['total'] += 1
            if result.is_correct:
                by_difficulty[difficulty]['correct'] += 1
        
        # Calculate accuracy for each difficulty
        for diff in by_difficulty:
            stats = by_difficulty[diff]
            stats['accuracy'] = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
        
        return {
            'scenario': scenario,
            'total_questions': total,
            'correct_answers': correct,
            'accuracy': accuracy,
            'avg_response_time': avg_time,
            'by_question_type': by_question_type,
            'by_difficulty': by_difficulty
        }
    
    def _evaluate_sample_with_enhanced_prompt(self, sample: Dict, scenario: str) -> List[EvaluationResult]:
        """Evaluate a single sample using enhanced scenario-specific prompts."""
        results = []
        
        for question_data in sample.get("questions", []):
            start_time = time.time()
            
            try:
                # Format enhanced prompt
                prompt_config = format_prompt(scenario, sample)
                
                messages = [
                    {
                        "role": "system",
                        "content": prompt_config['system_prompt']
                    },
                    {
                        "role": "user", 
                        "content": prompt_config['task_prompt']
                    }
                ]
                
                # Make API call
                model_response = self.client._make_request(messages)
                response_time = time.time() - start_time
                
                if model_response is None:
                    result = EvaluationResult(
                        sample_id=sample.get("id", "unknown"),
                        question_type=question_data.get("type", "unknown"),
                        question=question_data.get("question", ""),
                        expected_answer=str(question_data.get("answer", "")),
                        model_answer="",
                        is_correct=False,
                        response_time=response_time,
                        error="API request failed"
                    )
                else:
                    # Evaluate correctness
                    expected = str(question_data.get("answer", "")).strip().lower()
                    actual = model_response.strip().lower()
                    is_correct = self._check_answer_correctness(expected, actual, question_data.get("type"))
                    
                    result = EvaluationResult(
                        sample_id=sample.get("id", "unknown"),
                        question_type=question_data.get("type", "unknown"),
                        question=question_data.get("question", ""),
                        expected_answer=str(question_data.get("answer", "")),
                        model_answer=model_response,
                        is_correct=is_correct,
                        response_time=response_time
                    )
                    
                    # Add difficulty info if available
                    if 'difficulty' in sample:
                        result.difficulty = sample['difficulty']
                
            except Exception as e:
                result = EvaluationResult(
                    sample_id=sample.get("id", "unknown"),
                    question_type=question_data.get("type", "unknown"),
                    question=question_data.get("question", ""),
                    expected_answer=str(question_data.get("answer", "")),
                    model_answer="",
                    is_correct=False,
                    response_time=time.time() - start_time,
                    error=str(e)
                )
            
            results.append(result)
            
            # Small delay between requests
            time.sleep(0.5)
        
        return results
    
    def _check_answer_correctness(self, expected: str, actual: str, question_type: str) -> bool:
        """Check if the model's answer is correct with enhanced logic."""
        
        # Handle different answer formats based on question type
        if question_type in ["relation"]:
            # For gear rotation questions
            if "same" in expected and "same" in actual:
                return True
            elif "opposite" in expected and "opposite" in actual:
                return True
            return False
        
        elif question_type in ["reachability", "validity_check", "direct_visibility"]:
            # For yes/no questions
            if "yes" in expected and "yes" in actual:
                return True
            elif "no" in expected and "no" in actual:
                return True
            elif "visible" in expected and "visible" in actual:
                return True
            elif "blocked" in expected and "blocked" in actual:
                return True
            return False
        
        elif question_type in ["stability_prediction"]:
            # For balance questions
            if "stable" in expected and "stable" in actual:
                return True
            elif "left" in expected and "left" in actual:
                return True
            elif "right" in expected and "right" in actual:
                return True
            return False
        
        elif question_type in ["jigsaw_fill"]:
            # For multiple choice questions
            expected_clean = expected.upper().strip()
            actual_clean = actual.upper().strip()
            if expected_clean in ["A", "B", "C", "D"] and actual_clean in ["A", "B", "C", "D"]:
                return expected_clean == actual_clean
            return False
        
        elif question_type in ["drop_prediction", "eval"]:
            # For numerical answers
            try:
                return int(expected) == int(actual)
            except ValueError:
                return expected == actual
        
        else:
            # Default: exact string match
            return expected == actual

    def save_results(self, output_dir: str = "results"):
        """Save evaluation results to files."""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_name = self.model.replace("/", "_")
        
        # Save detailed results as JSON
        json_path = f"{output_dir}/{model_name}_{timestamp}_detailed.json"
        results_data = [asdict(result) for result in self.results]
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({
                'metadata': {
                    'provider': self.provider,
                    'model': self.model,
                    'timestamp': timestamp,
                    'total_questions': len(self.results)
                },
                'results': results_data
            }, f, indent=2, ensure_ascii=False)
        
        # Save summary as CSV
        csv_path = f"{output_dir}/{model_name}_{timestamp}_summary.csv"
        df_data = []
        
        for result in self.results:
            df_data.append({
                'sample_id': result.sample_id,
                'question_type': result.question_type,
                'is_correct': result.is_correct,
                'response_time': result.response_time,
                'expected_answer': result.expected_answer,
                'model_answer': result.model_answer,
                'error': result.error
            })
        
        df = pd.DataFrame(df_data)
        df.to_csv(csv_path, index=False)
        
        print(f"\nResults saved:")
        print(f"  Detailed: {json_path}")
        print(f"  Summary: {csv_path}")
        
        return json_path, csv_path
    
    def print_overall_summary(self):
        """Print overall evaluation summary."""
        if not self.results:
            print("No results to summarize.")
            return
        
        total = len(self.results)
        correct = sum(1 for r in self.results if r.is_correct)
        accuracy = correct / total * 100
        avg_time = sum(r.response_time for r in self.results) / total
        errors = sum(1 for r in self.results if r.error)
        
        print(f"\n{'='*50}")
        print(f"OVERALL EVALUATION SUMMARY")
        print(f"{'='*50}")
        print(f"Model: {self.model}")
        print(f"Provider: {self.provider}")
        print(f"Total questions evaluated: {total}")
        print(f"Correct answers: {correct}")
        print(f"Overall accuracy: {accuracy:.2f}%")
        print(f"Average response time: {avg_time:.2f}s")
        print(f"API errors: {errors}")
        
        # Group by question type
        by_type = {}
        for result in self.results:
            qtype = result.question_type
            if qtype not in by_type:
                by_type[qtype] = {'correct': 0, 'total': 0}
            by_type[qtype]['total'] += 1
            if result.is_correct:
                by_type[qtype]['correct'] += 1
        
        print(f"\nAccuracy by question type:")
        for qtype, stats in sorted(by_type.items()):
            acc = stats['correct'] / stats['total'] * 100 if stats['total'] > 0 else 0
            print(f"  {qtype}: {acc:.2f}% ({stats['correct']}/{stats['total']})")
    
    @staticmethod
    def get_available_models(provider: str) -> List[str]:
        """Get list of available models for a provider."""
        if provider.lower() == "openrouter":
            return OPENROUTER_CONFIG["models"]
        elif provider.lower() == "siliconflow":
            return SILICONFLOW_CONFIG["models"]
        else:
            return []


def list_available_models():
    """List all available models from both providers."""
    print("\n=== AVAILABLE MODELS ===")
    
    print("\nOpenRouter Models:")
    for model in OPENROUTER_CONFIG["models"]:
        print(f"  - {model}")
    
    print("\nSiliconFlow Models:")
    for model in SILICONFLOW_CONFIG["models"]:
        print(f"  - {model}")
    
    print("\n=== USAGE ===")
    print("To evaluate with a specific model:")
    print("  python evaluator.py --provider openrouter --model 'deepseek/deepseek-chat-v3-0324:free' --scenario ascii_mechanism")
    print("\nTo evaluate multiple models:")
    print("  python evaluator.py --provider openrouter --models 'deepseek/deepseek-chat-v3-0324:free,moonshotai/kimi-k2:free' --scenario all")

def main():
    parser = argparse.ArgumentParser(
        description="Evaluate LLMs on ASCII Reasoning Datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available models
  python evaluator.py --list-models
  
  # Evaluate single model on one scenario
  python evaluator.py --provider openrouter --model 'deepseek/deepseek-chat-v3-0324:free' --scenario ascii_mechanism
  
  # Evaluate multiple models on all scenarios
  python evaluator.py --provider siliconflow --models 'deepseek-ai/DeepSeek-V3,Qwen/Qwen2.5-7B-Instruct' --scenario all
  
  # Test with limited samples
  python evaluator.py --provider openrouter --model 'moonshotai/kimi-k2:free' --scenario maze_pathfinding --max_samples 10
        """
    )
    
    parser.add_argument("--list-models", action="store_true",
                       help="List all available models and exit")
    
    parser.add_argument("--provider", type=str,
                       choices=["openrouter", "siliconflow"],
                       help="API provider to use")
    
    parser.add_argument("--model", type=str,
                       help="Single model name to evaluate")
    
    parser.add_argument("--models", type=str,
                       help="Comma-separated list of models to evaluate")
    
    parser.add_argument("--scenario", type=str,
                       choices=list(SCENARIO_PROMPTS.keys()) + ["all"],
                       help="Scenario to evaluate")
    
    parser.add_argument("--max_samples", type=int, default=None,
                       help="Maximum number of samples to evaluate (for testing)")
    
    parser.add_argument("--output_dir", type=str, default="results",
                       help="Directory to save results")
    
    args = parser.parse_args()
    
    # Handle list models request
    if args.list_models:
        list_available_models()
        return
    
    # Validate required arguments
    if not args.provider:
        parser.error("--provider is required (unless using --list-models)")
    if not args.scenario:
        parser.error("--scenario is required (unless using --list-models)")
    if not args.model and not args.models:
        parser.error("Either --model or --models is required (unless using --list-models)")
    if args.model and args.models:
        parser.error("Cannot specify both --model and --models")
    
    # Parse models list
    if args.models:
        models_to_eval = [m.strip() for m in args.models.split(',')]
    else:
        models_to_eval = [args.model]
    
    # Determine which scenarios to evaluate
    if args.scenario == "all":
        scenarios_to_eval = list(SCENARIO_PROMPTS.keys())
    else:
        scenarios_to_eval = [args.scenario]
    
    print(f"\n=== EVALUATION CONFIGURATION ===")
    print(f"Provider: {args.provider}")
    print(f"Models: {models_to_eval}")
    print(f"Scenarios: {scenarios_to_eval}")
    if args.max_samples:
        print(f"Max samples per scenario: {args.max_samples}")
    print(f"Output directory: {args.output_dir}")
    
    # Run evaluation for each model
    all_results = {}
    
    for model in models_to_eval:
        print(f"\n{'='*80}")
        print(f"EVALUATING MODEL: {model}")
        print(f"{'='*80}")
        
        try:
            # Create evaluator for this model
            evaluator = TextSpatialBenchEvaluator(args.provider, model)
            
            model_stats = {}
            for scenario in scenarios_to_eval:
                try:
                    stats = evaluator.evaluate_scenario(scenario, args.max_samples)
                    model_stats[scenario] = stats
                except Exception as e:
                    print(f"Error evaluating {scenario} with {model}: {e}")
                    continue
            
            # Print overall summary for this model
            evaluator.print_overall_summary()
            
            # Save results for this model
            evaluator.save_results(args.output_dir)
            
            all_results[model] = {
                'evaluator': evaluator,
                'stats': model_stats
            }
            
        except Exception as e:
            print(f"Error with model {model}: {e}")
            continue
    
    # Print comparative summary if multiple models
    if len(models_to_eval) > 1:
        print(f"\n{'='*80}")
        print(f"COMPARATIVE SUMMARY")
        print(f"{'='*80}")
        
        for scenario in scenarios_to_eval:
            print(f"\n--- {scenario.upper()} ---")
            for model in models_to_eval:
                if model in all_results and scenario in all_results[model]['stats']:
                    stats = all_results[model]['stats'][scenario]
                    print(f"{model:30} | {stats['accuracy']:6.2f}% | {stats['correct_answers']:3}/{stats['total_questions']:3}")
    
    print(f"\nEvaluation completed for {len(models_to_eval)} model(s) on {len(scenarios_to_eval)} scenario(s)!")


if __name__ == "__main__":
    main()
