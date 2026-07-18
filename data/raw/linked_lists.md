# Linked Lists

A linked list is a linear data structure made of nodes, where each node stores a value and a reference (a pointer) to the next node. Unlike an array, the elements are not stored in contiguous memory; instead, each node points to the location of the next one. The list is accessed through a reference to its first node, called the head.

Inserting or removing an element at the front of a linked list is O(1), because you only update a couple of pointers. This is faster than an array, where inserting at the front requires shifting every other element. The trade-off is that accessing the nth element is O(n), because you must follow the chain of pointers from the head, whereas arrays give O(1) random access by index.

A singly linked list has pointers in one direction only. A doubly linked list adds a pointer to the previous node, allowing backward traversal. Linked lists are used to implement stacks, queues, and adjacency lists for graphs.
