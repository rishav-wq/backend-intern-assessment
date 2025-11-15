import sys
from abc import ABC, abstractmethod
from typing import Any, Optional, Dict, Generic, TypeVar

# Type variables for generic key/value pairs
KT = TypeVar('KT')
VT = TypeVar('VT')

# --- Step 1: Define the Doubly Linked List (for order tracking) ---
# This DLL is the core data structure for managing access/insertion order
# in O(1) time.

class _Node(Generic[KT]):
    """Internal node for the Doubly Linked List."""
    def __init__(self, key: KT):
        self.key: KT = key
        self.prev: Optional['_Node[KT]'] = None
        self.next: Optional['_Node[KT]'] = None

class _DoublyLinkedList(Generic[KT]):
    """A simple Doubly Linked List implementation."""
    def __init__(self):
        # Use sentinel nodes (head/tail) to simplify edge cases
        # (e.g., adding to an empty list or removing the last item)
        self.head: _Node[KT] = _Node(None) # type: ignore
        self.tail: _Node[KT] = _Node(None) # type: ignore
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove_node(self, node: _Node[KT]):
        """Internal helper to unlink a node."""
        if node and node.prev and node.next:
            prev_node = node.prev
            next_node = node.next
            prev_node.next = next_node
            next_node.prev = prev_node
    
    def add_to_front(self, node: _Node[KT]):
        """Adds a node to the very front (right after the head sentinel)."""
        node.next = self.head.next
        node.prev = self.head
        if self.head.next:
            self.head.next.prev = node
        self.head.next = node

    def move_to_front(self, node: _Node[KT]):
        """Moves an existing node to the front."""
        self._remove_node(node)
        self.add_to_front(node)

    def remove_last(self) -> Optional[_Node[KT]]:
        """Removes and returns the last node (the one before the tail sentinel)."""
        if self.tail.prev == self.head:
            # List is empty
            return None
        
        last_node = self.tail.prev
        if last_node:
            self._remove_node(last_node)
            return last_node
        return None

# --- Step 2: Define the Strategy Interface for Eviction Policies ---

class EvictionPolicy(ABC, Generic[KT]):
    """
    Abstract Base Class (Interface) for all eviction policies.
    The Cache will delegate all order-management logic to a concrete
    implementation of this interface.
    """
    
    @abstractmethod
    def handle_access(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        """Called when an item in the cache is accessed (get or put-update)."""
        pass

    @abstractmethod
    def handle_add(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        """Called when a new item is added to the cache."""
        pass

    @abstractmethod
    def get_node_to_evict(self, dll: _DoublyLinkedList[KT]) -> Optional[_Node[KT]]:
        """Called by the cache when it's full and needs to evict an item."""
        pass

# --- Step 3: Implement Concrete Strategies (LRU and FIFO) ---

class LRUPolicy(EvictionPolicy[KT]):
    """
    Least Recently Used (LRU) policy.
    - Access: Moves item to the front (Most Recently Used).
    - Add: Adds new item to the front.
    - Evict: Removes item from the back (Least Recently Used).
    """
    def handle_access(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        # On access, move the node to the front (marking it as MRU).
        dll.move_to_front(node)

    def handle_add(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        # On add, place the new node at the front (it's the MRU).
        dll.add_to_front(node)

    def get_node_to_evict(self, dll: _DoublyLinkedList[KT]) -> Optional[_Node[KT]]:
        # Evict the last node, which is the LRU item.
        return dll.remove_last()

class FIFOPolicy(EvictionPolicy[KT]):
    """
    First-In First-Out (FIFO) policy.
    - Access: Does nothing. Access order doesn't matter.
    - Add: Adds new item to the front (Newest).
    - Evict: Removes item from the back (Oldest, or First-In).
    """
    def handle_access(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        # On access, do nothing. FIFO only cares about insertion order.
        pass

    def handle_add(self, dll: _DoublyLinkedList[KT], node: _Node[KT]):
        # On add, place the new node at the front.
        dll.add_to_front(node)

    def get_node_to_evict(self, dll: _DoublyLinkedList[KT]) -> Optional[_Node[KT]]:
        # Evict the last node, which is the "First-In" item.
        return dll.remove_last()

# --- Step 4: Implement the Cache Class ---

class Cache(Generic[KT, VT]):
    """
    An in-memory cache with configurable capacity and eviction policy.
    
    Achieves O(1) get() and put() operations by combining:
    1. A Dictionary (hash map) for O(1) key-based lookup.
    2. A Doubly Linked List for O(1) order management (add/move/remove).
    3. The Strategy Pattern to delegate order-handling logic.
    """
    def __init__(self, capacity: int, policy: EvictionPolicy[KT]):
        if capacity <= 0:
            raise ValueError("Capacity must be a positive integer")
        
        self.capacity = capacity
        self.policy = policy
        
        # self.storage maps:  key -> (value, reference_to_DLL_node)
        self.storage: Dict[KT, (VT, _Node[KT])] = {}
        
        # self.order_dll maintains the access/insertion order
        self.order_dll = _DoublyLinkedList[KT]()

    def get(self, key: KT) -> Optional[VT]:
        """
        Retrieves the value for a key.
        Returns None if the key is not found.
        Triggers the policy's 'handle_access' logic (for LRU).
        """
        if key not in self.storage:
            return None
        
        # Found it. Get the value and the node reference.
        value, node = self.storage[key]
        
        # Tell the policy we accessed this item.
        # - LRU policy will move the node to the front.
        # - FIFO policy will do nothing.
        self.policy.handle_access(self.order_dll, node)
        
        return value

    def put(self, key: KT, value: VT):
        """
        Inserts or updates a key-value pair.
        If the cache is full, it evicts an item based on the policy.
        """
        if key in self.storage:
            # --- Key already exists (Update) ---
            _old_value, node = self.storage[key]
            
            # Update the value in storage
            self.storage[key] = (value, node)
            
            # Tell the policy we accessed this item.
            self.policy.handle_access(self.order_dll, node)
            
        else:
            # --- New key (Insert) ---
            
            # Check capacity. If full, evict one item.
            if len(self.storage) >= self.capacity:
                self._evict()
            
            # Create a new node for the DLL
            node = _Node(key)
            
            # Add to storage
            self.storage[key] = (value, node)
            
            # Tell the policy we added a new item.
            self.policy.handle_add(self.order_dll, node)

    def _evict(self):
        """Internal helper to evict an item based on the policy."""
        # Ask the policy which node to evict.
        # - LRU/FIFO will both return the last node from the DLL.
        node_to_evict = self.policy.get_node_to_evict(self.order_dll)
        
        if node_to_evict:
            # Remove the evicted item from the main storage
            if node_to_evict.key in self.storage:
                del self.storage[node_to_evict.key]

    def __str__(self) -> str:
        """Helper for printing the cache state."""
        items = []
        curr = self.order_dll.head.next
        while curr != self.order_dll.tail:
            key = curr.key # type: ignore
            value = self.storage[key][0]
            items.append(f"'{key}': {value}")
            curr = curr.next # type: ignore
        return f"Cache (Policy: {self.policy.__class__.__name__}, Capacity: {self.capacity})\n" \
               f"  Storage: [{', '.join(items)}]\n" \
               f"  Count: {len(self.storage)}"