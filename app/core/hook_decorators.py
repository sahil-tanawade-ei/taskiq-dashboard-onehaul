def make_decorator(event_name: str):
    def decorator(fn=None, *, order: int = 0):
        def apply(f):
            setattr(f, "_hook_type", event_name)
            setattr(f, "_hook_order", order)
            return f

        return apply if fn is None else apply(fn)

    return decorator


before_validation = make_decorator("before_validation")
before_insert = make_decorator("before_insert")
after_insert = make_decorator("after_insert")
before_update = make_decorator("before_update")
after_update = make_decorator("after_update")
before_delete = make_decorator("before_delete")
after_delete = make_decorator("after_delete")
