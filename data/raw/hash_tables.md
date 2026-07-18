# Hash Tables

A hash table is a data structure that stores key-value pairs and allows fast lookup, insertion, and deletion. It works by passing each key through a hash function, which converts the key into an index in an underlying array. The value is stored at that index. When you look up a key, the same hash function computes the same index, so retrieval is typically O(1) on average.

Collisions happen when two different keys hash to the same index. Common strategies to resolve collisions are chaining, where each array slot holds a linked list of entries, and open addressing, where the algorithm probes for the next free slot. A good hash function distributes keys evenly to keep collisions rare.

As the table fills up, the load factor (entries divided by slots) rises and collisions become more likely, degrading performance toward O(n). To avoid this, hash tables resize by allocating a larger array and rehashing existing entries once the load factor crosses a threshold, often around 0.7. Python's dict and Java's HashMap are hash tables. They are ideal when you need fast membership tests or associative lookups.
