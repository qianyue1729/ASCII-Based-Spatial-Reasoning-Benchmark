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
import requests
import csv

# Add the parent directory to the path to import scenario_prompts and config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scenario_prompts import format_prompt, SCENARIO_PROMPTS
from config import YUNWU_CONFIG, SILICONFLOW_CONFIG, DATA_DIR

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
    """LLM client supporting yunwu and siliconflow APIs."""
    
    def __init__(self, provider: str, model: str):
        self.provider = provider
        self.model = model
        self.current_config = None
        self.current_key_index = 0
        
        # Select configuration based on provider
        if provider.lower() == "yunwu":
            self.current_config = YUNWU_CONFIG
        elif provider.lower() in ["siliconflow", "silicon"]:
            self.current_config = SILICONFLOW_CONFIG
        else:
            print(f"Warning: Unknown provider '{provider}', using mock mode")
            self.current_config = None
            
        print(f"Initialized LLM client: {provider}/{model}")
        if self.current_config:
            print(f"API endpoint: {self.current_config['base_url']}")
            print(f"Available API keys: {len(self.current_config['api_keys'])}")
    
    def get_next_api_key(self) -> str:
        """Get next available API key (round-robin)."""
        if not self.current_config or not self.current_config['api_keys']:
            return None
            
        key = self.current_config['api_keys'][self.current_key_index]
        self.current_key_index = (self.current_key_index + 1) % len(self.current_config['api_keys'])
        return key
    
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate response from LLM using configured APIs.
        """
        if not self.current_config:
            # Fallback to mock implementation
            print(f"[MOCK] Generating response for prompt length: {len(user_prompt)}")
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
        
        # Real API call
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.get_next_api_key()}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        try:
            print(f"[API] Calling {self.provider} with model {self.model}")
            response = requests.post(
                self.current_config["base_url"],
                headers=headers,
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            print(f"[API] Response received: {len(content)} chars")
            return content.strip()
            
        except requests.exceptions.RequestException as e:
            print(f"[API] Error: {e}")
            # Fallback to mock response
            return "api_error"
        except KeyError as e:
            print(f"[API] Response format error: {e}")
            return "format_error"

class ASCIIEvaluator:
    """Main evaluator for ASCII reasoning tasks."""
    
    def __init__(self, llm_provider: str, llm_model: str):
        self.llm_client = LLMClient(llm_provider, llm_model)
        self.results: List[EvaluationResult] = []
        self.scenarios = [
            "ascii_mechanism", "ascii_circuit", "maze_pathfinding", 
            "ascii_data_analyst", "tetris_logic", "3d_folding",
            "ascii_ray_tracing", "ascii_balance", "ascii_jigsaw"
        ]
        self.stream_summary_path = None
        self.stream_detailed_path = None
        self.stream_timestamp = time.strftime("%Y%m%d_%H%M%S")
        self.summary_fieldnames = [
            'sample_id',
            'question_type',
            'is_correct',
            'response_time',
            'expected_answer',
            'model_answer',
            'error',
        ]
    
    def load_dataset(self, scenario: str) -> List[Dict]:
        """Load dataset for a specific scenario."""
        dataset_path = os.path.join(DATA_DIR, scenario, f"{scenario}_dataset.json")
        
        if not os.path.exists(dataset_path):
            raise FileNotFoundError(f"Dataset not found: {dataset_path}")
        
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Loaded {len(data)} samples from {scenario}")
        return data

    def enable_streaming(self, summary_path: str = None, detailed_path: str = None):
        """Enable streaming writes to summary CSV and detailed JSON."""
        if summary_path:
            self.stream_summary_path = summary_path
            os.makedirs(os.path.dirname(summary_path), exist_ok=True)
            with open(summary_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.summary_fieldnames)
                writer.writeheader()

        if detailed_path:
            self.stream_detailed_path = detailed_path
            os.makedirs(os.path.dirname(detailed_path), exist_ok=True)
            self._write_stream_detailed()

    def _write_stream_detailed(self):
        """Write the current accumulated results to the streaming JSON."""
        if not self.stream_detailed_path:
            return

        data = {
            'metadata': {
                'provider': self.llm_client.provider,
                'model': self.llm_client.model,
                'timestamp': self.stream_timestamp,
                'total_questions': len(self.results),
                'completed_samples': len(self.results),
            },
            'results': [
                {
                    'sample_id': r.sample_id,
                    'question_type': r.question_type,
                    'question': None,
                    'expected_answer': r.correct_answer,
                    'model_answer': r.predicted_answer,
                    'is_correct': r.is_correct,
                    'response_time': r.response_time,
                    'error': r.error_message
                }
                for r in self.results
            ]
        }

        with open(self.stream_detailed_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _append_stream_summary(self, result: EvaluationResult):
        """Append a single row to the streaming summary CSV."""
        if not self.stream_summary_path:
            return

        with open(self.stream_summary_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.summary_fieldnames)
            writer.writerow({
                'sample_id': result.sample_id,
                'question_type': result.question_type,
                'is_correct': result.is_correct,
                'response_time': result.response_time,
                'expected_answer': result.correct_answer,
                'model_answer': result.predicted_answer,
                'error': result.error_message
            })

    def _record_stream_progress(self, result: EvaluationResult):
        """Record the latest result into streaming artifacts."""
        if not (self.stream_summary_path or self.stream_detailed_path):
            return
        self._append_stream_summary(result)
        self._write_stream_detailed()
    
    def normalize_answer(self, answer: str, question_type: str) -> str:
        """Normalize answer for comparison."""
        answer = str(answer).strip()
        if not answer:
            return ""

        full_lower = answer.lower()
        answer_lower = full_lower

        import re
        markers = ["final answer", "your answer", "answer"]
        extracted = None
        for m in markers:
            idx = answer_lower.rfind(m)
            if idx != -1:
                tail = answer[idx:]
                parts = re.split(r"\n|\r", tail)
                if parts:
                    first_line = parts[0]
                    first_line = re.sub(r"^.*?(final answer|your answer|answer)\s*[:：]\s*", "", first_line, flags=re.IGNORECASE)
                    extracted = first_line.strip()
                    if extracted:
                        break
        extracted_lower = extracted.lower() if extracted else None
        if extracted_lower:
            answer_lower = extracted_lower
        
        # Handle different answer formats
        if question_type in ["relation"]:
            # For gear rotation questions
            text = answer_lower if extracted_lower else full_lower
            same_match = list(re.finditer(r"\bsame\b", text))
            opp_match = list(re.finditer(r"\bopposite\b", text))
            if same_match and opp_match:
                return "same" if same_match[-1].start() > opp_match[-1].start() else "opposite"
            if same_match:
                return "same"
            if opp_match:
                return "opposite"
        elif question_type in ["direction"]:
            text = answer_lower if extracted_lower else full_lower
            ccw_match = list(re.finditer(r"\b(counter\s*-?\s*clockwise|counterclockwise|ccw)\b", text))
            cw_match = list(re.finditer(r"\b(clockwise|cw)\b", text))
            if ccw_match and cw_match:
                return "counterclockwise" if ccw_match[-1].start() > cw_match[-1].start() else "clockwise"
            if ccw_match:
                return "counterclockwise"
            if cw_match:
                return "clockwise"
        elif question_type in ["reachability", "validity_check", "direct_visibility"]:
            # For yes/no questions
            if "yes" in answer_lower:
                return "yes"
            elif "no" in answer_lower:
                return "no"
            elif "visible" in answer_lower:
                return "visible"
            elif "blocked" in answer_lower:
                return "blocked"
        elif question_type in ["stability_prediction"]:
            # For balance questions
            if "stable" in answer_lower:
                return "stable"
            elif "left" in answer_lower:
                return "tips left"
            elif "right" in answer_lower:
                return "tips right"
        elif question_type in ["jigsaw_fill"]:
            # For multiple choice questions
            upper = (extracted or answer).upper().strip()
            if upper in ["A", "B", "C", "D"]:
                return upper
        
        # For numerical answers, try to extract numbers
        numbers = re.findall(r"-?\d+", answer_lower)
        if numbers:
            return numbers[0]
        
        return answer_lower.strip()
    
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
        total_samples = len(dataset)
        scenario_correct = 0
        
        for i, sample in enumerate(dataset):
            print(f"Evaluating sample {i+1}/{len(dataset)}: {sample.get('id', 'unknown')}")
            
            result = self.evaluate_sample(sample, scenario)
            scenario_results.append(result)
            self.results.append(result)
            if result.is_correct:
                scenario_correct += 1
            
            # Print immediate feedback
            status = "✓" if result.is_correct else "✗"
            print(f"  {status} Predicted: {result.predicted_answer} | Correct: {result.correct_answer}")
            accuracy = scenario_correct / (i + 1) * 100
            print(f"  Progress: {i+1}/{total_samples} | Correct: {scenario_correct} | Acc: {accuracy:.2f}%")
            
            if result.error_message:
                print(f"  Error: {result.error_message}")

            self._record_stream_progress(result)
        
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
