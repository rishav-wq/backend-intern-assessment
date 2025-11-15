# Task 1: In-Memory Cache Explanation

This document details the design, data structures, and complexity of the cache implementation.

### Design and Pluggable Policies

The implementation uses the **Strategy Design Pattern** to achieve a "pluggable" eviction policy.

1.  **Separation of Concerns:** The `Cache` class is responsible for the *core data storage* and *capacity management*. It knows *nothing* about the specifics of *how* to evict an item.
2.  **`EvictionPolicy` Interface:** I defined an abstract base class `EvictionPolicy` that acts as an interface (or "contract"). This interface declares methods that the `Cache` will call at critical moments: `handle_access` (on `get` or `put`-update), `handle_add` (on `put`-new), and `get_node_to_evict` (when eviction is needed).
3.  **Concrete Strategies:** I implemented `LRUPolicy` and `FIFOPolicy` as concrete classes that fulfill this contract.
    * `LRUPolicy`'s `handle_access` method moves the accessed item to the front of the tracking list.
    * `FIFOPolicy`'s `handle_access` method does nothing, as access time is irrelevant to its logic.
4.  **Composition over Inheritance:** The `Cache` class is *composed* with an `EvictionPolicy` object (it holds an instance of one, passed in during construction). It *delegates* all ordering logic to this policy object.

This design is highly extensible. To add a **Least Frequently Used (LFU)** policy, we would simply create a new `LFUPolicy` class implementing the `EvictionPolicy` interface. The `Cache` class itself would require **zero modifications**.

### Data Structures

To achieve the O(1) time complexity requirement for both `get` and `put`, two data structures are used in combination:

1.  **Dictionary (Hash Map):** `self.storage`
    * **Purpose:** This provides O(1) average-time complexity for all key-based lookups, insertions, and deletions.
    * **Structure:** It maps the user-provided `key` to a tuple: `(value, node_reference)`. Storing the `node_reference` is the *critical* link that makes the entire O(1) operation possible.
2.  **Doubly Linked List (DLL):** `self.order_dll`
    * **Purpose:** This maintains the *order* of the keys (either by access time for LRU or insertion time for FIFO). A DLL is used because all its key operations (add to front, remove from end, move an existing node) can be performed in O(1) time, *provided you have a direct reference to the node*.

### Time Complexity

* **`get(key)`: O(1)**
    1.  Look up `key` in the `self.storage` hash map: **O(1)** average.
    2.  Call `policy.handle_access()`: This is **O(1)** for both LRU (node move) and FIFO (pass).
* **`put(key, value)`: O(1)**
    1.  **Update (key exists):** Look up `key` in hash map (O(1)). Call `policy.handle_access()` (**O(1)**).
    2.  **Insert (new key, cache not full):** Hash map insertion (O(1)). Call `policy.handle_add()` (which is `dll.add_to_front()`), which is **O(1)**.
    3.  **Insert (new key, cache full):**
        * Call `policy.get_node_to_evict()` (`dll.remove_last()`): **O(1)**.
        * Delete evicted key from hash map: **O(1)**.
        * Perform the insertion as in step 2: **O(1)**.

All operations maintain an O(1) average time complexity.

### Edge Cases Considered

* **`get` for a non-existent key:** The hash map lookup fails, and the function correctly returns `None`.
* **`put` to a full cache:** The `len(self.storage) >= self.capacity` check correctly triggers the `_evict` helper *before* the new item is added.
* **Eviction from an empty cache:** My `_DoublyLinkedList` uses sentinel nodes (`head` and `tail`), which gracefully handles `remove_last()` on an empty list by returning `None`, preventing errors.
* **`put` that updates an existing key:** The logic correctly identifies the existing key, updates the value, and calls `handle_access` (for LRU) rather than `handle_add`.