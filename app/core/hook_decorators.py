def make_decorator(event_name: str):
    def decorator(fn=None, *, order: int = 0):
        def apply(f):
            setattr(f, "_hook_type", event_name)
            setattr(f, "_hook_order", order)
            return f

        return apply if fn is None else apply(fn)

    return decorator


# Before and after decorators for various lifecycle events
before_initialize = make_decorator("before_initialize")
after_initialize = make_decorator("after_initialize")

before_create = make_decorator("before_create")
after_create = make_decorator("after_create")

before_flush = make_decorator("before_flush")
after_flush = make_decorator("after_flush")

before_update = make_decorator("before_update")
after_update = make_decorator("after_update")
