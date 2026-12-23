from app.adapters.base import BaseControllerAdapter


class ControllerAlreadyRegisteredError(ValueError):
    pass


class ControllerNotRegisteredError(KeyError):
    pass


class ControllerRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, BaseControllerAdapter] = {}
        self._signatures: dict[str, tuple[str, bool, str, str, str]] = {}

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
        self._signatures.pop(controller_id, None)

    def refresh(
        self,
        controller_id: str,
        adapter: BaseControllerAdapter,
        signature: tuple[str, bool, str, str, str],
    ) -> None:
        self.register_with_signature(controller_id, adapter, signature)

    def register_with_signature(
        self,
        controller_id: str,
        adapter: BaseControllerAdapter,
        signature: tuple[str, bool, str, str, str],
    ) -> None:
        if not isinstance(adapter, BaseControllerAdapter):
            raise TypeError("Adapter must implement BaseControllerAdapter.")
        self._adapters[controller_id] = adapter
        self._signatures[controller_id] = signature

    def get_signature(
        self,
        controller_id: str,
    ) -> tuple[str, bool, str, str, str] | None:
        return self._signatures.get(controller_id)

    def remove(self, controller_id: str) -> None:
        self._adapters.pop(controller_id, None)
        self._signatures.pop(controller_id, None)

    def contains(self, controller_id: str) -> bool:
        return controller_id in self._adapters

    def get(self, controller_id: str) -> BaseControllerAdapter:
        try:
            return self._adapters[controller_id]
        except KeyError:
            raise ControllerNotRegisteredError(
                f"Controller '{controller_id}' is not registered."
            ) from None
