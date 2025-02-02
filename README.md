Implements a `Fork` class to perform arithmetic on conditional expressions.
Based on the `pyeda` library for Boolean manipulation. Initial proof-of-concept version.

```
>>> from forklift import Fork, var
>>> a, b, c = map(var, 'abc')
>>> (a & b) * 10 + 5
<Fork: 15 if And(a, b) | 5 if Or(~a, ~b) >
>>> a + b
<Fork: 2 if And(a, b) | 1 if Or(And(~a, b), And(a, ~b)) | 0 if And(~a, ~b) >
>>> a ^ b ^ c
<Fork: True if Or(And(~a, b, ~c), And(~a, ~b, c), And(a, b, c), And(a, ~b, ~c)) | False if Or(And(a, b, ~c), And(~a, ~b, ~c), And(a, ~b, c), And(~a, b, c)) >
```
