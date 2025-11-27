#!/usr/bin/env python3
"""
LLM Client for Text-Spatial-Bench Evaluation

Supports multiple API providers and models with English prompts.
"""

import json
import random
import time
import requests
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OPENROUTER_CONFIG, SILICONFLOW_CONFIG


@dataclass
class EvaluationResult:
    """Result of a single evaluation."""
    sample_id: str
    question_type: str
    question: str
    expected_answer: str
    model_answer: str
    is_correct: bool
    response_time: float
    error: Optional[str] = None


class LLMClient:
    """Client for interacting with various LLM APIs."""
    
    def __init__(self, provider: str, model: str):
        self.provider = provider.lower()
        self.model = model
        
        if self.provider == "openrouter":
            self.config = OPENROUTER_CONFIG
        elif self.provider == "siliconflow":
            self.config = SILICONFLOW_CONFIG
        else:
            raise ValueError(f"Unsupported provider: {provider}")
        
        self.api_key_index = 0
        self.current_api_key = self.config["api_keys"][0]
    
    def _rotate_api_key(self):
        """Rotate to next API key if current one fails."""
        self.api_key_index = (self.api_key_index + 1) % len(self.config["api_keys"])
        self.current_api_key = self.config["api_keys"][self.api_key_index]
        print(f"Rotated to API key index: {self.api_key_index}")
    
    def _make_request(self, messages: List[Dict], max_retries: int = 3) -> Optional[str]:
        """Make API request with retry logic."""
        
        headers = {
            "Authorization": f"Bearer {self.current_api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.0,  # Deterministic for evaluation
            "max_tokens": 1000,
        }
        
        for attempt in range(max_retries):
            try:
                response = requests.post(
                    self.config["base_url"],
                    headers=headers,
                    json=payload,
                    timeout=60
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"].strip()
                
                elif response.status_code == 429:  # Rate limit
                    print(f"Rate limit hit, waiting {2 ** attempt} seconds...")
                    time.sleep(2 ** attempt)
                    continue
                
                elif response.status_code == 401:  # Invalid API key
                    print(f"API key failed, rotating...")
                    self._rotate_api_key()
                    headers["Authorization"] = f"Bearer {self.current_api_key}"
                    continue
                
                else:
                    print(f"API error {response.status_code}: {response.text}")
                    time.sleep(1)
                    continue
                    
            except requests.exceptions.Timeout:
                print(f"Request timeout on attempt {attempt + 1}")
                time.sleep(2)
                continue
                
            except Exception as e:
                print(f"Request error on attempt {attempt + 1}: {e}")
                time.sleep(2)
                continue
        
        return None
    
    def evaluate_sample(self, sample: Dict) -> List[EvaluationResult]:
        """Evaluate a single sample with all its questions."""
        results = []
        
        for question_data in sample.get("questions", []):
            start_time = time.time()
            
            # Create evaluation prompt
            prompt = self._create_evaluation_prompt(sample, question_data)
            
            messages = [
                {
                    "role": "system",
                    "content": "You are an AI assistant specialized in spatial reasoning and visual analysis. "
                              "Analyze the given ASCII representation carefully and answer the question precisely. "
                              "Provide only the direct answer without additional explanation unless specifically asked."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ]
            
            # Make API call
            model_response = self._make_request(messages)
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
            
            results.append(result)
            
            # Small delay between requests
            time.sleep(0.5)
        
        return results
    
    def _create_evaluation_prompt(self, sample: Dict, question_data: Dict) -> str:
        """Create evaluation prompt based on scenario type."""
        
        # Get scenario-specific content
        scenario_content = ""
        
        if "ascii_net" in sample:
            # 3D Folding scenario
            scenario_content = f"ASCII Net:\n{sample['ascii_net']}\n\n"
            if "polyhedron_type" in sample:
                scenario_content += f"Shape Type: {sample['polyhedron_type']}\n"
            if "face_symbols" in sample:
                symbols = ", ".join([f"{k}={v}" for k, v in sample['face_symbols'].items()])
                scenario_content += f"Face Symbols: {symbols}\n\n"
        
        elif "grid" in sample:
            # ASCII Ray Tracing scenario
            scenario_content = f"ASCII Grid:\n"
            for line in sample['grid']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
        
        elif "tower_ascii" in sample:
            # ASCII Balance scenario
            scenario_content = f"Tower Structure:\n"
            for line in sample['tower_ascii']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
        
        elif "well_ascii" in sample:
            # Tetris Logic scenario
            scenario_content = f"Tetris Well:\n"
            for line in sample['well_ascii']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
            if "piece_ascii" in sample:
                scenario_content += f"Piece:\n"
                for line in sample['piece_ascii']:
                    scenario_content += f"{line}\n"
                scenario_content += "\n"
        
        elif "mechanism_ascii" in sample:
            # ASCII Mechanism scenario
            scenario_content = f"Mechanism:\n"
            for line in sample['mechanism_ascii']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
        
        elif "current_state" in sample:
            # Cellular Automata scenario
            scenario_content = f"Current State:\n"
            for line in sample['current_state']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
            if "rule" in sample:
                scenario_content += f"Rule: {sample['rule']}\n\n"
        
        elif "flowchart" in sample:
            # ASCII Circuit scenario
            scenario_content = f"Flowchart:\n"
            for line in sample['flowchart']:
                scenario_content += f"{line}\n"
            scenario_content += "\n"
        
        # Combine scenario content with question
        prompt = f"{scenario_content}Question: {question_data['question']}"
        
        return prompt
    
    def _check_answer_correctness(self, expected: str, actual: str, question_type: str) -> bool:
        """Check if the model's answer is correct."""
        
        # Handle different answer formats based on question type
        if question_type in ["opposite_face", "rotation_reasoning"]:
            # Symbol matching - exact match required
            return expected == actual
        
        elif question_type in ["tetra_adjacency", "tetra_orientation"]:
            # List of symbols - order doesn't matter
            expected_items = set(item.strip() for item in expected.split(","))
            actual_items = set(item.strip() for item in actual.split(","))
            return expected_items == actual_items
        
        elif question_type in ["stability_prediction", "critical_block"]:
            # Simple string matching
            return expected == actual
        
        elif question_type in ["drop_prediction", "rotation_optimization"]:
            # Numeric answers
            try:
                return int(expected) == int(actual)
            except ValueError:
                return expected == actual
        
        elif question_type in ["next_step_prediction", "reverse_engineering"]:
            # Multi-line ASCII comparison
            expected_lines = [line.strip() for line in expected.split('\n')]
            actual_lines = [line.strip() for line in actual.split('\n')]
            return expected_lines == actual_lines
        
        elif question_type in ["direct_visibility", "safe_hide", "mirror_ray"]:
            # Simple yes/no or specific answers
            return expected == actual
        
        elif question_type in ["jam_detection", "branch_analysis"]:
            # Specific categorical answers
            return expected == actual
        
        else:
            # Default: exact string match
            return expected == actual
