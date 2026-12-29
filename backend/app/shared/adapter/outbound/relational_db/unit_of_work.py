from collections.abc import Callable

from django.db import transaction

from app.shared.core.ports.spi.unit_of_work import UnitOfWork


class DjangoUnitOfWork(UnitOfWork):
    def run[ResultT](self, work: Callable[[], ResultT]) -> ResultT:
        with transaction.atomic():
            return work()
