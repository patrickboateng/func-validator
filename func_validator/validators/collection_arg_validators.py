from operator import contains
from collections.abc import Sized
from typing import Callable, Container, Final, Iterable, Optional

from ._core import ErrorMsg, Number, T, ValidationError, Validator
from .numeric_arg_validators import (
    MustBeBetween,
    MustBeEqual,
    MustBeGreaterThan,
    MustBeGreaterThanOrEqual,
    MustBeLessThan,
    MustBeLessThanOrEqual,
    MustNotBeEqual,
)

# Default Validator Error Messages
_COLLECTION_LEN_ERR_MSG = "Length of ${arg_name}: ${arg_value} must be " \
                          "${fn_symbol} ${to}"

_COLLECTION_LEN_BTWN_ERR_MSG = "Length of ${arg_name}: ${arg_value} must be " \
                               "${min_fn_symbol} ${min_value} and " \
                               "${max_fn_symbol} ${max_value}"

_COLLECTION_VALUES_ERR_MSG = "Values of ${arg_name}: ${arg_value} " \
                             "must be ${fn_symbol} ${to}"

_COLLECTION_VALUES_BTWN_ERR_MSG = "Values of ${arg_name}: ${arg_value} must " \
                                  "be ${min_fn_symbol} ${min_value} and " \
                                  "${max_fn_symbol} ${max_value} "

_COLLECTION_MEMBER_OF_ERR_MSG = "${arg_name}: ${arg_value} must be in " \
                                "${value_set}"


def _iter_len_vald(arg_val: Sized, arg_name: str, /, *, func: Callable):
    func(len(arg_val), arg_name)


def _iter_vals_vald(arg_val: Iterable, arg_name: str, /, *, func: Callable):
    for val in arg_val:
        func(val, arg_name)


def _must_be_member_of(
    arg_value,
    arg_name: str,
    /,
    *,
    value_set: Container,
    err_msg: str,
    extra_err_msg_args: dict,
):
    if not contains(value_set, arg_value):
        err_msg = ErrorMsg(err_msg).transform(arg_value=arg_value,
                                              arg_name=arg_name,
                                              value_set=repr(value_set),
                                              **extra_err_msg_args)
        raise ValidationError(err_msg)


class CollectionLenValidator(Validator):
    DEFAULT_ERROR_MSG: Final[str] = _COLLECTION_LEN_ERR_MSG

    __slots__ = ("iter_len",)

    def __init_subclass__(cls, **kw):
        if "__slots__" not in cls.__dict__:
            cls.__slots__ = ()
        super().__init_subclass__(**kw)


class CollectionValsValidator(CollectionLenValidator):
    DEFAULT_ERROR_MSG: Final[str] = _COLLECTION_VALUES_ERR_MSG
    __slots__ = ("min_value", "max_value")


class MustBeMemberOf(Validator):
    """Validator which checks if an argument is a member of a specified set
    (`value_set`). The only requirement for the set is to support the `in`
    operator.
    """

    DEFAULT_ERROR_MSG: Final[str] = _COLLECTION_MEMBER_OF_ERR_MSG

    __slots__ = ('value_set',)

    def __init__(
        self,
        value_set: Container,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param value_set: The set of values the argument should be a member of.
                          **`value_set` must support the `in` operator**.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.value_set = value_set

    def __call__(self, arg_value: T, arg_name: str, *args, **kw):
        _must_be_member_of(arg_value,
                           arg_name,
                           value_set=self.value_set,
                           err_msg=self.err_msg,
                           extra_err_msg_args=self.extra_err_msg_args)


class MustBeEmpty(CollectionLenValidator):
    """Validator which checks if an iterable is empty."""

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeEqual(
            0, err_msg=self.err_msg, extra_err_msg_args=self.extra_err_msg_args
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustBeNonEmpty(CollectionLenValidator):
    """Validator which checks if an iterable is not empty."""

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustNotBeEqual(
            0, err_msg=self.err_msg, extra_err_msg_args=self.extra_err_msg_args
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthEqual(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is equal to a specific
    length.
    """

    def __init__(
        self,
        iter_len: int,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param iter_len: The length, the iterable's length should be equal to.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.iter_len = iter_len

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeEqual(self.iter_len,
                         err_msg=self.err_msg,
                         extra_err_msg_args=self.extra_err_msg_args)
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthGreaterThan(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is greater than a specific
    length.
    """

    def __init__(
        self,
        iter_len: int,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param iter_len: The length, the iterable's length should be greater
                         than.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """

        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.iter_len = iter_len

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeGreaterThan(self.iter_len,
                               err_msg=self.err_msg,
                               extra_err_msg_args=self.extra_err_msg_args)
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthGreaterThanOrEqual(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is greater than or equal to
    a specific length.
    """

    def __init__(
        self,
        iter_len: int,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param iter_len: The length, the iterable's length should be greater
                         than or equal to.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """

        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.iter_len = iter_len

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeGreaterThanOrEqual(
            self.iter_len,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthLessThan(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is less than a specific
    length.
    """

    def __init__(
        self,
        iter_len: int,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param iter_len: The length, the iterable's length should be less than.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.iter_len = iter_len

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeLessThan(
            self.iter_len,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthLessThanOrEqual(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is less than or equal to a
    specific length.
    """

    def __init__(
        self,
        iter_len: int,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param iter_len: The length, the iterable's length should be less than
                         or equal to.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.iter_len = iter_len

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeLessThanOrEqual(
            self.iter_len,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveLengthBetween(CollectionLenValidator):
    """
    Validator which checks if an iterable's length is between two specific
    lengths.
    """

    DEFAULT_ERROR_MSG: Final[str] = _COLLECTION_LEN_BTWN_ERR_MSG

    __slots__ = ("min_len",
                 "max_len",
                 "min_len_inclusive",
                 "max_len_inclusive")

    def __init__(
        self,
        *,
        min_len: int,
        max_len: int,
        min_len_inclusive: bool = True,
        max_len_inclusive: bool = True,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param min_len: The minimum length of the iterable
                        (inclusive or exclusive based on `min_len_inclusive`).
        :param max_len: The maximum length of the iterable
                        (inclusive or exclusive based on `max_len_inclusive`).
        :param min_len_inclusive: If True, min_len is inclusive.
        :param max_len_inclusive: If True, max_len is inclusive.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.min_len = min_len
        self.max_len = max_len
        self.min_len_inclusive = min_len_inclusive
        self.max_len_inclusive = max_len_inclusive

    def __call__(self, arg_value: Sized, arg_name: str, *args, **kw):
        fn = MustBeBetween(
            min_value=self.min_len,
            max_value=self.max_len,
            min_inclusive=self.min_len_inclusive,
            max_inclusive=self.max_len_inclusive,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_len_vald(arg_value, arg_name, func=fn)


class MustHaveValuesGreaterThan(CollectionValsValidator):
    """
    Validator which checks if all the values in an iterable is greater than a
    specific value.
    """

    def __init__(
        self,
        min_value: Number,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param min_value: The minimum value all the values in the iterable
                          should be greater than.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.min_value = min_value

    def __call__(self, arg_value: Iterable, arg_name: str, *args, **kw):
        fn = MustBeGreaterThan(self.min_value,
                               err_msg=self.err_msg,
                               extra_err_msg_args=self.extra_err_msg_args)
        _iter_vals_vald(arg_value, arg_name, func=fn)


class MustHaveValuesGreaterThanOrEqual(CollectionValsValidator):
    """
    Validator which checks if all the values in an iterable is greater than or
    equal to a specific value.
    """

    def __init__(
        self,
        min_value: Number,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param min_value: The minimum value all the values in the iterable
                          should be greater than or equal to.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.min_value = min_value

    def __call__(self, arg_value: Iterable, arg_name: str, *args, **kw):
        fn = MustBeGreaterThanOrEqual(
            self.min_value,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_vals_vald(arg_value, arg_name, func=fn)


class MustHaveValuesLessThan(CollectionValsValidator):
    """
    Validator which checks if all the values in an iterable is less than a
    specific value.
    """
#########

    def __init__(
        self,
        max_value: Number,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param max_value: The maximum value all the values in the iterable
                          should be less than.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.max_value = max_value

    def __call__(self, values: Iterable, arg_name: str, *args, **kw):
        fn = MustBeLessThan(self.max_value,
                            err_msg=self.err_msg,
                            extra_err_msg_args=self.extra_err_msg_args)
        _iter_vals_vald(values, arg_name, func=fn)


class MustHaveValuesLessThanOrEqual(CollectionValsValidator):
    """
    Validator which checks if all the values in an iterable is less than or
    equal to a specific value.
    """

    def __init__(
        self,
        max_value: Number,
        *,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param max_value: The maximum value all the values in the iterable
                          should be less than or equal to.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.max_value = max_value

    def __call__(self, values: Iterable, arg_name: str, *args, **kw):
        fn = MustBeLessThanOrEqual(
            self.max_value,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_vals_vald(values, arg_name, func=fn)


class MustHaveValuesBetween(CollectionValsValidator):
    """
    Validator which checks if all the values in an iterable is between two
    specific values.
    """

    DEFAULT_ERROR_MSG: Final[str] = _COLLECTION_VALUES_BTWN_ERR_MSG

    __slots__ = ("min_value",
                 "max_value",
                 "min_value_inclusive",
                 "max_value_inclusive")

    def __init__(
        self,
        *,
        min_value: Number,
        max_value: Number,
        min_value_inclusive: bool = True,
        max_value_inclusive: bool = True,
        err_msg: Optional[str] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param min_value: The minimum value all the values in the iterable
                          should be greater than.
                          (inclusive or exclusive based on min_inclusive).
        :param max_value: The maximum value all the values in the iterable
                          should be less than.
                          (inclusive or exclusive based on max_inclusive).
        :param min_value_inclusive: If True, min_value is inclusive.
        :param max_value_inclusive: If True, max_value is inclusive.
        :param err_msg: Error message displayed by `ValidationError` exception.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.

        """
        super().__init__(err_msg=err_msg,
                         extra_err_msg_args=extra_err_msg_args)
        self.min_value = min_value
        self.max_value = max_value
        self.min_value_inclusive = min_value_inclusive
        self.max_value_inclusive = max_value_inclusive

    def __call__(self, values: Iterable, arg_name: str, *args, **kw):
        fn = MustBeBetween(
            min_value=self.min_value,
            max_value=self.max_value,
            min_inclusive=self.min_value_inclusive,
            max_inclusive=self.max_value_inclusive,
            err_msg=self.err_msg,
            extra_err_msg_args=self.extra_err_msg_args,
        )
        _iter_vals_vald(values, arg_name, func=fn)


must_be_empty: Final = MustBeEmpty()
must_be_non_empty: Final = MustBeNonEmpty()
