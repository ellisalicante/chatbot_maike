# USE/__init__.py  (and similarly in USE/subpkg/__init__.py, USE/another/__init__.py, …)
import pkgutil, importlib

__all__ = []

for finder, name, is_pkg in pkgutil.iter_modules(__path__):
    module = importlib.import_module(f"{__name__}.{name}")
    # respect each module’s __all__, or import all public names
    names = getattr(module, "__all__", [n for n in dir(module) if not n.startswith("_")])
    __all__.extend(names)
    for n in names:
        globals()[n] = getattr(module, n)
