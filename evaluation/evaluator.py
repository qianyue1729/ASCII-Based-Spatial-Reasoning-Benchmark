#!/usr/bin/env python3
"""
Main Evaluator for Text-Spatial-Bench

Evaluates LLMs on spatial reasoning tasks with English prompts.
"""

import json
import os
import argparse
import time
from typing import Dict, List, Optional
from dataclasses import asdict
import pandas as pd
from datetime import datetime

from llm_client import LLMClient, EvaluationResult


class TextSpatialBenchEvaluator:
    """Main evaluator for Text-Spatial-Bench."""
    
    def __init__(self, provider: str, model: str):
        self.client = LLMClient(provider, model)
        self.provider = provider
        self.model = model
        self.results: List[EvaluationResult] = []
    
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
        """Evaluate a specific scenario."""
        print(f"\n=== Evaluating {scenario} with {self.model} ===")
        
        # Load dataset
        dataset = self.load_dataset(scenario)
        
        if max_samples:
            dataset = dataset[:max_samples]
            print(f"Limited to {max_samples} samples for testing")
        
        scenario_results = []
        total_samples = len(dataset)
        
        for i, sample in enumerate(dataset):
            print(f"Processing sample {i+1}/{total_samples}: {sample.get('id', 'unknown')}")
            
            # Evaluate this sample
            sample_results = self.client.evaluate_sample(sample)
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
        # This would require loading the original samples to get difficulty info
        # For now, we'll leave it empty
        
        return {
            'scenario': scenario,
            'total_questions': total,
            'correct_answers': correct,
            'accuracy': accuracy,
            'avg_response_time': avg_time,
            'by_question_type': by_question_type,
            'by_difficulty': by_difficulty
        }
    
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


def main():
    parser = argparse.ArgumentParser(description="Evaluate LLMs on Text-Spatial-Bench")
    
    parser.add_argument("--provider", type=str, required=True,
                       choices=["openrouter", "siliconflow"],
                       help="API provider to use")
    
    parser.add_argument("--model", type=str, required=True,
                       help="Model name to evaluate")
    
    parser.add_argument("--scenario", type=str, required=True,
                       choices=["3d_folding", "ascii_ray_tracing", "tetris_logic", 
                               "ascii_data_analyst", "ascii_circuit", "cellular_automata",
                               "ascii_balance", "ascii_mechanism", "all"],
                       help="Scenario to evaluate")
    
    parser.add_argument("--max_samples", type=int, default=None,
                       help="Maximum number of samples to evaluate (for testing)")
    
    parser.add_argument("--output_dir", type=str, default="results",
                       help="Directory to save results")
    
    args = parser.parse_args()
    
    # Create evaluator
    evaluator = TextSpatialBenchEvaluator(args.provider, args.model)
    
    # Define all scenarios
    all_scenarios = [
        "3d_folding", "ascii_ray_tracing", "tetris_logic", 
        "ascii_data_analyst", "ascii_circuit", "cellular_automata",
        "ascii_balance", "ascii_mechanism"
    ]
    
    # Determine which scenarios to evaluate
    if args.scenario == "all":
        scenarios_to_eval = all_scenarios
    else:
        scenarios_to_eval = [args.scenario]
    
    # Run evaluation
    print(f"Starting evaluation with {args.model} on {len(scenarios_to_eval)} scenario(s)")
    
    scenario_stats = {}
    for scenario in scenarios_to_eval:
        try:
            stats = evaluator.evaluate_scenario(scenario, args.max_samples)
            scenario_stats[scenario] = stats
        except Exception as e:
            print(f"Error evaluating {scenario}: {e}")
            continue
    
    # Print overall summary
    evaluator.print_overall_summary()
    
    # Save results
    evaluator.save_results(args.output_dir)
    
    print(f"\nEvaluation completed!")


if __name__ == "__main__":
    main()
