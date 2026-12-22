from app.adapters.base import BaseControllerAdapter


class ControllerAlreadyRegisteredError(ValueError):
    pass


class ControllerNotRegisteredError(KeyError):
    pass


class ControllerRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, BaseControllerAdapter] = {}

    def register(
        self,
        controller_id: str,
        adapter: BaseControllerAdapter,
    ) -> None:
        if not isinstance(adapter, BaseControllerAdapter):
            raise TypeError("Adapter must implement BaseControllerAdapter.")

        if controller_id in self._adapters:
            raise ControllerAlreadyRegisteredError(
                f"Controller '{controller_id}' is already registered."
            )

        self._adapters[controller_id] = adapter

    def get(self, controller_id: str) -> BaseControllerAdapter:
        try:
            return self._adapters[controller_id]
        except KeyError:
            raise ControllerNotRegisteredError(
                f"Controller '{controller_id}' is not registered."
            ) from None
