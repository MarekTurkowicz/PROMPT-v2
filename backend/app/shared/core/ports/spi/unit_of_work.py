from collections.abc import Callable
from typing import Protocol


class UnitOfWork(Protocol):
    def run[ResultT](self, work: Callable[[], ResultT]) -> ResultT:
        """
        Runs ``work`` in one transaction: commits when it returns, rolls back when it raises.
        A call inside ``work`` joins the running transaction. An adapter can call ``work`` again
        after a transient database error, so ``work`` must only change the database.
        """
        ...
