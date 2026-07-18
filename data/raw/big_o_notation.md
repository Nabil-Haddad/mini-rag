# Big-O Notation

Big-O notation describes how the running time or memory use of an algorithm grows as the input size grows. It focuses on the dominant term and ignores constants, because what matters at scale is the shape of the growth, not the exact count of operations.

Common complexities, from fastest to slowest, are: O(1) constant time, where the work does not depend on input size; O(log n) logarithmic time, as in binary search; O(n) linear time, as in scanning a list once; O(n log n), typical of efficient sorting algorithms like merge sort; O(n squared) quadratic time, as in nested loops over the same data; and O(2^n) exponential time, seen in naive recursive solutions to some combinatorial problems.

Big-O expresses the worst-case upper bound. Related notations include Big-Omega for the best-case lower bound and Big-Theta for a tight bound that holds in both directions. When comparing algorithms, a lower-order complexity almost always wins for large inputs, even if it has a larger constant factor for small inputs.
