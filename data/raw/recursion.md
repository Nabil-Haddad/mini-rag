# Recursion

Recursion is a technique where a function solves a problem by calling itself on a smaller version of the same problem. Every recursive function needs two parts: a base case that stops the recursion, and a recursive case that moves toward the base case. Without a base case, the function calls itself forever and eventually crashes with a stack overflow.

A classic example is factorial. factorial(n) returns n times factorial(n - 1), with the base case factorial(0) equal to 1. Each call waits for the call beneath it to return, building up a stack of pending calls. When the base case is reached, the stack unwinds and the results combine.

Recursion is natural for problems with self-similar structure, such as traversing trees, exploring graphs, and divide-and-conquer algorithms like merge sort and quicksort. Its cost is the memory used by the call stack: deep recursion can exhaust the stack. Some recursive functions can be rewritten as loops, and tail-recursive calls can be optimised by some languages, though not by standard Python.
