from typing import Annotated, Optional

import pytest

from func_validator import (
    must_be_truthy,
    must_be_positive,
    DependsOn,
    MustBeMemberOf,
    ValidationError,
    MustBeLessThan,
    MustBeGreaterThan,
    validate_params,
)


MBLT = MustBeLessThan
MBGT = MustBeGreaterThan


class TestDependsOnValidator:
    @classmethod
    def setup_class(cls):
        # Validators
        errmsg = "arg__1 has to be provided if arg__2 is rectangle"
        depends_on_vald_kw = DependsOn(
            cdtn_args={"arg__2": (must_be_truthy, errmsg, "rectangle")}
        )
        depends_on_vald_kw_2 = DependsOn(
            # arg__2 does not exist
            cmpr_args={"arg__2": (MustBeLessThan, None)},
        )
        depends_on_vald_arg = DependsOn(cmpr_args={"arg__1": (MBLT, None)})
        must_be_member_of_vald = MustBeMemberOf(["square", "rectangle"])

        # Testing object (function)
        @validate_params
        def _foo_fn(
            self,
            arg__1: Annotated[Optional[float],
                              depends_on_vald_kw, must_be_positive] = None,
            arg__2: Annotated[Optional[str],
                              must_be_member_of_vald] = "square",
        ): ...

        class Foo:

            def __init__(self, arg__1: int = 10, arg__2: int = 5):
                self.arg__1 = arg__1
                self.arg__2 = arg__2

            @property
            def arg__2(self):
                return self._arg__2

            @arg__2.setter
            @validate_params
            def arg__2(self, arg__2: Annotated[int, depends_on_vald_arg]):
                self._arg__2 = arg__2

        # If dependent argument does not exist.
        class Bar:

            # def __init__(self, arg__1: int = 5):
            #     self.arg__1 = arg__1

            @property
            def arg__1(self): ...

            @arg__1.setter
            @validate_params
            def arg__1(self, arg__1: Annotated[int, depends_on_vald_kw_2]): ...

        cls.foo_fn = _foo_fn  # function to test
        cls.foo_cls = Foo()  # class to test
        cls.bar_cls = Bar    # class type to test

    def test_depends_on_validator_4_kw_args(self):
        self.foo_fn()
        self.foo_fn(arg__1=10)
        self.foo_fn(arg__1=10, arg__2="rectangle")

    def test_depends_on_validator_errors_4_kw_args(self):
        with pytest.raises(ValidationError):
            self.foo_fn(arg__2="rectangle")

        with pytest.raises(ValidationError):
            self.foo_fn(arg__1=-10)

    def test_depends_on_validator_4_pos_args(self):
        assert self.foo_cls.arg__2 == 5
