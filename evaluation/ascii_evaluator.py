#!/usr/bin/env python3
"""
Comprehensive evaluation framework for ASCII art reasoning datasets.
Evaluates LLM performance across all 9 scenarios with detailed statistics.
"""

import json
import os
import sys
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
import time
from collections import defaultdict
import argparse

# Add the parent directory to the path to import scenario_prompts
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from scenario_prompts import format_prompt, SCENARIO_PROMPTS

@dataclass
class EvaluationResult:
    """Store results for a single sample evaluation."""
    sample_id: str
    scenario: str
    difficulty: int
    question_type: str
    predicted_answer: str
    correct_answer: str
    is_correct: bool
    response_time: float
    error_message: str = ""

class LLMClient:
    """Mock LLM client - replace with actual LLM API calls."""
    
    def __init__(self, provider: str, model: str):
        self.provider = provider
        self.model = model
        print(f"Initialized LLM client: {provider}/{model}")
    
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate response from LLM. 
        Replace this method with actual LLM API calls (OpenAI, Anthropic, etc.)
        """
        # This is a mock implementation - replace with real LLM calls
        print(f"[MOCK] Generating response for prompt length: {len(user_prompt)}")
        
        # Mock responses for demonstration
        mock_responses = {
            "ascii_mechanism": "opposite",
            "ascii_circuit": "27", 
            "maze_pathfinding": "No",
            "ascii_data_analyst": "150",
            "tetris_logic": "5",
            "3d_folding": "Yes",
            "ascii_ray_tracing": "visible",
            "ascii_balance": "stable",
            "ascii_jigsaw": "B"
        }
        
        # Simulate processing time
        time.sleep(0.1)
        
        # Return mock response based on scenario type
        for scenario in mock_responses:
            if scenario in user_prompt.lower():
                return mock_responses[scenario]
        
        return "unknown"

class ASCIIEvaluator:
    """Main evaluation framework for ASCII reasoning datasets."""
    
    def __init__(self, llm_provider: str, llm_model: str):
        self.llm_client = LLMClient(llm_provider, llm_model)
        self.results: List[EvaluationResult] = []
        self.scenarios = [
            "ascii_mechanism", "ascii_circuit", "maze_pathfinding", 
            "ascii_data_analyst", "tetris_logic", "3d_folding",
            "ascii_ray_tracing", "ascii_balance", "ascii_jigsaw"
        ]
    
    def load_dataset(self, scenario: str) -> List[Dict]:
        """Load dataset for a specific scenario."""
        dataset_path = f"../data/{scenario}/{scenario}_dataset.json"
        
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset not found: {dataset_path}")
        
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Loaded {len(data)} samples from {scenario}")
        return data
    
    def normalize_answer(self, answer: str, question_type: str) -> str:
        """Normalize answer for comparison."""
        answer = str(answer).strip().lower()
        
        # Handle different answer formats
        if question_type in ["relation"]:
            # For gear rotation questions
            if "same" in answer:
                return "same"
            elif "opposite" in answer:
                return "opposite"
        elif question_type in ["reachability", "validity_check", "direct_visibility"]:
            # For yes/no questions
            if "yes" in answer:
                return "yes"
            elif "no" in answer:
                return "no"
            elif "visible" in answer:
                return "visible"
            elif "blocked" in answer:
                return "blocked"
        elif question_type in ["stability_prediction"]:
            # For balance questions
            if "stable" in answer:
                return "stable"
            elif "left" in answer:
                return "tips left"
            elif "right" in answer:
                return "tips right"
        elif question_type in ["jigsaw_fill"]:
            # For multiple choice questions
            answer = answer.upper().strip()
            if answer in ["A", "B", "C", "D"]:
                return answer
        
        # For numerical answers, try to extract numbers
        import re
        numbers = re.findall(r'-?\d+', answer)
        if numbers:
            return numbers[0]
        
        return answer
    
    def evaluate_sample(self, sample: Dict, scenario: str) -> EvaluationResult:
        """Evaluate a single sample."""
        try:
            # Format the prompt
            prompt_data = format_prompt(scenario, sample)
            
            # Get the correct answer
            question = sample['questions'][0]
            correct_answer = str(question['answer'])
            question_type = question['type']
            
            # Generate LLM response
            start_time = time.time()
            predicted_answer = self.llm_client.generate_response(
                prompt_data['system_prompt'],
                prompt_data['task_prompt']
            )
            response_time = time.time() - start_time
            
            # Normalize answers for comparison
            normalized_predicted = self.normalize_answer(predicted_answer, question_type)
            normalized_correct = self.normalize_answer(correct_answer, question_type)
            
            # Check correctness
            is_correct = normalized_predicted == normalized_correct
            
            return EvaluationResult(
                sample_id=sample.get('id', 'unknown'),
                scenario=scenario,
                difficulty=sample.get('difficulty', 1),
                question_type=question_type,
                predicted_answer=predicted_answer,
                correct_answer=correct_answer,
                is_correct=is_correct,
                response_time=response_time
            )
            
        except Exception as e:
            return EvaluationResult(
                sample_id=sample.get('id', 'unknown'),
                scenario=scenario,
                difficulty=sample.get('difficulty', 1),
                question_type=question.get('type', 'unknown'),
                predicted_answer="",
                correct_answer=str(question['answer']),
                is_correct=False,
                response_time=0.0,
                error_message=str(e)
            )
    
    def evaluate_scenario(self, scenario: str, max_samples: int = None) -> List[EvaluationResult]:
        """Evaluate all samples in a scenario."""
        print(f"\n=== Evaluating {scenario} ===")
        print(f"Description: {SCENARIO_PROMPTS[scenario]['description']}")
        
        # Load dataset
        dataset = self.load_dataset(scenario)
        
        # Limit samples if specified
        if max_samples:
            dataset = dataset[:max_samples]
        
        scenario_results = []
        
        for i, sample in enumerate(dataset):
            print(f"Evaluating sample {i+1}/{len(dataset)}: {sample.get('id', 'unknown')}")
            
            result = self.evaluate_sample(sample, scenario)
            scenario_results.append(result)
            self.results.append(result)
            
            # Print immediate feedback
            status = "✓" if result.is_correct else "✗"
            print(f"  {status} Predicted: {result.predicted_answer} | Correct: {result.correct_answer}")
            
            if result.error_message:
                print(f"  Error: {result.error_message}")
        
        return scenario_results
    
    def evaluate_all_scenarios(self, max_samples_per_scenario: int = None):
        """Evaluate all scenarios."""
        print("Starting comprehensive evaluation of ASCII reasoning datasets...")
        print(f"Scenarios to evaluate: {len(self.scenarios)}")
        
        for scenario in self.scenarios:
            try:
                self.evaluate_scenario(scenario, max_samples_per_scenario)
            except Exception as e:
                print(f"Error evaluating {scenario}: {e}")
                continue
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """Calculate comprehensive statistics."""
        if not self.results:
            return {}
        
        stats = {
            "overall": {},
            "by_scenario": {},
            "by_difficulty": {},
            "by_question_type": {}
        }
        
        # Overall statistics
        total_samples = len(self.results)
        correct_samples = sum(1 for r in self.results if r.is_correct)
        stats["overall"] = {
            "total_samples": total_samples,
            "correct_samples": correct_samples,
            "accuracy": correct_samples / total_samples if total_samples > 0 else 0,
            "avg_response_time": sum(r.response_time for r in self.results) / total_samples if total_samples > 0 else 0
        }
        
        # By scenario
        scenario_groups = defaultdict(list)
        for result in self.results:
            scenario_groups[result.scenario].append(result)
        
        for scenario, results in scenario_groups.items():
            correct = sum(1 for r in results if r.is_correct)
            stats["by_scenario"][scenario] = {
                "total": len(results),
                "correct": correct,
                "accuracy": correct / len(results),
                "avg_response_time": sum(r.response_time for r in results) / len(results)
            }
        
        # By difficulty
        difficulty_groups = defaultdict(list)
        for result in self.results:
            difficulty_groups[result.difficulty].append(result)
        
        for difficulty, results in difficulty_groups.items():
            correct = sum(1 for r in results if r.is_correct)
            stats["by_difficulty"][difficulty] = {
                "total": len(results),
                "correct": correct,
                "accuracy": correct / len(results)
            }
        
        # By question type
        type_groups = defaultdict(list)
        for result in self.results:
            type_groups[result.question_type].append(result)
        
        for qtype, results in type_groups.items():
            correct = sum(1 for r in results if r.is_correct)
            stats["by_question_type"][qtype] = {
                "total": len(results),
                "correct": correct,
                "accuracy": correct / len(results)
            }
        
        return stats
    
    def print_detailed_report(self):
        """Print a detailed evaluation report."""
        stats = self.calculate_statistics()
        
        print("\n" + "="*80)
        print("DETAILED EVALUATION REPORT")
        print("="*80)
        
        # Overall performance
        overall = stats["overall"]
        print(f"\nOVERALL PERFORMANCE:")
        print(f"Total Samples: {overall['total_samples']}")
        print(f"Correct Answers: {overall['correct_samples']}")
        print(f"Overall Accuracy: {overall['accuracy']:.2%}")
        print(f"Average Response Time: {overall['avg_response_time']:.2f}s")
        
        # Performance by scenario
        print(f"\nPERFORMANCE BY SCENARIO:")
        print("-" * 60)
        for scenario, data in stats["by_scenario"].items():
            print(f"{scenario:20} | {data['correct']:3}/{data['total']:3} | {data['accuracy']:6.2%} | {data['avg_response_time']:5.2f}s")
        
        # Performance by difficulty
        print(f"\nPERFORMANCE BY DIFFICULTY:")
        print("-" * 40)
        for difficulty in sorted(stats["by_difficulty"].keys()):
            data = stats["by_difficulty"][difficulty]
            print(f"Difficulty {difficulty:1} | {data['correct']:3}/{data['total']:3} | {data['accuracy']:6.2%}")
        
        # Performance by question type
        print(f"\nPERFORMANCE BY QUESTION TYPE:")
        print("-" * 50)
        for qtype, data in stats["by_question_type"].items():
            print(f"{qtype:25} | {data['correct']:3}/{data['total']:3} | {data['accuracy']:6.2%}")
        
        print("\n" + "="*80)
    
    def save_results(self, output_file: str):
        """Save detailed results to JSON file."""
        results_data = {
            "evaluation_info": {
                "llm_provider": self.llm_client.provider,
                "llm_model": self.llm_client.model,
                "total_samples": len(self.results),
                "evaluation_time": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            "statistics": self.calculate_statistics(),
            "detailed_results": [
                {
                    "sample_id": r.sample_id,
                    "scenario": r.scenario,
                    "difficulty": r.difficulty,
                    "question_type": r.question_type,
                    "predicted_answer": r.predicted_answer,
                    "correct_answer": r.correct_answer,
                    "is_correct": r.is_correct,
                    "response_time": r.response_time,
                    "error_message": r.error_message
                }
                for r in self.results
            ]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"Results saved to: {output_file}")

def main():
    parser = argparse.ArgumentParser(description="Evaluate LLM performance on ASCII reasoning datasets")
    parser.add_argument("--provider", default="openai", help="LLM provider (openai, anthropic, etc.)")
    parser.add_argument("--model", default="gpt-4", help="LLM model name")
    parser.add_argument("--max-samples", type=int, help="Maximum samples per scenario")
    parser.add_argument("--scenario", help="Evaluate specific scenario only")
    parser.add_argument("--output", default="evaluation_results.json", help="Output file for results")
    
    args = parser.parse_args()
    
    # Initialize evaluator
    evaluator = ASCIIEvaluator(args.provider, args.model)
    
    # Run evaluation
    if args.scenario:
        if args.scenario in evaluator.scenarios:
            evaluator.evaluate_scenario(args.scenario, args.max_samples)
        else:
            print(f"Unknown scenario: {args.scenario}")
            print(f"Available scenarios: {evaluator.scenarios}")
            return
    else:
        evaluator.evaluate_all_scenarios(args.max_samples)
    
    # Print report and save results
    evaluator.print_detailed_report()
    evaluator.save_results(args.output)

if __name__ == "__main__":
    main()
