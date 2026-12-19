import inspect
from functools import partial, wraps
from typing import (
    Annotated,
    Any,
    Callable,
    ParamSpec,
    TypeAlias,
    TypeVar,
    Union,
    get_args,
    get_origin,
    get_type_hints,
)

from .validators import DependsOn, MustBeA, Validator

P = ParamSpec("P")
R = TypeVar("R")
T = TypeVar("T")
DecoratorOrWrapper: TypeAlias = (
    Callable[[Callable[P, R]], Callable[P, R]] | Callable[P, R]
)

#: Values which are accepted when the
#: argument type is marked as optional
ALLOWED_OPTIONAL_VALUES = (None,)


def _is_arg_type_optional(arg_type: T) -> bool:
    is_optional = False
    if get_origin(arg_type) is Union:
        is_optional = get_args(arg_type)[1] is type(None)
    return is_optional


# A custom function to add additional functionality to typing.get_args
def _get_args(tp, arg_value: Any):
    arg_validators: tuple = ()
    _args = get_args(tp)
    if len(_args) == 0:
        arg_type = tp
    else:
        if get_origin(tp) is Annotated:
            arg_type, *arg_validators = _args
        else:
            # e.g. Optional[str]
            tmp_t = _args[0]
            arg_t = type(arg_value)
            arg_type = tmp_t if arg_t == tmp_t else arg_t
    return (arg_type, arg_validators)


def _apply_arg_validators(fn: Callable[P, R],
                          check_arg_types: bool) -> Callable[P, R]:
    @wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        # Obtaining arguments passed to the called decorated function
        sig = inspect.signature(fn)
        bound_args = sig.bind(*args, **kwargs)
        bound_args.apply_defaults()
        arguments = bound_args.arguments
        # Obtaining type hints with additional
        # metadata attached to typing.Annotated
        func_type_hints = get_type_hints(fn, include_extras=True)
        func_type_hints.pop('return', None)  # remove return type hints.

        for arg_name, arg_annotation in func_type_hints.items():
            arg_value = arguments[arg_name]
            arg_type, arg_validators = _get_args(arg_annotation, arg_value)

            if check_arg_types:
                type_check_vald = MustBeA(arg_type)
                type_check_vald(arg_value, arg_name)

            for arg_validator in arg_validators:
                if isinstance(arg_validator, Validator):
                    is_depends_on_vald = isinstance(arg_validator, DependsOn)
                    is_arg_optional = _is_arg_type_optional(arg_type)
                    skip = (
                        is_arg_optional
                        and arg_value in ALLOWED_OPTIONAL_VALUES
                        and not is_depends_on_vald
                    )

                    if skip:
                        continue

                    arg_validator(arg_value, arg_name, fn_args=arguments)

        return fn(*args, **kwargs)

    return wrapper


def validate_params(
    func: Callable[P, R] | None = None,
    /,
    *,
    check_arg_types: bool = False,
) -> DecoratorOrWrapper:
    """Decorator to validate function/method arguments at runtime based on
    their type annotations using `typing.Annotated` and custom validators. This
    ensures that each argument passes any attached validators.

    :param func: The function/method to be decorated. If `func` is `None`, then
                 a decorator is returned, this makes it possible to pass extra
                 argument (`check_arg_types`) to the decorator.

    :param check_arg_types: If True, all arguments are checked to see if they
                            have the correct datatype.

    :raises TypeError: If `func` is not callable or None.

    :return: The decorated function with argument validation, or a decorator
             if `func` is None.
    """

    # If no function is provided, return the decorator
    # validate_params was called with parenthesis (@validate_params())
    if func is None:
        return partial(_apply_arg_validators, check_arg_types=check_arg_types)

    # If a function is provided, apply the decorator directly and
    # return the wrapper function
    # validate_params was called with no parenthesis (@validate_params)
    if callable(func):
        return _apply_arg_validators(func, check_arg_types)

    raise TypeError("The first argument must be a callable/function or None.")
