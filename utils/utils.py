import json
import hashlib
import random
import itertools
from typing import Any, Dict, List, Set, Callable, Optional, TypeVar, Counter, Tuple

T = TypeVar('T')

class Sampler:
    """
    A generic sampler that ensures diversity and uniformity.
    
    Features:
    1. Deduplication: Based on content hash and feature hash.
    2. Diversity: Limits max samples per feature bucket.
    3. Uniformity (Grid Balancer): Tracks distribution across defined dimensions
       and suggests under-represented configurations.
    """
    def __init__(self):
        # Maps feature_hash -> count of samples with this feature
        self.feature_counts: Counter[str] = Counter()
        # Stores strict content hashes to prevent exact duplicates (e.g. identical symbols)
        self.seen_content_hashes: Set[str] = set()
        self.samples: List[Dict] = []
        
        # Grid Balancer State
        self.grid_dims: List[str] = [] # Names of dimensions e.g. ['difficulty', 'type']
        self.grid_counts: Counter[Tuple] = Counter() # Maps (val1, val2...) -> count
        self.grid_combinations: Set[Tuple] = set() # All seen combinations
        
    def reset(self):
        self.feature_counts.clear()
        self.seen_content_hashes.clear()
        self.samples.clear()
        self.grid_counts.clear()
        self.grid_combinations.clear()

    def init_grid_balancer(self, dimensions: List[str]):
        """
        Initialize the grid balancer with a list of dimension keys.
        These keys must be present in the features dict extracted from samples.
        """
        self.grid_dims = dimensions
        self.grid_counts.clear()

    def get_feature_hash(self, features: Dict[str, Any]) -> str:
        """Compute a hash based on extracted features."""
        key_str = json.dumps(features, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get_content_hash(self, sample: Dict) -> str:
        """Compute a hash based on the full content to prevent exact duplicates."""
        # Use a subset of stable keys or the full dump if stable
        return hashlib.md5(json.dumps(sample, sort_keys=True).encode()).hexdigest()

    def _update_grid(self, features: Dict[str, Any]):
        """Update grid counts based on sample features."""
        if not self.grid_dims:
            return
            
        # Extract values for the grid dimensions
        key_parts = []
        for dim in self.grid_dims:
            val = features.get(dim, "unknown")
            # Convert list/dict to string for hashability
            if isinstance(val, (list, dict)):
                val = str(val)
            key_parts.append(val)
        
        key = tuple(key_parts)
        self.grid_counts[key] += 1
        self.grid_combinations.add(key)

    def get_suggested_config(self) -> Optional[Dict[str, Any]]:
        """
        Suggests a configuration (dict of dimension values) that is under-represented.
        Returns None if no grid is initialized or no data yet.
        """
        if not self.grid_dims or not self.grid_counts:
            return None
            
        # Find minimum count
        min_count = min(self.grid_counts.values())
        
        # Find all keys with this minimum count
        candidates = [k for k, v in self.grid_counts.items() if v == min_count]
        
        if not candidates:
            return None
            
        # Pick one randomly
        choice = random.choice(candidates)
        
        # Reconstruct dict
        return dict(zip(self.grid_dims, choice))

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

        # 2. Extract features
        features = feature_extractor(sample)
        feature_hash = self.get_feature_hash(features)
        
        # 3. Check feature bucket capacity
        current_count = self.feature_counts[feature_hash]
        if current_count >= max_per_feature:
            return False
            
        # Accept the sample
        self.feature_counts[feature_hash] += 1
        self.seen_content_hashes.add(content_hash)
        self.samples.append(sample)
        
        # Update Grid Balancer
        self._update_grid(features)
        
        return True
        
    # Alias for compatibility with code that might use register/add interchangeably
    register = add_sample

    def generate_batch(self, 
                       generator_func: Callable[[int], Dict], 
                       feature_extractor: Callable[[Dict], Dict[str, Any]],
                       target_count: int, 
                       max_attempts_factor: int = 50,
                       max_per_feature: int = 1) -> List[Dict]:
        """
        Generates a batch of unique samples with controlled diversity.
        """
        # Note: We generally DON'T reset here if we want to append to existing sampler state
        # across different generate_batch calls (e.g. per difficulty).
        # But original implementation did reset. Let's keep reset ONLY if samples is empty?
        # No, the user pattern is usually new sampler instance per run, but calling generate_batch multiple times.
        # To support accumulating samples, we should NOT reset if self.samples has items.
        
        if not self.samples:
            self.reset()
            
        start_count = len(self.samples)
        current_id = start_count + 1
        
        attempts = 0
        max_attempts = target_count * max_attempts_factor
        
        needed = target_count # Actually we want to ADD target_count more? 
                              # Or is target_count the total?
                              # Looking at usage: generate_batch(..., target_count=100) usually implies "make 100 items".
                              # But if called sequentially, we might want to return just the new ones.
                              
        new_samples = []
        
        while len(new_samples) < target_count and attempts < max_attempts:
            # TODO: Pass suggestion to generator if it accepts it?
            # Currently generator signatures are fixed to (id).
            # We rely on the generator being random enough or the outer loop managing params.
            
            sample = generator_func(current_id)
            attempts += 1
            
            if sample is None:
                continue
                
            if self.add_sample(sample, feature_extractor, max_per_feature):
                new_samples.append(sample)
                current_id += 1
            
        if len(new_samples) < target_count:
            print(f"Warning: Only generated {len(new_samples)}/{target_count} samples.")
            print(f"Stats: {len(self.feature_counts)} unique feature buckets filled.")
            
        return new_samples
