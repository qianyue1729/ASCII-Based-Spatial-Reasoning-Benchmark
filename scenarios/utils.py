import json
import hashlib
import random
from typing import Any, Dict, List, Set, Callable, Optional, TypeVar

T = TypeVar('T')

class Sampler:
    """
    A generic sampler that ensures diversity based on feature extraction
    rather than exact content hashing.
    """
    def __init__(self):
        self.seen_features: Set[str] = set()
        self.samples: List[Dict] = []
        
    def reset(self):
        self.seen_features.clear()
        self.samples.clear()

    def get_feature_hash(self, features: Dict[str, Any]) -> str:
        """Compute a hash based on extracted features."""
        # Sort keys to ensure deterministic ordering
        key_str = json.dumps(features, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()

    def add_sample(self, sample: Dict, feature_extractor: Callable[[Dict], Dict[str, Any]]) -> bool:
        """
        Try to add a sample. Returns True if accepted (unique features), False otherwise.
        """
        features = feature_extractor(sample)
        feature_hash = self.get_feature_hash(features)
        
        if feature_hash in self.seen_features:
            return False
            
        self.seen_features.add(feature_hash)
        self.samples.append(sample)
        return True

    def generate_batch(self, 
                       generator_func: Callable[[int], Dict], 
                       feature_extractor: Callable[[Dict], Dict[str, Any]],
                       target_count: int, 
                       max_attempts_factor: int = 50) -> List[Dict]:
        """
        Generates a batch of unique samples.
        """
        self.reset()
        sample_id = 1
        attempts = 0
        max_attempts = target_count * max_attempts_factor
        
        while len(self.samples) < target_count and attempts < max_attempts:
            sample = generator_func(sample_id)
            if self.add_sample(sample, feature_extractor):
                sample_id += 1
            attempts += 1
            
        if len(self.samples) < target_count:
            print(f"Warning: Only generated {len(self.samples)}/{target_count} unique samples.")
            
        return self.samples

