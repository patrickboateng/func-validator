from typing import Final, Optional, Type

from ._core import ErrorMsg, T, ValidationError, Validator

_DATATYPE_ERR_MSG = "${arg_name} must be of type ${arg_type}, got " \
                    "${arg_value_type}: ${arg_value} instead."

_DATATYPE_TRUTHY_ERR_MSG = "${arg_name} must have a truthy value."


def _must_be_truthy(
    arg_value: T,
    arg_name: str,
    err_msg: str,
    extra_err_msg_args: dict,
):
    if not bool(arg_value):
        err_msg = ErrorMsg(err_msg).transform(arg_value=arg_value,
                                              arg_name=arg_name,
                                              **extra_err_msg_args)
        raise ValidationError(err_msg)


def _must_be_a(
    arg_val: T,
    arg_name: str,
    *,
    arg_type: Type[T],
    err_msg: str,
    extra_err_msg_args: dict,
) -> None:
    if not isinstance(arg_val, arg_type):
        err_msg = ErrorMsg(err_msg).transform(arg_value=arg_val,
                                              arg_name=arg_name,
                                              arg_type=arg_type,
                                              arg_value_type=type(arg_val),
                                              **extra_err_msg_args)
        raise ValidationError(err_msg)


class MustBeA(Validator):
    """Validator which checks if an argument value is of a specific type."""

    DEFAULT_ERROR_MSG: Final[str] = _DATATYPE_ERR_MSG

    def __init__(
        self,
        arg_type: Type[T],
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ) -> None:
        """
        :param arg_type: The type the argument value should be.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.arg_type = arg_type

    def __call__(self, arg_value: T, arg_name: str, *args, **kw) -> None:
        _must_be_a(arg_value,
                   arg_name,
                   arg_type=self.arg_type,
                   err_msg=self.err_msg,
                   extra_err_msg_args=self.extra_err_msg_args)


class MustBeTruthy(Validator):

    DEFAULT_ERROR_MSG: Final[str] = _DATATYPE_TRUTHY_ERR_MSG

    def __call__(self, arg_value: T, arg_name: str, *args, **kw):
        _must_be_truthy(arg_value,
                        arg_name,
                        err_msg=self.err_msg,
                        extra_err_msg_args=self.extra_err_msg_args)


# Concise forms for some validators
must_be_truthy = MustBeTruthy()
