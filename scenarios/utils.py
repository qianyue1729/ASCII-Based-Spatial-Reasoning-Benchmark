import json
import hashlib
import random
from typing import Any, Dict, List, Set, Callable, Optional, TypeVar, Counter

T = TypeVar('T')

class Sampler:
    """
    A generic sampler that ensures diversity based on feature extraction.
    Supports 'bucketing': allowing multiple samples per feature combination up to a limit.
    """
    def __init__(self):
        # Maps feature_hash -> count of samples with this feature
        self.feature_counts: Counter[str] = Counter()
        # Stores strict content hashes to prevent exact duplicates (e.g. identical symbols)
        self.seen_content_hashes: Set[str] = set()
        self.samples: List[Dict] = []
        
    def reset(self):
        self.feature_counts.clear()
        self.seen_content_hashes.clear()
        self.samples.clear()

    def get_feature_hash(self, features: Dict[str, Any]) -> str:
        """Compute a hash based on extracted features."""
        key_str = json.dumps(features, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get_content_hash(self, sample: Dict) -> str:
        """Compute a hash based on the full content to prevent exact duplicates."""
        # Use a subset of stable keys or the full dump if stable
        return hashlib.md5(json.dumps(sample, sort_keys=True).encode()).hexdigest()

    def add_sample(self, 
                   sample: Dict, 
                   feature_extractor: Callable[[Dict], Dict[str, Any]],
                   max_per_feature: int = 1) -> bool:
        """
        Try to add a sample.
        Args:
            sample: The data sample.
            feature_extractor: Function to extract structural features.
            max_per_feature: How many samples allowed per unique feature set.
                             If 1, acts like strict deduplication.
                             If >1, allows variations within the same structure.
        Returns:
            True if accepted, False otherwise.
        """
        # 1. Check exact content duplication first
        content_hash = self.get_content_hash(sample)
        if content_hash in self.seen_content_hashes:
            return False

        # 2. Check feature bucket capacity
        features = feature_extractor(sample)
        feature_hash = self.get_feature_hash(features)
        
        current_count = self.feature_counts[feature_hash]
        if current_count >= max_per_feature:
            return False
            
        # Accept the sample
        self.feature_counts[feature_hash] += 1
        self.seen_content_hashes.add(content_hash)
        self.samples.append(sample)
        return True

    def generate_batch(self, 
                       generator_func: Callable[[int], Dict], 
                       feature_extractor: Callable[[Dict], Dict[str, Any]],
                       target_count: int, 
                       max_attempts_factor: int = 50,
                       max_per_feature: int = 1) -> List[Dict]:
        """
        Generates a batch of unique samples with controlled diversity.
        """
        self.reset()
        sample_id = 1
        attempts = 0
        max_attempts = target_count * max_attempts_factor
        
        while len(self.samples) < target_count and attempts < max_attempts:
            sample = generator_func(sample_id)
            if sample is None:
                attempts += 1
                continue
                
            if self.add_sample(sample, feature_extractor, max_per_feature):
                sample_id += 1
            attempts += 1
            
        if len(self.samples) < target_count:
            print(f"Warning: Only generated {len(self.samples)}/{target_count} samples.")
            print(f"Stats: {len(self.feature_counts)} unique feature buckets filled.")
            
        return self.samples
