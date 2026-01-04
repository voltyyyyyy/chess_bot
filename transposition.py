"""
Transposition Table for caching evaluated positions
"""

# Entry flags
EXACT = 0  # Exact score
ALPHA = 1  # Upper bound (alpha cutoff)
BETA = 2   # Lower bound (beta cutoff)

class TranspositionEntry:
    """Stores information about a previously evaluated position"""
    def __init__(self, depth, score, flag, best_move=None):
        self.depth = depth      # Depth searched
        self.score = score      # Evaluation score
        self.flag = flag        # EXACT, ALPHA, or BETA
        self.best_move = best_move  # Best move found (for move ordering)

class TranspositionTable:
    """Hash table for storing transposition entries"""
    
    def __init__(self, size_mb=16):
        """
        Initialize transposition table
        
        Args:
            size_mb: Size in megabytes (default 16MB = ~131,000 entries)
        """
        # Each entry: ~32 bytes (8 bytes key + 24 bytes data)
        # 16MB ≈ 500,000 entries
        num_entries = (size_mb * 1024 * 1024) // 32
        self.table = [None] * num_entries
        self.mask = num_entries - 1
        self.hits = 0
        self.misses = 0
        self.overwrites = 0
    
    def _index(self, key):
        """Get table index from 64-bit key"""
        return key & self.mask
    
    def store(self, key, depth, score, flag, best_move=None):
        """
        Store a position in the transposition table
        
        Args:
            key: 64-bit Zobrist hash key
            depth: Search depth
            score: Evaluation score
            flag: EXACT/ALPHA/BETA
            best_move: Best move for this position
        """
        idx = self._index(key)
        
        # Replacement strategy: Always replace if deeper depth
        # This is simple but effective
        existing = self.table[idx]
        if existing is None:
            self.table[idx] = (key, TranspositionEntry(depth, score, flag, best_move))
        else:
            # Replace if deeper or equal depth (more useful information)
            if existing[1].depth <= depth:
                self.overwrites += 1
                self.table[idx] = (key, TranspositionEntry(depth, score, flag, best_move))
    
    def lookup(self, key):
        """
        Look up a position in the transposition table
        
        Args:
            key: 64-bit Zobrist hash key
            
        Returns:
            TranspositionEntry or None if not found
        """
        idx = self._index(key)
        entry = self.table[idx]
        
        if entry is not None and entry[0] == key:
            self.hits += 1
            return entry[1]
        else:
            self.misses += 1
            return None
    
    def get_stats(self):
        """Return statistics about table usage"""
        total = self.hits + self.misses
        if total == 0:
            return "No lookups yet"
        
        hit_rate = (self.hits / total) * 100
        return f"Hits: {self.hits}, Misses: {self.misses}, Hit Rate: {hit_rate:.1f}%, Overwrites: {self.overwrites}"
    
    def clear(self):
        """Clear all entries"""
        self.table = [None] * len(self.table)
        self.hits = 0
        self.misses = 0
        self.overwrites = 0


# Global transposition table instance
transposition_table = TranspositionTable(size_mb=32)  # 32MB table
