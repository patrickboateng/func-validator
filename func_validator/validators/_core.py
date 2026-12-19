from abc import ABC, abstractmethod
from string import Template
from typing import Optional, TypeAlias, TypeVar, Self

__all__ = [
    "Number",
    "OPERATOR_SYMBOLS",
    "T",
    "ErrorMsg",
    "Validator",
    "ValidationError",
]

Number: TypeAlias = int | float
T = TypeVar("T")

OPERATOR_SYMBOLS: dict[str, str] = {
    "eq": "==",
    "ge": ">=",
    "gt": ">",
    "le": "<=",
    "lt": "<",
    "ne": "!=",
    "isclose": "≈",
}


class ValidationError(Exception):
    """Exception raised when function/method argument validation fails."""


class ErrorMsg(Template):
    def transform(self, **kwargs) -> str:
        return self.safe_substitute(kwargs)


class Validator(ABC):
    """ Abstract base class for all validator classes.

    It is required for subclasses of this class to implement the `__call__`
    method with two required parameters, `arg_value` (type: Any) and
    `arg_name` (type: str). The `__call__` method is where the argument
    validation logic is written, if the validation is successful, you don't
    need to do anything else, but when it fails you need to raise the
    `ValidationError` exception. Review the code example below:


    ```python

    from typing import Annotated
    from func_validator import validate_params, Validator, ValidationError

    class MustBeEven(Validator):

        def __call__(self, arg_val: int, arg_name: str, *args, **kw) -> None:
            if arg_value % 2 != 0:
                err_msg = f"{arg_name}: {arg_value} must be even"
                raise ValidationError(err_msg)

    ```

    Checkout the [custom validation](../customization/custom-validators.ipynb)
    page for more examples.

    """

    DEFAULT_ERROR_MSG: str = ""

    __slots__ = ('err_msg', 'extra_err_msg_args')

    def __init__(
        self,
        *,
        err_msg: str = "",
        extra_err_msg_args: Optional[dict] = None,
    ) -> None:
        """
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        self.err_msg = err_msg or self.DEFAULT_ERROR_MSG
        self.extra_err_msg_args = extra_err_msg_args or {}

    @abstractmethod
    def __call__(self, arg_value: T, arg_name: str, *args, **kw) -> T: ...

    @classmethod
    def create_validator(cls, *args, **kw) -> Self:
        """Creates a new validator class."""
        return cls(*args, **kw)
