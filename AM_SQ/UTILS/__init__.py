# UTILS/__init__.py

import pkgutil
import importlib

__all__ = []

for finder, module_name, is_pkg in pkgutil.walk_packages(path=__path__,
                                                         prefix=__name__ + "."):

    module = importlib.import_module(module_name)

    public_names = getattr(module, "__all__",
                           [n for n in dir(module) if not n.startswith("_")])


    for name in public_names:
        globals()[name] = getattr(module, name)
        __all__.append(name)


