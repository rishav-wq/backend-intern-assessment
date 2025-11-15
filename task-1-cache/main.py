# Import the classes you defined in cache.py
from cache import Cache, LRUPolicy, FIFOPolicy

# --- Step 5: Example Usage (as described in the prompt) ---

if __name__ == "__main__":
    print("--- 1. LRU Policy Example ---")
    # Capacity = 3, Policy = LRU
    lru_cache = Cache[str, int](3, LRUPolicy())
    
    lru_cache.put("A", 1)
    lru_cache.put("B", 2)
    lru_cache.put("C", 3)
    print(lru_cache)  # Order: C -> B -> A
    
    print("\nAccessing 'A'...")
    lru_cache.get("A")
    print(lru_cache)  # Order: A -> C -> B (A is now MRU)
    
    print("\nAdding 'D' (triggers eviction)...")
    lru_cache.put("D", 4)
    print(lru_cache)  # 'B' (the LRU) should be evicted. Order: D -> A -> C

    print("\n" + "="*30 + "\n")

    print("--- 2. FIFO Policy Example ---")
    # Capacity = 3, Policy = FIFO
    fifo_cache = Cache[str, int](3, FIFOPolicy())
    
    fifo_cache.put("A", 1)
    fifo_cache.put("B", 2)
    fifo_cache.put("C", 3)
    print(fifo_cache) # Order: C -> B -> A
    
    print("\nAccessing 'A'...")
    fifo_cache.get("A")
    print(fifo_cache) # Order: C -> B -> A (No change, FIFO doesn't care)

    print("\nAdding 'D' (triggers eviction)...")
    fifo_cache.put("D", 4)
    print(fifo_cache) # 'A' (the First-In) should be evicted. Order: D -> C -> B