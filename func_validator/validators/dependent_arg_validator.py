from collections.abc import Mapping, Sequence
from typing import Optional, TypeAlias

from ._core import T, ValidationError, Validator


__all__ = ["DependsOn"]


_CMPR_VAL_TYPE: TypeAlias = Sequence[Validator, str]
_CDTN_VAL_TYPE: TypeAlias = Sequence[Validator, str, T]


class DependsOn(Validator):

    """Class to indicate that a function argument depends on another
    argument.

    When an argument is marked as depending on another, it implies that the
    presence or value of one argument may influence the validation of the
    other (the dependent).
    """

    DEFAULT_ERROR_MSG = ""

    __slots__ = ('cmpr_args', 'cdtn_args')

    def __init__(
        self,
        *,
        cmpr_args: Optional[Mapping[str, _CMPR_VAL_TYPE]] = None,
        cdtn_args: Optional[Mapping[str, _CDTN_VAL_TYPE]] = None,
        extra_err_msg_args: Optional[dict] = None,
    ):
        """
        :param cmpr_args: A dict which contains the arguments the parameter
                          value should be compared to. The keys of `cmpr_args`
                          are the names of the arguments and the value of each
                          key is a tuple (or sequence) which consists of two
                          values, the validator, and the error message
                          respectively.
        :param cdtn_args: A dict which contains the arguments whose values has
                          to be matched inorder for the validator to run on the
                          parameter's value. The keys of `cdtn_args` are the
                          names of the arguments whose value has to be matched,
                          and the value of each key contain a tuple
                          (or sequence) which consists of three values, the
                          validator, error message, and the value
                          (the arguments value must be equal to this, for the
                          validator to execute) respectively.
        :param extra_err_msg_args: Extra error message arguments interpolated
                                   into `err_msg`. See
                                   [custom validation](../customization/custom-validators.ipynb)
                                   page for examples on how this works.
        """

        super().__init__(extra_err_msg_args=extra_err_msg_args)

        self.cmpr_args = cmpr_args
        self.cdtn_args = cdtn_args

    def __call__(self, arg_val: T, arg_name: str, *args, **kw) -> None:
        fn_args = kw["fn_args"]
        if self.cmpr_args:
            self._cmpr_validation(arg_val, arg_name, fn_args)
        if self.cdtn_args:
            self._cdtn_validation(arg_val, arg_name, fn_args)

    @staticmethod
    def _get_fn_arg_val(arg_name: str, fn_args: dict) -> T:
        if arg_name in fn_args:
            arg_val = fn_args[arg_name]
        else:
            err_msg = f"{arg_name} was not found in function arguments"
            # A decorated method/property whose dependent
            # argument should be retrieved from 'self'
            if 'self' in fn_args:
                instance = fn_args.get("self")
                if hasattr(instance, arg_name):
                    arg_val = getattr(instance, arg_name)
                else:
                    raise ValidationError(err_msg)
            else:
                raise ValidationError(err_msg)
        return arg_val

    def _cmpr_validation(self, arg_val: T, arg_name: str, fn_args) -> None:
        for fn_arg_name in self.cmpr_args:
            fn_arg_metadata = self.cmpr_args[fn_arg_name]
            validator = fn_arg_metadata[0]
            err_msg = fn_arg_metadata[1]
            fn_arg_val = self._get_fn_arg_val(fn_arg_name, fn_args)
            fn_arg_info = {'fn_arg_name': fn_arg_name,
                           'fn_arg_val': fn_arg_val}
            self.extra_err_msg_args |= fn_arg_info
            err_args = self.extra_err_msg_args
            validator = validator.create_validator(fn_arg_val,
                                                   err_msg=err_msg,
                                                   extra_err_msg_args=err_args)
            validator(arg_val, arg_name)

    def _cdtn_validation(self, arg_val: T, arg_name: str, fn_args) -> None:
        for fn_arg_name in self.cdtn_args:
            fn_arg_metadata = self.cdtn_args[fn_arg_name]
            fn_arg_val = self._get_fn_arg_val(fn_arg_name, fn_args)
            cdtn_arg_val = fn_arg_metadata[2]
            if fn_arg_val == cdtn_arg_val:
                fn_arg_info = {"fn_arg_name": fn_arg_name,
                               "fn_arg_val": fn_arg_val}
                validator = fn_arg_metadata[0]
                err_msg = fn_arg_metadata[1]
                self.extra_err_msg_args |= fn_arg_info
                # The validator has already been created, so you need to
                # check the err_msg before making any modification to it.
                if err_msg:
                    validator.err_msg = err_msg
                validator.extra_err_msg_args |= self.extra_err_msg_args
                validator(arg_val, arg_name)
