import itertools
from collections.abc import Callable, Iterable
from typing import Any, Hashable, Self

from pyeda.boolalg.expr import And, Expression, One, Or, Zero, exprvar
from pyeda.boolalg.minimization import espresso_exprs


class Fork:

    def __init__(self, value: Any = None, *, partition: Iterable[tuple[Any, Expression]] | None = None, complete: bool = True):
        if partition is not None:
            if value is None:
                self.partition = tuple(partition)
            else:
                raise TypeError("Fork instantiated with both value and partition")
        elif isinstance(value, Fork):
            self.partition = value.partition
        elif isinstance(value, Expression):
            if complete:
                self.partition = ((True, value), (False, ~value))
            else:
                self.partition = ((True, value),)
        else:
            self.partition = ((value, One),)

    def __repr__(self) -> str:
        part_str = ' | '.join(f'{value} if {condition}' for value, condition in self.partition)
        return f'<Fork: {part_str} >'

    @classmethod
    def zip(cls, *forks: Iterable[Self]) -> Self:
        partition = []
        for classes in itertools.product(*(f.partition for f in forks)):
            zipped_values, zipped_conditions = zip(*classes)
            condition = And(*zipped_conditions)
            condition = condition.simplify()
            if condition.satisfy_one() is not None:
                partition.append((zipped_values, condition))
        return Fork(partition=partition)

    def _map(self, function: Callable) -> Self:
        partition = [(function(*value), condition) for value, condition in self.partition]
        return Fork(partition=partition)

    def _simplify(self) -> Self:
        partition_values = []
        partition_conditions = []
        hashables = {}
        unhashable_values = []
        unhashable_classes = []
        for value, condition in self.partition:
            if isinstance(value, Hashable):
                try:
                    class_index = hashables[value]
                except KeyError:
                    hashables[value] = len(partition_values)
                    partition_values.append(value)
                    partition_conditions.append(condition)
                    continue
            else:
                try:
                    lookup_index = unhashable_values.index(value)
                    class_index = unhashable_classes[lookup_index]
                except ValueError:
                    unhashable_values.append(value)
                    unhashable_classes.append(len(partition_values))
                    partition_values.append(value)
                    partition_conditions.append(condition)
                    continue
            partition_conditions[class_index] = Or(partition_conditions[class_index], condition)
        nontrivial = [cond.to_dnf() for cond in partition_conditions if cond not in (Zero, One)]
        simplified = espresso_exprs(*nontrivial) if nontrivial else nontrivial
        simplified_iter = iter(simplified)
        partition_conditions = [cond if cond in (Zero, One) else next(simplified_iter) for cond in partition_conditions]
        partition = zip(partition_values, partition_conditions)
        return Fork(partition=partition)

    def _op(self, function: Callable, *args, **kwargs):
        forked_args = map(Fork, args)
        forked_kwargs = dict(itertools.starmap(lambda key, value: (key, Fork(value)), kwargs.items()))
        return Fork.zip(self, *forked_args, **forked_kwargs)._map(function)._simplify()

    @classmethod
    def _implement(cls, name: str):
        def method(self, *args, **kwargs):
            def call_method(obj, *args, **kwargs):
                return getattr(obj, name)(*args, **kwargs)
            return self._op(call_method, *args, **kwargs)
        setattr(cls, name, method)

    def __bool__(self) -> bool:
        raise NotImplementedError

    def __hash__(self) -> int:
        return hash(self.partition)


_dunder = (
    '__eq__', '__ne__', '__lt__', '__le__', '__gt__', '__ge__',
    '__add__', '__sub__', '__mul__', '__matmul__', '__truediv__',
    '__floordiv__', '__mod__', '__divmod__', '__pow__',
    '__lshift__', '__rshift__', '__and__', '__or__', '__xor__',
    '__radd__', '__rsub__', '__rmul__', '__rmatmul__', '__rtruediv__',
    '__rfloordiv__', '__rmod__', '__rdivmod__', '__rpow__',
    '__rlshift__', '__rrshift__', '__rand__', '__ror__', '__rxor__',
    '__invert__', '__neg__', '__pos__', '__abs__',
    '__round__', '__trunc__', '__floor__', '__ceil__',
    '__call__', '__getitem__', '__contains__',
)

for _name in _dunder:
    Fork._implement(_name)


def var(name: str) -> Fork:
    return Fork(exprvar(name))


__all__ = ["Fork", "var"]

