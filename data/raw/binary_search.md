# Binary Search

Binary search is an algorithm for finding a target value in a sorted array. It works by repeatedly halving the search range. It compares the target to the middle element: if they match, the search is done; if the target is smaller, it continues in the left half; if the target is larger, it continues in the right half. Each step discards half of the remaining elements.

Because the search space halves every step, binary search runs in O(log n) time, which is dramatically faster than the O(n) of scanning every element. Searching a sorted list of one million items takes about twenty comparisons.

The key requirement is that the data must already be sorted. If it is not, you must sort it first, which costs O(n log n), or use a different approach. Binary search can be written iteratively with a loop or recursively. A common bug is computing the middle index as (low + high) / 2, which can overflow in some languages; a safer form is low + (high - low) / 2.
