from typing import Annotated, Optional

import pytest

from func_validator import (
    validate_params,
    ValidationError,
    MustBePositive,
    must_be_positive,
    MustBeLessThan,
    DependsOn,
)


MBLT = MustBeLessThan


class TestDecoratorFn:

    @classmethod
    def setup_class(cls):

        # TEST FUNCTIONS
        @validate_params
        def fn__1(self, arg__1: int,
                  arg__2: Annotated[int, "Just a Metadata"]): ...

        @validate_params
        def fn__2(self, arg__1: Annotated[Optional[int], must_be_positive]):
            ...

        @validate_params(check_arg_types=True)
        def fn__3(self, arg__1: int, arg__2: Optional[float] = None): ...

        # TEST CLASSES
        class Foo:

            def __init__(self, y: float):
                self.y = y

            @property
            def y(self):
                return self._y

            @y.setter
            @validate_params
            def y(self, y: Annotated[float,
                                     DependsOn(cmpr_args={"x": (MBLT, "")})]):
                self._y = y

        # TEST VARIABLES
        cls.fn__1 = fn__1
        cls.fn__2 = fn__2
        cls.fn__3 = fn__3
        cls.foo_cls = Foo

    def test_decorator_fn(self):
        self.fn__1(2, 3)
        self.fn__2(2)
        self.fn__3(20)

    def test_decorator_fn_errors(self):
        with pytest.raises(TypeError):
            validate_params("invalid_decorator_arg")

        with pytest.raises(ValidationError):
            self.fn__3(2.0)

        with pytest.raises(ValidationError):
            @validate_params
            def fn(arg__1: Annotated[int,
                                     DependsOn(cmpr_args={"x": (MBLT, "")})]):
                ...

            fn(5)

        with pytest.raises(ValidationError):
            foo = self.foo_cls(3)
            foo.y = 4
